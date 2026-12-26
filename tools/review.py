"""Text reviews through the project's review agent (docs/decisions.md): one prompt per job, a few at a time.

    python -X utf8 tools/review.py batches b001 b002 ... [--per 3] [--jobs 4]   -> work/review/<first>-<last>.md
    python -X utf8 tools/review.py story [CHAPTER_GLOB] [--jobs 4]   one reviewer per chapter -> work/qa/story/reviews/
    python -X utf8 tools/review.py rest [--jobs 4]   every shipped line in no batch or chapter review (menus, names, part
                                                     descriptions by pattern) -> work/review/ui_NN.md
    python -X utf8 tools/review.py verdicts [--polish docs/polish.md]   -> work/qa/story/verdicts/, one per chapter

A batch job whose answer exists is skipped: delete the file to run it again. A story report counts only for the chapter
text it read (<chapter>.sha1 beside it): `story` runs again for every chapter that changed, `verdicts` writes nothing for
one. A verdict is the reviewer's own: after an `issue`, fix the line (or put the ruling into the slot's section of
docs/synopsis.md, which the reviewer reads), regenerate the chapters and review again. --polish: file the Minors there.
Each answer ends in a "FIXES" block, id<TAB>English; read it, then put the good ones through `batches.py fix`.
"""
import argparse
import hashlib
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import batches
from skill import SKILL

ROOT = Path(__file__).resolve().parent.parent
STORY = ROOT / "work/qa/story"
AGENT = "codex"
UI_NOTE = """This job is interface text, not story: menus, message bars, battle messages, unit and mission names, part
descriptions. Judge what the player is told: which action, on whose side, in which state, with which number or name.
Most entries come from different screens, so a neighbour is not always context. [v0] is the hero's name, [v1] another
pilot's, [v2] odds or an item, [v3] [v4] [v7] amounts, [v5] [v8] paints, [v6] [v9] [v10] [v12] a part or weapon, [v14] a
skill, [v15] a part or a sort order. Ruled already: a name variable that starts a row in the Japanese must start one in the
English too (the game can drop it elsewhere); part names stay as the game's own Latin list has them, so a Japanese name in
kana beside a different-looking Latin one is no mistake; rows of the part descriptions are abbreviations in the Japanese
written out in English. Files of part descriptions list each different first row and each different pattern of stat rows
once: a fix for a pattern names the first id and says "pattern" in the issue line."""


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def slots(body):
    """The synopsis: its overview and rulings, and the sections of the slots whose entries `body` holds."""
    head, *sections = re.split(r"(?m)^(?=## \d\d - )", text("docs/synopsis.md"))
    want = {m[1] for m in re.finditer(r"(?m)^(?:>> |   )?(?:station|tactics)_(\d\d)\w*:\d", body)}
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


def report(chapter):
    """(the chapter's report, whether it was written about the text the chapter holds now)"""
    out = STORY / "reviews" / f"{chapter.stem}.md"
    read = out.with_suffix(".sha1")
    return out, out.exists() and read.exists() and read.read_text() == hashlib.sha1(chapter.read_bytes()).hexdigest()


def story_job(chapter):
    out, current = report(chapter)
    if current:
        return f"{out.name}: kept"
    data = chapter.read_bytes()
    out.unlink(missing_ok=True)
    done = ask("docs/story-reviewer-brief.md", f"# CHAPTER FILE {chapter.name}\n{data.decode('utf-8')}", out)
    if "FAILED" not in done:
        out.with_suffix(".sha1").write_text(hashlib.sha1(data).hexdigest())
    return done


def verdicts(polish):
    """One qa_gate verdict per chapter from its current report, unchanged: an issue stays an issue."""
    bad = []
    for chapter in sorted((STORY / "chapters").glob("*.txt")):
        out, current = report(chapter)
        to = STORY / "verdicts" / f"{chapter.stem}.tsv"
        to.unlink(missing_ok=True)
        if not current:
            bad.append(f"{chapter.stem}: no report on its current text")
        elif (run := subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/qa_gate.py", "verdict", str(out), str(to),
                                     *(["--polish", polish] if polish else [])],
                                    cwd=ROOT, capture_output=True, encoding="utf-8")).returncode:
            bad.append(f"{chapter.stem}: {(run.stdout + run.stderr).strip()}")
        elif "\tissue\t" in (said := to.read_text(encoding="utf-8")):
            bad.append(said.strip())
    print("\n".join(bad + [f"{len(bad)} chapters without an ok"]))
    return bool(bad)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=("batches", "rest", "story", "verdicts"))
    ap.add_argument("names", nargs="*")
    ap.add_argument("--per", type=int, default=3, help="batches per reviewer")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--polish")
    a = ap.parse_args()
    if a.kind == "verdicts":
        return verdicts(a.polish)
    if a.kind == "batches":
        groups = [a.names[i:i + a.per] for i in range(0, len(a.names), a.per)]
    elif a.kind == "rest":
        groups = batches.unreviewed_pairs()
    else:
        groups = sorted((STORY / "chapters").glob(a.names[0] if a.names else "*.txt"))

    def job(group):
        if a.kind == "story":
            return story_job(group)
        if a.kind == "rest":
            return ask("docs/reviewer-brief.md", f"{UI_NOTE}\n\n# PAIRS FILE\n" + group.read_text(encoding="utf-8"),
                       group.with_suffix(".md"))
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
