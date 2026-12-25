"""build.py: rom/<dump> -> build/fm2089bom_en.nds. Checks the dump against rom.sha1 first.

    python -X utf8 tools/build.py
"""
import shutil
from pathlib import Path

import check_rom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Front Mission 2089 - Border of Madness.nds"
OUT = ROOT / "build" / "fm2089bom_en.nds"


def main():
    check_rom.check()
    OUT.parent.mkdir(exist_ok=True)
    # shortcut: plain copy, no edits yet; replace with the ndsrom.py unpack/repack in phase 3
    shutil.copyfile(ROM, OUT)
    print(OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
