"""Every message file parses with no gaps, and the glyph table covers every character the script uses."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402
import msg  # noqa: E402


def test_table_has_one_row_per_glyph():
    assert len(msg.table()) == 1830


@pytest.mark.skipif(not build.ROM.exists(), reason="no dump in rom/")
def test_all_messages_parse_and_decode():
    ndsrom = pytest.importorskip("ndspy.rom")
    rom = ndsrom.NintendoDSRom.fromFile(str(build.ROM))
    folder = rom.filenames.subfolder("data/font")
    glyphs = msg.table()
    used, files = set(), 0
    for i, name in enumerate(folder.files):
        if name.endswith(".msg"):
            files += 1
            for parts in msg.parse(rom.files[folder.firstID + i]):
                used.update(*parts)
    assert files == 155
    # every code is a glyph in the table, a U+E8xx code, or the U+FFFF argument
    assert all(ord(c) < len(glyphs) or 0xE800 <= ord(c) <= 0xE8FF or c == "\uffff" for c in used)
    # glyph 1140 is blank in the original font (used once, tactics_27)
    blank = {c for c in used if 1 < ord(c) < len(glyphs) and glyphs[ord(c)] == "\ufffd"}
    assert blank <= {chr(1140)}
