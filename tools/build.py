"""build.py: rom/<dump> -> build/fm2089bom_en.nds. Checks the dump against rom.sha1 first.

    python -X utf8 tools/build.py
"""
from pathlib import Path

import ndspy.rom

import check_rom
import ndsrom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Front Mission 2089 - Border of Madness.nds"
OUT = ROOT / "build" / "fm2089bom_en.nds"


def main():
    check_rom.check()
    OUT.parent.mkdir(exist_ok=True)
    orig = ROM.read_bytes()
    OUT.write_bytes(ndsrom.save(ndspy.rom.NintendoDSRom(orig), orig))
    print(OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
