"""Redrawn pictures: only the named files change, sizes hold, untouched cells keep their look, layout rules."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402
import gfx  # noqa: E402
import gfxsweep  # noqa: E402
import layout  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.exists(), reason="no dump in rom/")


def fresh():
    return build.ndspy.rom.NintendoDSRom.fromFile(str(build.ROM))


def test_a_header_changes_only_its_bar():
    rom, orig = fresh(), fresh()
    files = gfx.Files(rom)
    gfx.header(files.screen("setup/BackGround/hanger_bg"), "Hangar")
    files.close()
    changed = {rom.filenames.filenameOf(i) for i, (a, b) in enumerate(zip(rom.files, orig.files)) if a != b}
    stem = "data/setup/BackGround/hanger_bg"
    assert changed == {f"{stem}_ncg.bin"} | changed & {f"{stem}_nsc.bin"}
    old, new = (gfx.Files(r).screen("setup/BackGround/hanger_bg") for r in (orig, rom))
    different = np.argwhere((old.rgb != new.rgb).any(2) | (old.on != new.on))
    assert different[:, 0].max() < 16 and different[:, 1].max() < 128


def test_every_picture_fits_and_keeps_its_size():
    rom, orig = fresh(), fresh()
    gfx.apply(rom)
    for i, (a, b) in enumerate(zip(rom.files, orig.files)):
        name = rom.filenames.filenameOf(i)
        if a != b and "ed_text" not in name:
            assert len(gfxsweep.unlz(bytes(a))) == len(gfxsweep.unlz(bytes(b))), name


def test_wrap_balances_and_never_overruns():
    rows = layout.wrap("one two three four five six", 13, len)
    assert " ".join(rows) == "one two three four five six" and max(map(len, rows)) <= 13
    assert layout.wrap("aaaa bbbb cccc d", 14, len) == ["aaaa bbbb", "cccc d"]  # no short word alone at the end
