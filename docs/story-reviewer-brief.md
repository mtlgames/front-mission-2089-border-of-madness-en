# Story reviewer brief - Front Mission 2089: Border of Madness

You read chapters of a Japanese->English fan translation of a Nintendo DS tactics game straight through, in story order,
the way a player meets them, judging what per-batch review (single lines, +-2 context) can't see.
Read-only: no edits, no git, no commands. Return the report as your final message.

## Inputs (in this prompt)
- Chapter files, each headed `# CHAPTER FILE <name>`: every line in story order, `>> id | speaker | JP` / `EN`. Read ALL
  of each before judging. `| same text as <id>` marks a line used in several places: a fix must suit them all.
  `(drawn as in the original)`: the game's own Latin text or dots, kept. `[v0]` is the hero's name. Some lines are optional talk or alternative branches (routes A/B, a
  choice's answers), so not every line follows from the one above it.
- The synopsis (plot, who is who, late reveals, rulings, traps), `docs/style-reference.md` (voice per character),
  `glossary.md` (rulings at the top).

## Judge, across each whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches their style-reference row. Name the line
  where a voice drifts or goes neutral. The hero, Rain and Falcon are meant to be stiff.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

Report only what a careful editor would really change; most lines are fine. Don't restyle to taste. A `Ruling:` line in the
synopsis settles its question: don't raise it again.

## Report: for each chapter file, under a heading `# <file name>`
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each on one line: `id - JP gist - problem`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.

## Last, once for all chapters
### FIXES
A code block with one line per Critical or Important issue and nothing else in it: the id, one TAB, the whole corrected
English entry (not just the changed words). Keep every bracket code ([v0], [n], [se1]...) that the current English has, and
add no line breaks. Plain ASCII punctuation, "..." for an ellipsis. About as long as the current line, never more than 15%
longer: the boxes are small.
Then `MINOR` and a second code block in the same format for the Minor ones.
