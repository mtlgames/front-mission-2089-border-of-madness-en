"""Width gate: every English line fits its box in pixels and lines (docs/boxes.tsv); every box has a measured shot.

    python -X utf8 tools/fit.py            lint + the skill's boxes.py (needs the proof shots in work/qa/shots/)
    python -X utf8 tools/fit.py --lint     lint only (what tools/check.py runs: a clone has no shots)

A variable counts as its widest value (build.VARS), except alone on its line. Rows of docs/boxes.tsv: group, wrap, px, shot, lines, note.
"""
import re
import subprocess
import sys
from pathlib import Path

import ndspy.rom

import build
import msg

ROOT = Path(__file__).resolve().parents[1]


def line_width(line, glyphs, font, id_=None):
    """Pixels of one script line of entry `id_`; [xN] restarts at N, [dxN] moves by N."""
    x, right, widest = 0, 0, build.VARS | build.VARS_AT.get(id_, {})
    for token in msg.TOKEN.findall(line):
        if m := re.fullmatch(r"\[(x|dx|v)(-?\d+)\]", token):
            n = int(m[2])
            x = n if m[1] == "x" else x + (n if m[1] == "dx" else widest[n] + 1)
        elif msg.raw_token(token) is None:
            x += font.width(ord(msg.encode_en(token, glyphs, font))) + 1
        right = max(right, x)
    return right - 1


def problems(entries, boxes, glyphs, font):
    for e in entries:
        if not e["en"]:
            continue
        px, rows = boxes[build.group(e)]
        if build.group(e) not in build.shown():
            yield f"{e['id']}: has English, but docs/boxes.tsv says the game never draws it: measure its box first"
            continue
        lines = e["en"].split("[n]")
        # never fewer rows than the Japanese already uses: some boxes scroll
        if len(lines) > max(rows, e["jp"].count("[n]") + 1):
            yield f"{e['id']}: {len(lines)} lines, box has {rows}"
        for i, line in enumerate(lines):
            limit = px if i else build.FIRST_LINE.get(build.group(e), px)
            if not re.fullmatch(r"\[v\d+\]", line) and (w := line_width(line, glyphs, font, e["id"])) > limit:
                yield f"{e['id']}: {w} px > {limit}: {line}"


def main():
    entries, boxes, glyphs = build.script(), build.boxes(), msg.table()
    bad = [f"{g}: no row in docs/boxes.tsv" for g in sorted({build.group(e) for e in entries} - boxes.keys())]
    if not bad:
        rom = ndspy.rom.NintendoDSRom.fromFile(str(build.ROM))
        bad = list(problems(entries, boxes, glyphs, msg.Font(msg.font_en(rom.getFileByName(build.FONT)))))
    print(*bad, f"fit: {len(bad)} problems", sep="\n")
    if "--lint" in sys.argv:
        return bool(bad)
    text = ROOT / "work" / "text.tsv"
    text.write_text("".join(f"{e['id']}\t{build.group(e)}\t{e['jp']}\t{e['en']}\n".replace("[n]", "\\n")
                            for e in entries if build.group(e) in build.shown()), encoding="utf-8", newline="\n")
    from skill import SKILL
    gate = subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/boxes.py", str(text), "docs/boxes.tsv"], cwd=ROOT)
    return bool(bad) or gate.returncode != 0


if __name__ == "__main__":
    sys.exit(main())
