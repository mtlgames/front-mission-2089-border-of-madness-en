"""The width lint: exact widths pass, one pixel more fails; variables, [x] and row counts are counted."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402
import fit  # noqa: E402
import layout  # noqa: E402
import msg  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.exists(), reason="no dump in rom/")


@pytest.fixture(scope="module")
def font():
    rom = build.ndspy.rom.NintendoDSRom.fromFile(str(build.ROM))
    return msg.Font(msg.font_en(rom.getFileByName(build.FONT)))


def test_the_name_variable_holds_the_widest_typed_name(font):
    listed = [e for e in build.script() if build.group(e) == "font"]  # every glyph the name entry offers
    widest = max(fit.line_width(e["jp"], msg.table(), font, e["id"]) for e in listed)
    assert len(listed) == 219 and build.VARS[0] == 6 * widest + 5  # six characters, one px between them


def test_line_width(font):
    glyphs = msg.table()
    w = lambda s: fit.line_width(s, glyphs, font)  # noqa: E731
    assert w("H") == font.width(font.ascii[ord("H")]) == 7
    assert w("HH") == 15 and w("H H") == 7 + 1 + msg.SPACE_W + 1 + 7
    assert w("[c7]HH[c9]") == 15
    assert w("[v0]") == build.VARS[0] and w("[v0]H") == build.VARS[0] + 1 + 7
    assert w("H[x100]H") == 107 and w("H[dx-1]H") == 14


def test_problems(font):
    glyphs, boxes = msg.table(), {"game": (15, 2)}
    def bad(en, jp="a[n]b", id_="game:099"):
        return list(fit.problems([{"id": id_, "box": "game", "jp": jp, "en": en}], boxes, glyphs, font))
    assert not bad("HH[n]HH") and not bad("")
    assert bad("HHi") == ["game:099: 18 px > 15: HHi"]
    assert "3 lines" in bad("H[n]H[n]H")[0]
    assert not bad("H[n]H[n]H", jp="a[n]b[n]c")


def test_a_lone_glyph_after_a_variable_is_padded(font):
    """The engine drops a single glyph after the last variable: "covering you, [v0]." lost its period."""
    e = {x["id"]: x for x in build.script()}["tactics_01:000"]
    assert layout.shown(e, msg.table(), font).endswith("[v0]. ")


def test_every_entry_has_a_box():
    entries = build.script()
    assert {build.group(e) for e in entries} <= build.boxes().keys()
    assert set(build.claimed()) <= {e["id"] for e in entries}
