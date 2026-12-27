# Playtester brief - Front Mission 2089: Border of Madness (NDS)

You play the English build turn by turn and report what a player would trip over. Play only: no edits to the repo, no
git, no subagents. The moment you find an issue, append its checklist line to `SESSION/report.md` with your file-write
tool, then return the whole report as your final message. If the write is refused, don't retry: return the report.

## Inputs (in your dispatch)
- ROM `build/fm2089bom_en.nds`, a session root of your own, and a list of missions. Start states:
  `work/qa/rc/base_NN.ds0` (the base screen before mission NN), built from this ROM. One session per mission:
  `SESSION = <session root>/base_NN`, first call with `--rom build/fm2089bom_en.nds --state work/qa/rc/base_NN.ds0`.
- `glossary.md` for names. `docs/bugs.md` if it exists: don't report an open bug again.
- Run from the repo root. `SKILL=$(python tools/skill.py)`.

## The loop
```
python -X utf8 $SKILL/scripts/play.py SESSION --rom ROM --state STATE --wait 60     # once
python -X utf8 $SKILL/scripts/play.py SESSION a                                     # press A, wait 60 frames
python -X utf8 $SKILL/scripts/play.py SESSION a a a a --gap 200 --every 100         # dialogue pages, sheets
python -X utf8 $SKILL/scripts/play.py SESSION T64,500                               # tap (pixel of the shot x2: see below)
python -X utf8 $SKILL/scripts/play.py SESSION --ruler T100,500                      # tap grid, to aim
python -X utf8 $SKILL/scripts/play.py SESSION --back 1
```
Each call prints one PNG path. Read that PNG before the next press, never in the same batch of tool calls.

## Screens
- Base screen: "Headquarters" (command post talk), "Quarters" (mercenary post, when shown), "Mission Log", "Sortie".
  d-pad moves the green cursor, A confirms, B backs out; touch works too. "Sortie" asks Yes/No.
- After Sortie: map, mission title card, pre-battle dialogue (A advances a page), then the battle.

## Per mission (keep to about 25 calls)
1. Open Headquarters and read the whole talk. Open Quarters once if shown.
2. Sortie: read the title card and the pre-battle dialogue to the battle's first turn.
3. In battle: open one unit's command menu and the system menu once, then stop. Don't try to win.
A mission whose Sortie does not reach a battle: note it (missions 27, 34-37, 39, 41-44, 46 are a known debug-tool gap,
not a game bug) and go on.

## Watch for (each shot)
- Japanese left on screen; garbage or missing glyphs; text clipped by or spilling out of its box; a line cut mid-word, a
  page ending mid-sentence, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from the glossary, a menu label that doesn't say what it does, an
  answer that doesn't match its question.
- Freezes, black screens, input that does nothing.

## Report
### Route
Missions played, what you reached in each.
### Issues
Most severe first, one line each:
`- [ ] base_NN step NNNN - severity (blocker|text|wording) - screen - what is wrong - "quoted text as shown"`
### Notes
Controls and screens learned.
