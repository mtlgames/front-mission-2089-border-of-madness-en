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
| D8 | 2026-12-26 | Review agent | claude, codex, opencode, antigravity | `antigravity:gemini-4-neon-high` (harness setting; it wins over this file). Replaced by D11 |
| D9 | 2026-12-26 | Publishing | - | Commit and push to main; never `gh release create`, never change the repo's visibility. The run ends at a built, verified release zip. Replaced by D32 for v1.0 |
| D10 | 2026-12-26 | Battles of missions 27, 34-37, 39, 41-44, 46 have no warp (departure aborts) | keep tracing the script roster; record as a gap | Recorded as a known gap (pre-approved by D6): the scenes are warped up to the sortie selection screen, their strings are viewable with `tools/debug/view.py`, and `go_26` covers the battle UI. Reopen if `textcover.py` or a player report needs one of these battles |
| D11 | 2026-12-26 | Review agent | - | `codex` (harness setting; it wins over this file) |
| D12 | 2026-12-26 | Font | the game's own font; a new font; VWF hack | The game's own: it is proportional already. Only a 3 px space is added (D6) |
| D13 | 2026-12-26 | Part names (`parts_menu_*`) and difficulty rows | keep; rewrite | Keep: English or numbers in the original (D6) |
| D14 | 2026-12-26 | Pictures with Japanese | art files in the repo; drawn by the build | Drawn by `tools/gfx.py` from the ROM's own pictures: no original art in the repo. The title's katakana line is dropped; the web page's tiny unreadable body text is invented filler on the same subject (D6) |
| D15 | 2026-12-26 | 闘技場 against アリーナ | one word; two | Two: the base's is the Colosseum, the cities' are Arenas (D6) |
| D16 | 2026-12-26 | 脳筋 / バイ菌 pun | literal; new pun | meathead / pinhead (D6) |
| D17 | 2026-12-26 | Weapon descriptions | two rows as in Japanese; three | Three rows, so the battle menu's "ammo left" goes on the last one: "Range 1  Ammo ∞  Left: ∞" (D6) |
| D18 | 2026-12-26 | Lines the original gives to the wrong speaker (station_15:068, 15:071, 32:024) | keep; correct | Corrected with a `label` in the script entry (D6) |
| D19 | 2026-12-26 | Default hero name | ストーム; Storm | "Storm", in both places the game keeps it (`build.default_name`). Existing saves keep the name they hold (D6) |
| D20 | 2026-12-26 | Training mission 02: the objective says "shoot down", Falcon says "disable" | "Disable all enemies"; keep "Shoot down" | Keep "Shoot down all enemies or reach Point B": tested in the emulator, disarmed trainees do not count, destroyed ones do (`docs/re/save.md`). Falcon's lines now read as restraint on the way to Point B (D6) |
| D21 | 2026-12-26 | Story-pass verdicts | an issue counts as fixed once its fix is applied; review again | Review again: a verdict belongs to the exact chapter text the reviewer read (`tools/review.py`), one reviewer per chapter (D6) |
| D22 | 2026-12-26 | Colosseum, Quarters, hangar lines with a name in them | reorder freely; name first | The name starts its row as in the Japanese ("[v1] faces this opponent."), and `batches.py check` enforces it: the game can drop a moved name. Paint names (hanger:047, 049) stay behind their label, seen whole on screen, against the reviewer's advice (D6) |
| D23 | 2026-12-26 | Pilot captions in overlay 3 | leave the original spellings; follow the names | Follow the names (`build.pilot_captions`), so heading and caption always agree (D6) |
| D24 | 2026-12-26 | Weapon descriptions made by rule | names only; name and type | The type and "Built-in" are written out where the Japanese has them (Grenade, Vulcan, Launcher, Rifle, Bazooka) (D4) |
| D25 | 2026-12-26 | Last polish items: name-entry opening page, ending scroll, "Joe the Apache" caption, typed-name spacing | patch overlay code; shorten the caption; leave | Leave the kana page first (the grid is drawn by overlay code) and the full-width gaps of the entry box; the caption is clipped as the original is; the ending scroll is checked in phase 8 (D6) |
| D26 | 2026-12-26 | Phase 7 review: 93 pixels recoloured outside the redrawn areas in 10 screens short of tiles | accept, listed per screen; shrink the English; grow the tile files | Accept (run default): colour only, channel change at most 24, counts pinned in `tests/test_gfx.py` (D6) |
| D27 | 2026-12-27 | Part descriptions: the hangar and Parts Data panels show two rows, so Power and Weight were cut off (replaces D17) | three rows; shorter lines; patch the panels | Two rows as in Japanese, "ZENITH Body[n]Def 10  HP 33  Power 60  Weight 24"; Def and Atk are the only short forms, a mount word (Hand/Shoulder) goes when row 1 is too wide, "Ammo left" has the third row in battle (D6) |
| D28 | 2026-12-27 | Visual QA: a sentence ending in one word on its own row or page | leave; rewrite about 70 lines; wrap differently | The wrap moves a second word down with it, and keeps "Point B" and "Delta 1" on one row; no rewriting (D6) |
| D29 | 2026-12-27 | "Bullet", "AT", "DF" and the captions under the set-up slots, English in the original | redraw to match the glossary; leave | Leave: the original developers' English, readable at game size (D6) |
| D30 | 2026-12-27 | Slot 54 defeat condition (the machine that carries Aisha) | "the WAP carrying Aisha"; "Aisha's carrier"; "[v0] or Aisha is shot down." | The last: the box holds 4 rows and the exact wording needs 5 with a full-width hero name; same form as slots 50 and 58 (D6) |
| D31 | 2026-12-27 | The line typed after the name entry (確認 alone; ours was a lone "check", human QA report 001) | "Verified"; "Confirmed" (55 px, room for 48) | "Verified", from its own cells of the strip. Accepted by the owner in the QA tab |
| D32 | 2026-12-27 | Publishing | - | The owner asked to publish v1.0 after the human QA session: repo public, GitHub release v1.0, then clean up. Replaces D9 for v1.0 only; a later release needs the owner's word again |
