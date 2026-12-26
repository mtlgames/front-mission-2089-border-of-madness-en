"""build.py: rom/<dump> + script/*.json -> build/fm2089bom_en.nds. Checks the dump against rom.sha1 first.

    python -X utf8 tools/build.py
    python -X utf8 tools/build.py --marker               every string replaced by "#<entry number> The quick brown..." at
                                                         its box's full width (textmap.py resolves the numbers) -> build/fm2089bom_marker.nds
    python -X utf8 tools/build.py --out X.nds --text "common:002=Some text[n]line 2" [--text ...]   single overrides
"""
import argparse
import json
import re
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
FILLER = "The quick brown fox jumps over the lazy dog, 0123456789. Pack my box with five dozen jugs; WAP M-02! "
KEEP = {"font", "00system"}  # single kana (name entry) and the character set: not sentences


def script():
    """Every entry of script/*.json."""
    return [e for p in sorted((ROOT / "script").glob("*.json")) for e in json.loads(p.read_text(encoding="utf-8"))]


def boxes():
    """group -> (line budget in px, lines), from docs/boxes.tsv."""
    rows = [r.split("\t") for r in (ROOT / "docs" / "boxes.tsv").read_text(encoding="utf-8").splitlines()
            if r and not r.startswith("#")]
    return {r[0]: (int(r[2]), int(r[4])) for r in rows}


def group(e):
    """The box an entry is drawn in: its file group, "b" for second strings."""
    return e["box"] + ("b" if e["id"].endswith("b") else "")


def marker(n, e, limit, advance):
    """"#" and the entry number (its place in script()), then filler, every line up to `limit` px; `advance`: px per
    character. Variables are kept (not counted), lines that place or play something ([x] [y] [dx] [se]) stay whole."""
    out = []
    for i, line in enumerate(e["jp"].split("[n]")):
        if not line or re.search(r"\[(x|y|dx|se)-?\d+\]", line):
            out.append(line)
            continue
        text = f"#{n}" if i == 0 else f"{i + 1}"
        px = sum(advance[c] for c in text) - 1  # no spacing after the last glyph
        text += "".join(re.findall(r"\[v\d+\]", line))
        for c in " " + FILLER * 3:
            px += advance[c]
            if px > limit:
                break
            text += c
        out.append(text)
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


def markers(rom, entries):
    font, glyphs, limits = msg.Font(msg.font_en(rom.getFileByName(FONT))), msg.table(), boxes()
    advance = {c: font.text_width(msg.encode_en(c, glyphs, font)) + 1 for c in set(FILLER + "#0123456789")}
    return {e["id"]: marker(n, e, limits[group(e)][0], advance) for n, e in enumerate(entries) if e["box"] not in KEEP}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marker", action="store_true")
    ap.add_argument("--text", action="append", default=[], metavar="ID=TEXT")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    check_rom.check()
    orig = ROM.read_bytes()
    rom, entries = ndspy.rom.NintendoDSRom(orig), script()
    texts = markers(rom, entries) if a.marker else {e["id"]: e["en"] for e in entries if e["en"]}
    over = dict(t.split("=", 1) for t in a.text)
    if unknown := over.keys() - {e["id"] for e in entries}:
        ap.error(f"no such entry: {sorted(unknown)}")
    apply(rom, texts | over)
    out = (a.out or (MARKER_OUT if a.marker else OUT)).resolve()
    if a.text and out == OUT:
        ap.error("--text needs --out (or --marker): test text never goes into the release build")
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(ndsrom.save(rom, orig))
    print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
