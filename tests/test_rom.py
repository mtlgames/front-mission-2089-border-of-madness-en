"""The dump check accepts the listed dump and refuses any other file."""
import hashlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build  # noqa: E402
import check_rom  # noqa: E402


@pytest.mark.skipif(not build.ROM.exists(), reason="no dump in rom/")
def test_dump_matches():
    check_rom.check()


def test_wrong_dump_refused(tmp_path):
    listing = tmp_path / "rom.sha1"
    listing.write_text(f"{hashlib.sha1(b'other').hexdigest()}  LICENSE\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        check_rom.check(listing)
