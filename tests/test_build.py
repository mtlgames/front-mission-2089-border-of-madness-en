"""English text goes into the .msg files and the font, and nowhere else; markers fill each line to its budget."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402
import fit  # noqa: E402
import gfx  # noqa: E402
import msg  # noqa: E402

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


def test_the_build_writes_only_where_allowed(tmp_path):
    """romdiff for a repacked DS ROM (files move): compare part by part. Allowed: the .msg files, the English font, the
    pictures tools/gfx.py opens, and the named ranges of overlays 3 (default name, pilot captions) and 14 (name)."""
    out = tmp_path / "en.nds"
    subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "build.py"), "--out", str(out)], check=True)
    rom, orig = build.ndspy.rom.NintendoDSRom.fromFile(str(out)), fresh()
    for part in ("arm9", "arm7", "arm9OverlayTable", "arm7OverlayTable", "iconBanner", "rsaSignature"):
        assert getattr(rom, part) == getattr(orig, part), part
    assert rom.filenames.filenameOf(0) == orig.filenames.filenameOf(0) and len(rom.files) == len(orig.files)
    pictures = gfx.apply(fresh()).open
    o3, o14 = (orig.loadArm9Overlays([n])[n].fileID for n in (3, 14))
    records = range(build.PILOTS, build.PILOTS + build.PILOT_SIZE * build.PILOT_COUNT, build.PILOT_SIZE)
    ranges = {o3: [(build.DEFAULT_NAME, build.DEFAULT_NAME + 22), build.CAPTIONS, *((r, r + 4) for r in records)],
              o14: [(0x3898, 0x38A4)]}
    for i, (a, b) in enumerate(zip(rom.files, orig.files)):
        if a == b:
            continue
        name = orig.filenames.filenameOf(i) or ""
        if i in ranges:
            allowed = {k for start, end in ranges[i] for k in range(start, end)}
            assert len(a) == len(b) and not {k for k in range(len(a)) if a[k] != b[k]} - allowed, i
        else:
            assert name == build.FONT or re.fullmatch(r"data/font/MsgLabels_\w+\.msg", name) \
                or name.removeprefix("data/") in pictures, name or i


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
