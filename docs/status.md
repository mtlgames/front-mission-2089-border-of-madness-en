# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool: works, not passed (2026-12-26). Every row of `scenes.tsv` is reached, but the rows do not yet cover everything (see Next). Last build: plain copy of the dump, boots to the title.
- **Phase 2 done so far:** save layout + editor, `tools/debug/regen.py` (base, command post, mercenary, mission battle,
  title/menu/name-entry/credits, hangar/setup/shop/sell/collection/arena-battle scenes), string viewer `view.py`
  (checked on 4 ids). Details: `docs/re/save.md`.
- **Phase 1 done:** `docs/re/text.md` (`.msg` format, glyph-index encoding, font with proportional Latin, ASCII table),
  `docs/re/graphics.md` (Japanese drawn as graphics), `tbl/jp.tbl`, `tools/msg.py`, `tools/gfxsweep.py`.
- **Done:** Phase 0 setup: repo wired, DeSmuME QA fork qa-6 in `tools/desmume/`, selfcheck ok with `--mash-key t128,96`, guard blocks the canary in session, smoke route `tools/routes/boot.txt` reaches the title.
- **Next (to pass phase 2):**
  1. `go_27`, `go_34`-`37`, `go_39`, `go_41`-`44`, `go_46` stop at the sortie selection screen; the battle after it
     aborts (game assert). Likely needs squad data: see `docs/re/save.md` "Departure scenes".
  2. Battle result and game-over screens have no scene yet.
  Do not flip phase 2 until both are reached (`regen.py` exit 0 alone does not prove them).
- Later: phase 5 must prove the U+E8xx code meanings.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
