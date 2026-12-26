"""The story pass: a report counts only for the text it read, an issue stays an issue, repeated lines are written out."""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import batches  # noqa: E402
import review  # noqa: E402

REPORT = "# 01_a.txt\n### Issues\n#### Critical\nNone\n#### Important\n{}\n#### Minor\n- x:1 - gist - note\n### Assessment\n{}\n"


def test_verdict_belongs_to_the_text_it_read(tmp_path, monkeypatch):
    monkeypatch.setattr(review, "STORY", tmp_path)
    for d in ("chapters", "reviews"):
        (tmp_path / d).mkdir()
    chapter, out = tmp_path / "chapters/01_a.txt", tmp_path / "reviews/01_a.md"
    to = tmp_path / "verdicts/01_a.tsv"
    chapter.write_text("one", encoding="utf-8")
    out.write_text(REPORT.format("None", "`ok` - fine"), encoding="utf-8")
    assert review.verdicts(None) and not to.exists()  # a report bound to no text
    out.with_suffix(".sha1").write_text(hashlib.sha1(b"one").hexdigest())
    assert not review.verdicts(None) and "\tok\t" in to.read_text(encoding="utf-8")
    chapter.write_text("two", encoding="utf-8")
    assert review.verdicts(None) and not to.exists()
    out.write_text(REPORT.format("- x:2 - gist - wrong", "`issue` - bad"), encoding="utf-8")
    out.with_suffix(".sha1").write_text(hashlib.sha1(b"two").hexdigest())
    assert review.verdicts(None) and "\tissue\t" in to.read_text(encoding="utf-8")


def test_chapters_write_repeated_lines_out(tmp_path):
    assert batches.chapters(ROOT / "docs/synopsis.md", tmp_path) == 0
    lines = "".join(p.read_text(encoding="utf-8") for p in tmp_path.glob("*.txt")).splitlines()
    repeats = [n for n, line in enumerate(lines) if "| same text as " in line]
    assert repeats and all(lines[n + 1].strip() for n in repeats)


def test_paired_names_agree():
    entries = batches.index()
    assert batches.name_pairs(entries) == []
    entries["name:170"] = {**entries["name:170"], "en": "Laycov"}
    assert len(batches.name_pairs(entries)) == 1
