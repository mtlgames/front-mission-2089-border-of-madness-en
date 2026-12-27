"""The built ROM holds the English, the redraws and the fixed overlay edits, nothing else; markers fill their budget."""
import re
import struct
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import batches  # noqa: E402
import build  # noqa: E402
import fit  # noqa: E402
import gfx  # noqa: E402
import layout  # noqa: E402
import msg  # noqa: E402
import romdiff  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.exists(), reason="no dump in rom/")


def fresh():
    return build.ndspy.rom.NintendoDSRom.fromFile(str(build.ROM))


def test_apply_changes_only_the_string_and_the_font():
    rom, orig = fresh(), fresh()
    build.apply(rom, {"city_common:002": 'Go to "HQ", [v0][n]now.', "tactics_command:058b": "End phase?"})
    changed = {rom.filenames.filenameOf(i) for i, (a, b) in enumerate(zip(rom.files, orig.files)) if a != b}
    assert changed == {build.FONT, *(f"data/font/MsgLabels_{n}.msg" for n in ("city_common", "tactics_command"))}
    old, new = (msg.parse(r.getFileByName("data/font/MsgLabels_city_common.msg")) for r in (orig, rom))
    assert [i for i, (a, b) in enumerate(zip(old, new)) if a != b] == [2]
    font = msg.Font(rom.getFileByName(build.FONT))
    assert font.width(msg.SPACE) == msg.SPACE_W
    # every glyph the English uses draws something, the quote included (the ASCII table's own quote is empty)
    text = "".join(c for p in new[2] for c in p if ord(c) < font.count and ord(c) != msg.SPACE)
    assert len(text) == len('Goto"HQ",now.') and all(font.width(ord(c)) for c in text)


def test_every_printable_character_has_a_glyph_or_is_refused():
    font, glyphs = msg.Font(fresh().getFileByName(build.FONT)), msg.table()
    for c in [*map(chr, range(33, 127)), "—", "…"]:
        assert font.width(ord(msg.encode_en(c, glyphs, font))), c
    with pytest.raises(ValueError):
        msg.encode_en("é", glyphs, font)


def test_default_name_table_holds_storm():
    rom, orig = fresh(), fresh()
    build.default_name(rom)
    files = [i for i, (a, b) in enumerate(zip(rom.files, orig.files)) if a != b]
    assert files == [rom.loadArm9Overlays([n])[n].fileID for n in (3, 14)]
    data = rom.files[files[0]][build.DEFAULT_NAME + 12:]
    # the original's own codes give the base: ス is entry 92 of the name-entry list and code 0x1DE
    listed = [e["jp"][0] for e in build.script() if build.group(e) == "font"]
    assert "".join(listed[int.from_bytes(data[k:k + 2], "little") - (0x1DE - 92)] for k in range(0, 10, 2)) == "Storm"


def test_pilot_captions_match_the_names_above_them():
    rom, orig = fresh(), fresh()
    names = {e["id"]: build.letters(build.latin_name(e)) for e in build.script() if e["box"] == "name"}
    before = build.captions(rom)
    assert ("Sazaland", 69) in before and names["name:069"] == "sutherland"
    build.pilot_captions(rom)
    after = build.captions(rom)
    assert len(after) == build.PILOT_COUNT and [n for _, n in after] == [n for _, n in before]
    assert [(c, n) for c, n in after if build.letters(c) != names[f"name:{n:03d}"]] == []
    assert all(a == b for (a, n), (b, _) in zip(after, before) if build.letters(b) == names[f"name:{n:03d}"])
    # nothing written but the captions and their pointers
    fid = rom.loadArm9Overlays([3])[3].fileID
    assert [i for i, (a, b) in enumerate(zip(rom.files, orig.files)) if a != b] == [fid]
    for i, (a, b) in enumerate(zip(rom.files[fid], orig.files[fid])):
        if a != b:
            record = build.PILOTS <= i < build.PILOTS + build.PILOT_SIZE * build.PILOT_COUNT
            assert build.CAPTIONS[0] <= i < build.CAPTIONS[1] or record and (i - build.PILOTS) % build.PILOT_SIZE < 4


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("build") / "en.nds"
    subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "build.py"), "--out", str(out)], check=True)
    return build.ndspy.rom.NintendoDSRom.fromFile(str(out))


JAPANESE = re.compile(r"[ぁ-ヿ一-鿿々]")
LOOKALIKE = str.maketrans("", "", "―〇ｰ・")  # drawn for English punctuation and letters (docs/re/text.md)


def verify(rom, orig):
    """A built ROM against the original: every file, message slot, picture and overlay byte."""
    for part in ("arm9", "arm7", "arm9OverlayTable", "arm7OverlayTable", "rsaSignature"):
        assert getattr(rom, part) == getattr(orig, part), part
    banner, old = rom.iconBanner, orig.iconBanner  # only the menu title and its CRC change
    assert len(banner) == len(old) and banner[:2] == old[:2] and banner[4:0x240] == old[4:0x240]
    assert banner[0x840:] == old[0x840:]
    assert banner[0x340:0x440].decode("utf-16-le").rstrip("\0") == build.TITLE
    assert struct.unpack_from("<H", banner, 2)[0] == build.ndspy._common.crc16(banner[0x20:0x840])
    assert str(rom.filenames) == str(orig.filenames) and len(rom.files) == len(orig.files)
    expected = set()  # file ids that are meant to differ

    font_id = orig.filenames.idOf(build.FONT)
    assert rom.files[font_id] == msg.font_en(orig.files[font_id]), "English font"
    expected.add(font_id)

    # message slots: the laid-out English, or the original where the script has none for a reason
    glyphs, font = msg.table(), msg.Font(rom.files[font_id])
    path = ROOT / "script" / "keep_jp.txt"  # `id reason` per line, optional (batches.py lint)
    keep = {line.split()[0] for line in (path.read_text(encoding="utf-8").splitlines() if path.exists() else [])
            if line.strip() and not line.startswith("#")}
    banks = {}
    for e in build.script():
        name, i = e["id"].split(":")
        banks.setdefault(name, []).append((int(i[:3]), i.endswith("b"), e))

    def slot(messages, i, second):
        return messages[i][-1] if second else "\0".join(messages[i][:-1])

    for name, entries in banks.items():
        fid = orig.filenames.idOf(f"data/font/MsgLabels_{name}.msg")
        old, new = msg.parse(orig.files[fid]), msg.parse(rom.files[fid])
        assert len(old) == len(new), name
        written = set()
        for i, second, e in entries:
            text = slot(new, i, second)
            if e["en"]:
                assert text == msg.encode_en(layout.shown(e, glyphs, font), glyphs, font), e["id"]
                written.add((i, second))
                expected.add(fid)
            else:
                assert text == slot(old, i, second), e["id"]
                assert not batches.needs_english(e) or e["id"] in keep, f"{e['id']}: Japanese left"
            if build.group(e) in build.shown() and e["id"] not in keep:
                drawn = msg.TOKEN.sub(lambda m: "" if m[0].startswith("[") else m[0], msg.decode(text, glyphs))
                assert not JAPANESE.search(drawn.translate(LOOKALIKE)), f"{e['id']}: draws {drawn}"
        for i in range(len(old)):  # no slot the script doesn't list changes
            for second in (False, True):
                assert (i, second) in written or slot(old, i, second) == slot(new, i, second), f"{name}:{i}"

    # pictures: exactly what tools/gfx.py writes, and each one really redrawn
    drawn_rom = fresh()
    files = gfx.apply(drawn_rom)
    for name in files.open:
        fid = files.ids[name]
        assert rom.files[fid] == drawn_rom.files[fid], name
        if drawn_rom.files[fid] != orig.files[fid]:
            expected.add(fid)
    for loader, args in files.calls:  # a screen's ncg/nsc, or a cell picture's pixels
        split = loader == "screen" and not args[0].endswith(".pk")
        parts = [f"{args[0]}_{k}.bin" for k in ("ncg", "nsc")] if split else [args[0]]
        assert any(rom.files[files.ids[p]] != orig.files[files.ids[p]] for p in parts), f"{args[0]}: not redrawn"

    # fixed overlay edits: the build's write log, expected original bytes, no overlap, nothing else changed
    log, again = [], fresh()
    build.default_name(again, log=log)
    build.pilot_captions(again, log=log)
    for fid in sorted({w[0] for w in log}):
        errors, _ = romdiff.check(orig.files[fid], rom.files[fid], [], [w[1:] for w in log if w[0] == fid])
        assert not errors, errors[:5]
        expected.add(fid)

    changed = {i for i, (a, b) in enumerate(zip(rom.files, orig.files)) if a != b}
    assert changed == expected, [rom.filenames.filenameOf(i) or i for i in changed ^ expected]


def test_the_built_rom_holds_the_english_and_nothing_else(built):
    verify(built, fresh())


def test_the_check_rejects_an_untranslated_rom():
    with pytest.raises(AssertionError):
        verify(fresh(), fresh())


def test_markers_fill_the_budget_without_passing_it():
    rom, entries = fresh(), build.script()
    font, glyphs, limits = msg.Font(msg.font_en(rom.getFileByName(build.FONT))), msg.table(), build.boxes()
    marks = build.markers(rom, entries)
    for e in [*entries[::97], *(e for e in entries if e["box"] == "GeInfo")]:
        if e["id"] in marks:
            for i, line in enumerate(marks[e["id"]].split("[n]")):
                if line and not re.search(r"\[(x|dx|se)|^\[v\d+\]$", line):
                    limit = limits[build.group(e)][0]
                    limit = limit if i else build.FIRST_LINE.get(build.group(e), limit)
                    assert limit - 12 < fit.line_width(line, glyphs, font, e["id"]) <= limit, e["id"]
