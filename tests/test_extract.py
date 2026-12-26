"""Every .msg file rebuilds byte-identical from its script text, and script/ holds every non-empty string's jp."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402
import msg  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.exists(), reason="no dump in rom/")


@pytest.fixture(scope="module")
def files():
    ndsrom = pytest.importorskip("ndspy.rom")
    import extract

    return extract.messages(ndsrom.NintendoDSRom.fromFile(str(build.ROM)))


def test_roundtrip(files):
    glyphs = msg.table()
    for name, data in files.items():
        again = []
        for parts in msg.parse(data):
            main, second = (msg.decode(s, glyphs) for s in ("\0".join(parts[:-1]), parts[-1]))
            again.append([*msg.encode(main, glyphs).split("\0"), msg.encode(second, glyphs)])
        assert msg.build(again) == data, name


def test_script_covers_every_string(files):
    import extract

    glyphs, first = msg.table(), {}
    for name, data in files.items():
        want = extract.entries(name, data, glyphs, first)
        path = ROOT / "script" / f"{name}.json"
        have = json.loads(path.read_text(encoding="utf-8")) if want else []
        assert [(e["id"], e["jp"]) for e in have] == [(e["id"], e["jp"]) for e in want], name
