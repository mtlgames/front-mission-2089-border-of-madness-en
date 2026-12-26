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


def test_names_stay_at_the_row_start():
    e = {"id": "city_common:047", "box": "city_common", "jp": "[v1]の対戦相手です。[n]オッズ[v2]"}
    assert batches.moved_names(e, "Your opponent is [v1].[n]Odds: [v2]")
    assert not batches.moved_names(e, "[v1] faces this opponent.[n]Odds: [v2]")
    assert not batches.moved_names({**e, "box": "station"}, "Your opponent is [v1].[n]Odds: [v2]")


def test_unreviewed_lists_what_no_reviewer_read(tmp_path, monkeypatch):
    monkeypatch.setattr(batches, "ROOT", tmp_path)
    folder = tmp_path / "work/review"
    row = {"box": "parts_help_arm", "jp": "ガルボ：腕／格[n]防　16　HP　25", "en": "GALVO: Fight[n]Defense 16  HP 25"}
    entries = {"a:1": row, "a:2": {**row, "dup": "a:1"}, "a:3": {**row, "dup": "a:1", "en": "Other"},
               "a:4": {**row, "en": "GALVO: Fight[n]Defense 61  HP 25"}}
    batches.parts_pairs({"a:1": row, "a:4": entries["a:4"]}, folder / "ui_01.txt")
    said = (folder / "ui_01.txt").read_text(encoding="utf-8")
    assert "x2 |" in said and ">> a:4 |" in said.split("## Numbers differ")[1]
    (tmp_path / "docs").mkdir()
    assert batches.approve(entries) == 1 and not batches.approved()  # a pairs file without a report counts for nothing
    (folder / "ui_01.md").write_text("Approved", encoding="utf-8")
    assert batches.approve(entries) == 1 and list(batches.unreviewed(entries)) == ["a:3"]
    (folder / "ui_01.md").unlink()  # a clone: the committed digests are enough, and an edited line is not covered
    entries["a:4"] = {**entries["a:4"], "en": "Changed"}
    assert list(batches.unreviewed(entries)) == ["a:3", "a:4"]


def test_paired_names_agree():
    entries = batches.index()
    assert batches.name_pairs(entries) == []
    entries["name:170"] = {**entries["name:170"], "en": "Laycov"}
    assert len(batches.name_pairs(entries)) == 1
