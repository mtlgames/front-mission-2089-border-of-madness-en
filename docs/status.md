# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool: works, not passed. 177/188 scenes reached (2026-12-26). Last build: plain copy of the dump, boots to the title.
- **Phase 2 done so far:** save layout + editor, `tools/debug/regen.py` (base, command post, mercenary, mission battle,
  title/menu/name-entry/credits scenes), string viewer `view.py` (checked on 4 ids). Details: `docs/re/save.md`.
- **Phase 1 done:** `docs/re/text.md` (`.msg` format, glyph-index encoding, font with proportional Latin, ASCII table),
  `docs/re/graphics.md` (Japanese drawn as graphics), `tbl/jp.tbl`, `tools/msg.py`, `tools/gfxsweep.py`.
- **Done:** Phase 0 setup: repo wired, DeSmuME QA fork qa-6 in `tools/desmume/`, selfcheck ok with `--mash-key t128,96`, guard blocks the canary in session, smoke route `tools/routes/boot.txt` reaches the title.
- **Next (to pass phase 2):**
  1. Hangar (`格納庫`), shop/setup and arena scenes: not on a mission-1 save's base menu. Find what hides the items
     (ov6 `FCLT` records from `021D5D88`, menu table `021D6208`), add scenes that open every submenu.
  2. `go_27`, `go_34`-`37`, `go_39`, `go_41`-`44`, `go_46` stay black after the world map (idle loop, map never
     loaded; guess: the script needs squad/flag state the mission-1 save lacks). Command-post talk first did not help.
  3. Battle result and game-over screens have no scene yet.
- Later: phase 5 must prove the U+E8xx code meanings.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
