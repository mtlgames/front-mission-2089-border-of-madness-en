"""Japanese left in the built ROM's messages. Every data/font/*.msg is decoded and each string with kana or kanji
reported, unless its docs/boxes.tsv group is never drawn (wrap "-", the reason is in that row). Exit 1 on any hit.
Pictures are not covered here (docs/re/graphics.md and the QA tour do those).

    python -X utf8 tools/jpleft.py [ROM]
"""
import re
import sys
from pathlib import Path

import ndspy.rom

import build
import msg

# ｰ (halfwidth long mark) is left out: the game's Latin names use it as a hyphen
JP = re.compile("[ぁ-ゖァ-ヺｦ-ｯｱ-ﾟ㐀-鿿々]")

path = Path(sys.argv[1]) if len(sys.argv) > 1 else build.OUT
rom, glyphs = ndspy.rom.NintendoDSRom(path.read_bytes()), msg.table()
drawn = build.shown()
unused = {e["id"] for e in build.script() if build.group(e) not in drawn}
total, hits = 0, {}
for fid in range(len(rom.files)):
    name = rom.filenames.filenameOf(fid) or ""
    if not name.endswith(".msg"):
        continue
    stem = name.rsplit("/", 1)[-1].removeprefix("MsgLabels_").removesuffix(".msg")
    for i, parts in enumerate(msg.parse(bytes(rom.files[fid]))):
        for suffix, text in (("", "\0".join(parts[:-1])), ("b", parts[-1])):
            total += 1
            shown = msg.decode(text, glyphs)  # a NUL after [v] is its argument, so don't split first
            if JP.search(shown):
                hits[f"{stem}:{i:03d}{suffix}"] = shown
assert total, f"no messages found in {path}"
left = {k: v for k, v in hits.items() if k not in unused}
for k, v in left.items():
    print(f"{k}\t{v}")
print(f"{total} strings, {len(hits)} with Japanese, {len(hits) - len(left)} kept, {len(left)} left")
sys.exit(bool(left))
