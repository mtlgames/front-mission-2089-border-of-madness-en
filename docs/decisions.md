# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D9 come from the owner's standing answers, given to every harness run.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-26 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first) |
| D2 | 2026-12-26 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-26 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-26 | Abbreviations | engine work first (default), abbreviate | Skill default: engine work first, abbreviate only as a flagged last resort (not asked) |
| D5 | 2026-12-26 | Graphics text left in Japanese | none (default), list | Translate all (titles, menus, banners, cards); keep the original Japanese logo only if there is no official English version |
| D6 | 2026-12-26 | Specs and plans | need approval, pre-approved | Pre-approved; go through every checkpoint without asking |
| D7 | 2026-12-26 | Existing saves or savestates | - | None provided; build the debug tool |
| D8 | 2026-12-26 | Review agent | claude, codex, opencode, antigravity | `antigravity:gemini-4-neon-high` (harness setting; it wins over this file) |
| D9 | 2026-12-26 | Publishing | - | Commit and push to main; never `gh release create`, never change the repo's visibility. The run ends at a built, verified release zip |
