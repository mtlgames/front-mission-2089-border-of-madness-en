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


# (group, part of the picture's name): x0, x1, y0, y1 that a redraw may change; the first match counts
ZONES = [("headers", "", 0, 168, 0, 16), ("missions", "", 74, 256, 104, 176), ("icons", "", 0, 64, 17, 32),
         ("helps", "setup_bg", 8, 248, 16, 144), ("helps", "image0003", 8, 248, 0, 144), ("helps", "image0", 0, 248, 0, 144),
         ("helps", "tutorial", 138, 232, 24, 88), ("narration", "AdDemo", 0, 256, 80, 114),
         ("narration", "ed_text", 0, 256, 200, 424), ("title", "", 80, 240, 120, 132), ("result", "", 4, 252, 70, 122),
         ("sprites", "noimage", 4, 148, 3, 19), ("sprites", "attack", 8, 152, 8, 56), ("sprites", "bustup", 23, 78, 30, 104),
         ("sprites", "Logo", 0, 256, 40, 128), ("names", "EntryCheck", 0, 256, 0, 32), ("names", "NameEntry", 0, 64, 0, 16),
         ("names", "GeInfo", 0, 96, 0, 48), ("web", "", 0, 256, 16, 192)]


# accepted: screens whose tile file has fewer tiles than the English needs, so look-alike untouched cells share one
# (gfx.Screen.merge). Pixels recoloured outside the zone, exactly; no channel by more than 24. docs/re/graphics.md
OUTSIDE = {"title/loadgame.msur.pk": 1, "Base/ArenaBG.msur.pk": 6, "Base/CommandPostLowerBG.msur.pk": 5,
           "Base/CommandPostLowerBG": 8, "Base/GoOutBG.msur.pk": 9, "Base/MercenaryPostLowerBG.msur.pk": 19,
           "Base/MercenaryPostLowerBG": 23, "setup/BackGround/stocksetup_bg": 5, "bg/mtittle_bg_06": 15,
           "bg/image0015": 2}


def test_every_redraw_stays_in_its_zone():
    """Decodes the pictures of the finished ROM, after tiles and banks were written, against the original's."""
    drawn, zones = gfx.Files(fresh()), []
    for group, draw in gfx.GROUPS.items():
        done = len(drawn.pics)
        draw(drawn)
        zones += [next(z[2:] for z in ZONES if z[0] == group and z[1] in name) for name, _, _ in drawn.pics[done:]]
    rom = fresh()
    gfx.apply(rom)
    old, new = gfx.Files(fresh()), gfx.Files(rom)
    for loader, args in drawn.calls:
        getattr(old, loader)(*args)
        getattr(new, loader)(*args)
    outside = {}
    for zone, (name, a, _), (other, b, _) in zip(zones, old.pics, new.pics, strict=True):
        assert name == other
        x0, x1, y0, y1 = zone
        (rgb_a, on_a), (rgb_b, on_b) = a.old, b.old
        apart = np.abs(rgb_a - rgb_b) * on_b[:, :, None]
        differs = (apart.sum(2) > 0) | (on_a != on_b)
        differs[y0:y1, x0:x1] = False
        if differs.any():
            assert (on_a == on_b)[differs].all() and apart[differs].max() <= 24, name
            outside[name] = outside.get(name, 0) + int(differs.sum())
    assert outside == OUTSIDE


def test_wrap_balances_and_never_overruns():
    rows = layout.wrap("one two three four five six", 13, len)
    assert " ".join(rows) == "one two three four five six" and max(map(len, rows)) <= 13
    assert layout.wrap("aaaa bbbb cccc d", 14, len) == ["aaaa bbbb", "cccc d"]  # no short word alone at the end
    assert layout.wrap("aaa bbb cc dddddd", 11, len) == ["aaa bbb", "cc dddddd"]  # nor a long one
    assert layout.wrap("we hold Point B now", 14, len) == ["we hold", "Point B now"]
