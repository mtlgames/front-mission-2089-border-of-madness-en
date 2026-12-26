"""data/font/*.msg -> script/<name>.json (missing files only: English is never overwritten; delete a file to redo it).

    python -X utf8 tools/extract.py

Entry: id "<name>:<message>" (suffix "b" for a message's second string), jp with [tokens] (tools/msg.py), en, box
(the file's group), speaker, dup (first id with the same jp in the same box). Empty strings get no entry.
"""
import json
import re
from pathlib import Path

import ndspy.rom

import build
import check_rom
import msg

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "script"


def messages(rom):
    """{name: bytes} of data/font/MsgLabels_<name>.msg."""
    folder = rom.filenames.subfolder("data/font")
    return {n[len("MsgLabels_"):-len(".msg")]: bytes(rom.files[folder.firstID + i])
            for i, n in enumerate(folder.files) if n.endswith(".msg")}


def entries(name, data, glyphs, first):
    box = re.sub(r"(_\d+)+$", "", name)
    out = []
    for i, parts in enumerate(msg.parse(data)):
        for suffix, raw in (("", "\0".join(parts[:-1])), ("b", parts[-1])):
            if not raw:
                continue
            jp = msg.decode(raw, glyphs)
            e = {"id": f"{name}:{i:03d}{suffix}", "jp": jp, "en": "", "box": box}
            if m := re.match(r"(.{1,16}?)：\[n\]", jp):
                e["speaker"] = m[1]
            if (orig := first.setdefault((box, jp), e["id"])) != e["id"]:
                e["dup"] = orig
            out.append(e)
    return out


def main():
    check_rom.check()
    glyphs, first, wrote = msg.table(), {}, 0
    SCRIPT.mkdir(exist_ok=True)
    for name, data in messages(ndspy.rom.NintendoDSRom.fromFile(str(build.ROM))).items():
        es = entries(name, data, glyphs, first)
        path = SCRIPT / f"{name}.json"
        if es and not path.exists():
            path.write_text(json.dumps(es, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
            wrote += 1
    print(f"wrote {wrote} files")


if __name__ == "__main__":
    main()
