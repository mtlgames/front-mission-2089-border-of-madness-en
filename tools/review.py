"""Text reviews through the project's review agent (docs/decisions.md): one prompt per job, a few at a time.

    python -X utf8 tools/review.py batches b001 b002 ... [--per 3] [--jobs 4]   -> work/review/<first>-<last>.md
    python -X utf8 tools/review.py story [CHAPTER_GLOB] [--per 3] [--jobs 4]    -> work/qa/story/reviews/<chapter>.md
    python -X utf8 tools/review.py verdicts   -> work/qa/story/verdicts/story.tsv, once the story FIXES are dealt with

A job whose answer exists is skipped: delete the file to run it again. Each answer ends in a "FIXES" block, id<TAB>English;
read it, then put the good ones through `batches.py fix`.
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parent.parent
AGENT = "codex"


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def slots(body):
    """The synopsis: its overview and rulings, and the sections of the slots whose entries `body` holds."""
    head, *sections = re.split(r"(?m)^(?=## \d\d - )", text("docs/synopsis.md"))
    want = {m[1] for m in re.finditer(r"(?:station|tactics)_(\d\d)\w*:\d", body)}
    return head + "".join(s for s in sections if s[3:5] in want)


def ask(brief, body, out):
    if out.exists() and out.stat().st_size:
        return f"{out.name}: kept"
    out.parent.mkdir(parents=True, exist_ok=True)
    prompt = "\n\n".join([text(brief), "Everything you need is below; open no files and run no commands.",
                          "# glossary.md\n" + text("glossary.md"), "# docs/style-reference.md\n" + text("docs/style-reference.md"),
                          "# docs/synopsis.md (the slots at hand)\n" + slots(body), body])
    run = subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/review_agent.py", AGENT, "--out", str(out)],
                         input=prompt, encoding="utf-8", capture_output=True, cwd=ROOT)
    return f"{out.name}: {'done' if run.returncode == 0 else 'FAILED ' + (run.stderr or run.stdout)[-300:]}"


def verdicts():
    """The story reports' `ok - ...` / `issue - ...` lines as qa_gate verdicts; an issue counts as fixed: run this only
    after its FIXES are applied or turned down."""
    done, bad = {}, []
    for f in sorted((ROOT / "work/qa/story/reviews").glob("*.md")):
        for part in re.split(r"(?m)^# (?=\d\d_)", f.read_text(encoding="utf-8"))[1:]:
            m = re.search(r"(?m)^(ok|issue)\W+(.+)$", part)
            name = part.split()[0].removesuffix(".txt")
            if m:
                done[name] = f"{name}\t{'ok' if m[1] == 'ok' else 'fixed'}\t{m[2].strip()}\n"
            else:
                bad.append(name)
    out = ROOT / "work/qa/story/verdicts"
    out.mkdir(parents=True, exist_ok=True)
    (out / "story.tsv").write_text("".join(done.values()), encoding="utf-8", newline="\n")
    print(f"{len(done)} verdicts; no verdict line in: {bad or 'none'}")
    return bool(bad)


def main():
    if sys.argv[1:] == ["verdicts"]:
        return verdicts()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=("batches", "story"))
    ap.add_argument("names", nargs="*")
    ap.add_argument("--per", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    if a.kind == "batches":
        groups = [a.names[i:i + a.per] for i in range(0, len(a.names), a.per)]
    else:
        files = sorted((ROOT / "work/qa/story/chapters").glob(a.names[0] if a.names else "*.txt"))
        groups = [files[i:i + a.per] for i in range(0, len(files), a.per)]

    def job(group):
        if a.kind == "story":
            name = group[0].stem[:2] + "-" + group[-1].stem[:2]
            body = "\n\n".join(f"# CHAPTER FILE {f.name}\n{f.read_text(encoding='utf-8')}" for f in group)
            return ask("docs/story-reviewer-brief.md", body, ROOT / "work/qa/story/reviews" / f"{name}.md")
        name = f"{group[0]}-{group[-1]}"
        pairs = ROOT / "work/review" / f"{name}.txt"
        subprocess.run([sys.executable, "-X", "utf8", "tools/batches.py", "pairs", *group, "--out", str(pairs)],
                       cwd=ROOT, check=True, capture_output=True)
        return ask("docs/reviewer-brief.md", "# PAIRS FILE\n" + pairs.read_text(encoding="utf-8"), pairs.with_suffix(".md"))

    failed = 0
    with ThreadPoolExecutor(a.jobs) as pool:
        for line in pool.map(job, groups):
            failed += "FAILED" in line
            print(line, flush=True)
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
