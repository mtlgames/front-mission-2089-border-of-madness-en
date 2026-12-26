"""Width gate: every English line fits its box in pixels and lines (docs/boxes.tsv); every box has a measured shot.

    python -X utf8 tools/fit.py            lint + the skill's boxes.py (needs the proof shots in work/qa/shots/)
    python -X utf8 tools/fit.py --lint     lint only (what tools/check.py runs: a clone has no shots)

Checks the text as the build stores it (tools/layout.py: speaker row and wrapping added). A variable counts as its
widest value (build.VARS), except alone on its line. Rows of docs/boxes.tsv: group, wrap, px, shot, lines, note.
"""
import re
import subprocess
import sys
from pathlib import Path

import ndspy.rom

import build
import layout
import msg
from layout import line_width

ROOT = Path(__file__).resolve().parents[1]
SCROLLS = 4  # a box with more rows than this scrolls: it may take one row more than the Japanese


def problems(entries, boxes, glyphs, font):
    for e in entries:
        if not e["en"]:
            continue
        px, rows = boxes[build.group(e)]
        if build.group(e) not in build.shown():
            yield f"{e['id']}: has English, but docs/boxes.tsv says the game never draws it: measure its box first"
            continue
        lines = layout.shown(e, glyphs, font).split("[n]")
        # the game wraps a long Japanese line itself
        jp_rows = sum(-(-font.text_width(msg.encode(line, glyphs)) // px) if len(line) > px // 13 else 1
                      for line in e["jp"].split("[n]"))
        # never fewer rows than the Japanese already uses
        most = max(rows, jp_rows) if rows <= SCROLLS else max(SCROLLS, jp_rows + 1, min(rows, jp_rows * 3 // 2))
        if len(lines) > most:
            yield f"{e['id']}: {len(lines)} lines, box has {most}"
        for i, line in enumerate(lines):
            limit = px if i else build.FIRST_LINE.get(build.group(e), px)
            if not re.fullmatch(r"\[v\d+\]", line) and (w := line_width(line, glyphs, font, e["id"])) > limit:
                yield f"{e['id']}: {w} px > {limit}: {line}"


def english_font():
    return msg.Font(msg.font_en(ndspy.rom.NintendoDSRom.fromFile(str(build.ROM)).getFileByName(build.FONT)))


def main():
    entries, boxes, glyphs = build.script(), build.boxes(), msg.table()
    bad = [f"{g}: no row in docs/boxes.tsv" for g in sorted({build.group(e) for e in entries} - boxes.keys())]
    font = english_font()
    if not bad:
        bad = list(problems(entries, boxes, glyphs, font))
    print(*bad, f"fit: {len(bad)} problems", sep="\n")
    if "--lint" in sys.argv:
        return bool(bad)
    text = ROOT / "work" / "text.tsv"
    text.write_text("".join(f"{e['id']}\t{build.group(e)}\t{e['jp']}\t{layout.shown(e, glyphs, font)}\n".replace("[n]", "\\n")
                            for e in entries if build.group(e) in build.shown()), encoding="utf-8", newline="\n")
    from skill import SKILL
    gate = subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/boxes.py", str(text), "docs/boxes.tsv"], cwd=ROOT)
    return bool(bad) or gate.returncode != 0


if __name__ == "__main__":
    sys.exit(main())
