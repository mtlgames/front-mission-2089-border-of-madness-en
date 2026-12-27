"""build.py: rom/<dump> + script/*.json -> build/fm2089bom_en.nds. Checks the dump against rom.sha1 first.

    python -X utf8 tools/build.py
    python -X utf8 tools/build.py --marker               every string replaced by "#<entry number> The quick brown..." at
                                                         its box's full width (textmap.py resolves the numbers) -> build/fm2089bom_marker.nds
    python -X utf8 tools/build.py --out X.nds --text "common:002=Some text[n]line 2" [--text ...]   single overrides
"""
import argparse
import fnmatch
import functools
import json
import re
import struct
import unicodedata
from pathlib import Path

import ndspy.rom

import check_rom
import msg
import ndsrom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Front Mission 2089 - Border of Madness.nds"
OUT = ROOT / "build" / "fm2089bom_en.nds"
MARKER_OUT = ROOT / "build" / "fm2089bom_marker.nds"
FONT = "data/font/msgcmn.fnt"
# widest value of each variable in px: 0 the hero's name (6 of the widest name-entry glyph, 11 px, and 5 gaps;
# test_fit.py derives it), 1 a name plate, 6 9 10 12 15 a part or weapon
# name (parts_menu_*), 14 a skill, 2 an item name or odds, 5 8 a paint or a name, the rest numbers
VARS = {0: 71, 1: 92, 2: 88, 3: 50, 4: 30, 5: 60, 6: 149, 7: 20, 8: 60, 9: 149, 10: 149, 11: 20, 12: 149, 13: 20, 14: 91, 15: 149}
# entries where a slot holds something shorter: ammo counts, odds, a sort order
VARS_AT = {"tactics_command:015": {9: 20}, "tactics_command:018": {15: 20}, "city_common:048": {2: 30}, "hanger:079": {15: 100}}
FIRST_LINE = {"GeInfo": 128}  # px of line 1 where it has a box of its own: the terrain panel's title
FILLER = "The quick brown fox jumps over the lazy dog, 0123456789. Pack my box with five dozen jugs; WAP M-02! "


def script():
    """Every entry of script/*.json."""
    return [e for p in sorted((ROOT / "script").glob("*.json")) for e in json.loads(p.read_text(encoding="utf-8"))]


@functools.lru_cache
def box_rows():
    """docs/boxes.tsv: [group, wrap, px, shot, lines, ids, note] per row."""
    return [r.split("\t") for r in (ROOT / "docs" / "boxes.tsv").read_text(encoding="utf-8").splitlines()
            if r and not r.startswith("#")]


def boxes():
    """group -> (line budget in px, lines)."""
    return {r[0]: (int(r[2]), int(r[4])) for r in box_rows()}


def shown():
    """The groups the game draws (wrap is not "-")."""
    return {r[0] for r in box_rows() if r[1] != "-"}


@functools.lru_cache
def claimed():
    """entry id -> group, for the rows that name their ids ("game:000-005 hanger:009")."""
    out = {}
    for row in box_rows():
        for word in row[5].split() if row[5] != "-" else ():
            name, span = word.split(":")
            first, _, last = span.partition("-")
            for i in range(int(first), int(last or first) + 1):
                if out.setdefault(f"{name}:{i:03d}", row[0]) != row[0]:
                    raise ValueError(f"docs/boxes.tsv: {name}:{i:03d} is in {out[f'{name}:{i:03d}']} and {row[0]}")
    return out


def group(e):
    """The box an entry is drawn in: the docs/boxes.tsv row naming its id, else its file group ("b": second strings)."""
    return claimed().get(e["id"]) or e["box"] + ("b" if e["id"].endswith("b") else "")


def marker(n, e, limit, advance):
    """"#" and the entry number (its place in script()), then filler, every line up to `limit` px; `advance`: px per
    character. Variables stay and count as their widest value (VARS); a line that is only a variable, or that places or
    plays something ([x] [y] [dx] [se]), stays whole."""
    out, widest = [], VARS | VARS_AT.get(e["id"], {})
    for i, line in enumerate(e["jp"].split("[n]")):
        start = re.match(r"(\[(y|c)\d+\])*", line)[0]  # a row and colour set at the line's start stay
        line = line[len(start):]
        if not line or re.search(r"\[(x|y|dx|se)-?\d+\]", line) or re.fullmatch(r"\[v\d+\]", line):
            out.append(start + line)
            continue
        text, inserts = f"#{n}" if i == 0 else f"{i + 1}", re.findall(r"\[v(\d+)\]", line)
        px = sum(advance[c] for c in text) + sum(widest[int(v)] + 1 for v in inserts) - 1  # no spacing after the last glyph
        text += "".join(f"[v{v}]" for v in inserts)
        for c in " " + FILLER * 3:
            px += advance[c]
            if px > (limit if i else FIRST_LINE.get(group(e), limit)):
                break
            text += c
        out.append(start + text)
    return "[n]".join(out)


def apply(rom, texts):
    """Put {entry id: English} into the ROM's .msg files, with the English font."""
    glyphs = msg.table()
    fid = rom.filenames.idOf(FONT)
    font = msg.Font(rom.files[fid])
    files = {}
    for id_, en in texts.items():
        name, i = id_.split(":")
        files.setdefault(name, {})[int(i[:3]), i.endswith("b")] = msg.encode_en(en, glyphs, font)
    for name, strings in files.items():
        i = rom.filenames.idOf(f"data/font/MsgLabels_{name}.msg")
        rom.files[i] = msg.replace(rom.files[i], strings)
    if texts:
        rom.files[fid] = msg.font_en(rom.files[fid])


DEFAULT_NAME = 0x2D188  # overlay 3 (ram 020980E8): builds ストーム from four codes when no name is stored


def poke(data, at, new, by, log, fid, old=None):
    """A fixed edit of an overlay. `old`: the bytes the original must hold there. `log` collects (file id, offset,
    old, new, writer) for tools/romdiff.py."""
    old = bytes(data[at:at + len(new)]) if old is None else old
    assert len(old) == len(new) and data[at:at + len(old)] == old, f"{by}: unexpected bytes at {at:#x}"
    data[at:at + len(new)] = new
    if log is not None:
        log.append((fid, at, old, new, by))


def default_name(rom, name="Storm", log=None):
    """The hero's name before the player types one. A stored name is a list of codes, 386 + place in the name-entry
    list (`font` group); point the loop that reads it (020980D0, r8 = next, r7 = end) at a table put over the old code."""
    listed = [re.sub("[\ufe00-\ufe0f]", "", e["jp"]) for e in script() if group(e) == "font"]
    listed[198] = "l"  # drawn with a full-width look-alike
    codes = [386 + listed.index(c) for c in name]
    old = bytes.fromhex("2c119fe574008de28e8700eb24119fe564008de28b87")
    new =struct.pack("<3I", 0xE28F8004, 0xE2887000 | 2 * len(codes), 0xEAFFFFF6)  # add r8,pc,#4; add r7,r8,#n; b
    new += struct.pack(f"<{len(codes)}H", *codes)
    fid = rom.loadArm9Overlays([3])[3].fileID
    data = bytearray(rom.files[fid])
    assert len(new) <= len(old)
    poke(data, DEFAULT_NAME, new, "default name hook", log, fid, old[:len(new)])
    rom.files[fid] = bytes(data)
    # the name-entry screen opens with its own copy (ram 021FAD58): places in its code list (021FAE7A), end mark FFFF
    fid = rom.loadArm9Overlays([14])[14].fileID
    data = bytearray(rom.files[fid])
    order = struct.unpack_from("<219H", data, 0x39BA)
    new = struct.pack("<6H", *map(order.index, codes), 0xFFFF)  # shortcut: 5 letters at most, move the table for more
    old = struct.pack("<6H", *map(order.index, (478, 485, 600, 498)), 0xFFFF, 0)
    poke(data, 0x3898, new, "name entry default", log, fid, old)
    # after the name entry: the 16 px cells of name/EntryCheck typed for "確認" (4, 5), end mark FF -> "Verified" (gfx.names)
    poke(data, 0x3868, bytes((0x0B, 0x0C, 0x0D, 0xFF)), "name verified", log, fid, bytes((4, 5, 0xFF, 0)))
    rom.files[fid] = bytes(data)


PILOTS, PILOT_SIZE, PILOT_COUNT = 0x9B9D4, 0x2C, 969  # overlay 3: u32 caption, .., u16 at 8 = CAPTION_MSG + name message
CAPTION_MSG = 834
CAPTIONS = 0xB92D8, 0xB9658  # the caption strings ("Storm@"), pointed at by the pilot records only


def latin_name(e):
    """A `name` entry as the game draws it. In the Latin list a plain ｌ is a capital I; a real l has a selector."""
    jp = re.sub("[\ufe00-\ufe0f]", "", re.sub("ｌ(?!\ufe00)", "I", e["jp"]))
    return unicodedata.normalize("NFKC", e["en"] or jp)


def letters(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def captions(rom):
    """[(the "Pilot: ..." caption, its name message)] per pilot record."""
    ov = rom.loadArm9Overlays([3])[3]
    data, out = rom.files[ov.fileID], []
    for at in range(PILOTS, PILOTS + PILOT_SIZE * PILOT_COUNT, PILOT_SIZE):
        text = struct.unpack_from("<I", data, at)[0] - ov.ramAddress
        assert CAPTIONS[0] <= text < CAPTIONS[1]
        out.append((data[text:data.index(b"@", text)].decode("ascii"), struct.unpack_from("<H", data, at + 8)[0] - CAPTION_MSG))
    return out


def pilot_captions(rom, log=None):
    """The tile-font caption under a portrait is a third copy of the names: where its letters differ from the name drawn
    above it, take that name (an all-capitals one in the captions' own mixed case)."""
    ov = rom.loadArm9Overlays([3])[3]
    data, names = bytearray(rom.files[ov.fileID]), {e["id"]: e for e in script() if e["box"] == "name"}
    block, places = b"", {}
    for i, (old, n) in enumerate(captions(rom)):
        new = latin_name(names[f"name:{n:03d}"])
        text = old if letters(new) == letters(old) else new.title() if new.isupper() else new
        if text not in places:
            places[text] = ov.ramAddress + CAPTIONS[0] + len(block)
            block += text.encode("ascii") + b"@\0"
        poke(data, PILOTS + i * PILOT_SIZE, struct.pack("<I", places[text]), f"caption pointer {i}", log, ov.fileID)
    assert len(block) <= CAPTIONS[1] - CAPTIONS[0], "pilot captions outgrew their place"
    poke(data, CAPTIONS[0], block.ljust(CAPTIONS[1] - CAPTIONS[0], b"\0"), "caption strings", log, ov.fileID)
    rom.files[ov.fileID] = bytes(data)


TITLE = "Front Mission 2089\nBorder of Madness\nSQUARE ENIX"


def banner_title(rom):
    """The console menu's title, all six languages; the banner's CRC-16 (version 1) covers 0x20-0x83F."""
    banner = bytearray(rom.iconBanner)
    assert struct.unpack_from("<H", banner, 0)[0] == 1 and len(banner) >= 0x840
    banner[0x240:0x840] = TITLE.encode("utf-16-le").ljust(0x100, b"\0") * 6
    struct.pack_into("<H", banner, 2, ndspy._common.crc16(banner[0x20:0x840]))
    rom.iconBanner = bytes(banner)


def markers(rom, entries):
    font, glyphs, limits = msg.Font(msg.font_en(rom.getFileByName(FONT))), msg.table(), boxes()
    advance = {c: font.text_width(msg.encode_en(c, glyphs, font)) + 1 for c in set(FILLER + "#0123456789")}
    # parts_menu_* stays: English already, and its shop width would overrun the battle menu (docs/boxes.tsv)
    return {e["id"]: marker(n, e, limits[group(e)][0], advance) for n, e in enumerate(entries)
            if group(e) in shown() and not e["box"].startswith("parts_menu_")}


def text_key(data):
    """What tools/debug/textlog.lua logs for a fetched message (32 bits): the same text has the same key on any build."""
    key = 0
    for b in data:
        key = (key * 31 + b) % 2**32
    return key


def exports(rom, entries, out):
    """out/strings.tsv (id, key) for textcover.py and out/text.tsv (id, group, jp, en) for qa_gate.py scope."""
    files, keys, texts = {}, [], ["id\tgroup\tjp\ten"]
    for e in entries:
        name, i = e["id"].split(":")
        if not e["en"] or not i.isdigit():
            continue
        if name not in files:
            files[name] = msg.parse(bytes(rom.getFileByName(f"data/font/MsgLabels_{name}.msg")))
        data = "\0".join(files[name][int(i)][:-1]).encode("utf-8") + b"\0"
        keys.append(f"{e['id']}\t{text_key(data):08X}")
        # the key stands for the text as wrapped, so scope also sees a change of line breaks
        texts.append(f"{e['id']}\t{group(e)}\t{e['jp']}\t{e['en']} #{text_key(data):08X}")
    (out / "strings.tsv").write_text("\n".join(keys) + "\n", encoding="utf-8", newline="\n")
    (out / "text.tsv").write_text("\n".join(texts) + "\n", encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marker", nargs="?", const="*", metavar="ID_GLOB[,ID_GLOB]", help="only these ids (bisecting a hang)")
    ap.add_argument("--text", action="append", default=[], metavar="ID=TEXT")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    check_rom.check()
    orig = ROM.read_bytes()
    rom, entries = ndspy.rom.NintendoDSRom(orig), script()
    if a.marker:
        texts = markers(rom, entries)
    else:
        import layout  # it imports this module
        glyphs, font = msg.table(), msg.Font(msg.font_en(rom.getFileByName(FONT)))
        texts = {e["id"]: layout.shown(e, glyphs, font) for e in entries if e["en"]}
    if a.marker:
        texts = {k: v for k, v in texts.items() if any(fnmatch.fnmatch(k, p) for p in a.marker.split(","))}
    over = dict(t.split("=", 1) for t in a.text)
    if unknown := over.keys() - {e["id"] for e in entries}:
        ap.error(f"no such entry: {sorted(unknown)}")
    apply(rom, texts | over)
    if not a.marker:
        import gfx  # it imports this module
        gfx.apply(rom)
        default_name(rom)
        pilot_captions(rom)
        banner_title(rom)
    out =(a.out or (MARKER_OUT if a.marker else OUT)).resolve()
    if a.text and out == OUT:
        ap.error("--text needs --out (or --marker): test text never goes into the release build")
    out.parent.mkdir(exist_ok=True)
    if out == OUT:
        exports(rom, entries, out.parent)
    out.write_bytes(ndsrom.save(rom, orig))
    print(out.relative_to(ROOT) if out.is_relative_to(ROOT) else out)


if __name__ == "__main__":
    main()
