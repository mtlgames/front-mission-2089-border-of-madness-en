"""Unpack and repack with no edits gives the original ROM, byte for byte."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402


@pytest.mark.skipif(not build.ROM.exists(), reason="no dump in rom/")
def test_repack_is_identical():
    orig = build.ROM.read_bytes()
    out = build.ndsrom.save(build.ndspy.rom.NintendoDSRom(orig), orig)
    # not `assert out == orig`: pytest's diff of two 128 MB buffers never finishes
    same = out == orig
    assert same
