# Translator brief - Front Mission 2089: Border of Madness (Nintendo DS, 2008)

You translate part of the Japanese script into English for a fan patch. Turn-based mecha strategy: a mercenary squad under
an amnesiac captain; grim conspiracy plot, comic banter in the base.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the next.
Do all translation yourself; do not dispatch subagents. Never edit `tools/`, `script/` or `glossary.md`.
Read files over ~4 KB in parts (Read with offset/limit, about 60 lines); a whole read of a big file comes back cut.

## Read first
1. `docs/style-reference.md` - voices and example pairs. Match them.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch; `glossary.md` "Style rules" once.
3. `docs/synopsis.md`: the "Overview" and "Rulings" parts at the top, the sections of the slots your batches cover (NN in
   `station_NN` / `tactics_NN`; `grep -n "^## "` finds them) and the "Traps" list for that range at the end. Spellings there may be
   older proposals: the glossary wins. Don't give a reveal away early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>box<TAB>limit<TAB>Japanese`. ` / ` is a line break in the Japanese (translate the box as one utterance).
limit = rows x characters per row for the English (e.g. 3x39): keep the line under it, the check measures real pixels.
`station_*` = talk at the base (story order, some of it optional talk), `tactics_*` = battle dialogue, `choice` = an answer the
player picks. Ids that repeat an earlier line are left out (they get the same English): a gap in the numbers is normal.

## Output: `work/tl/<batch>.out.tsv`, written with the Write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--` for a break in speech.
Do NOT write the speaker's name (the game's name row is added by the build). Do NOT wrap: write each box as one running line;
the build wraps it. Write `[n]` only where a break must stay: between headed list items (Victory condition / Defeat
condition / turn limits), or a new paragraph of a long explanation. No backslashes.

## Validate
`python -X utf8 tools/batches.py check <batch>` from the repo root; fix every reported id until it prints OK.
Dry-run a long line with `python -X utf8 tools/batches.py fit "text" --id <id>` (shows the wrapped rows).

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- It must read as dialogue written in English. Check each line against its neighbours: who is meant, who acts, what the
  omitted subject is. If the synopsis says the sex is unknown, write around he/she.
- Keep the speaker audible (docs/style-reference.md). JP register markers must turn into English devices, not vanish. A line
  any speaker could have said is a mistake.
- Names and terms exactly as in the glossary. Never abbreviate to fit: rephrase shorter. If a line can't fit without losing
  meaning, keep the meaning and report `LONG: id`.
- Honorifics: keep -san after a name (Rain-san), Western name order. 隊長 = "Captain", [v0]隊長 = "Captain [v0]"; it may be left out
  where English would not repeat it. 司令 = "Commander".
- ヴァンツァー = wanzer, WAP = WAP, as the line has it. 了解 = "Roger" in battle, "Understood" / "Got it" at the base, by voice.
- 「」 -> "...", 『』 -> '...', … -> `...`, ！？ -> `!?`, 【メニュー名】 -> "Menu Name", （thought or whisper） -> ( ).
- Placeholders: copy `[v0]` (the hero's name, the player can change it: up to 6 letters) and every other [code] the same number of times.
- Victory lines: "Victory condition:[n]...", "Defeat condition:[n]...".
- Never leave a line in Japanese word order or as a string of nouns; never invent profanity stronger than the Japanese.

## Consistency
For a recurring name or term not in the glossary, pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
