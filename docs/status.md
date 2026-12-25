# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool: works, not passed (2026-12-26). Arena result screen now has a scene; missing: 11 departure battles and a repeatable game-over scene (`go_over`, see `docs/re/save.md` "Battle screens"). Last build: plain copy of the dump, boots to the title.
- **Phase 2 done so far:** save layout + editor, `tools/debug/regen.py` (base, command post, mercenary, mission battle,
  title/menu/name-entry/credits, hangar/setup/shop/sell/collection/arena-battle scenes), string viewer `view.py`
  (checked on 4 ids). Details: `docs/re/save.md`.
- **Phase 1 done:** `docs/re/text.md` (`.msg` format, glyph-index encoding, font with proportional Latin, ASCII table),
  `docs/re/graphics.md` (Japanese drawn as graphics), `tbl/jp.tbl`, `tools/msg.py`, `tools/gfxsweep.py`.
- **Done:** Phase 0 setup: repo wired, DeSmuME QA fork qa-6 in `tools/desmume/`, selfcheck ok with `--mash-key t128,96`, guard blocks the canary in session, smoke route `tools/routes/boot.txt` reaches the title.
- **Next (to pass phase 2):**
  1. `go_27`, `go_34`-`37`, `go_39`, `go_41`-`44`, `go_46` stop at the sortie selection screen; the battle after it
     aborts: the script looks for sortie pilots that never became units. Traced in `docs/re/save.md`
     "Departure abort". Next step: find the roster the script reads in save slot 1 (serialiser; `watch_r.lua`),
     or decode mission 27's script to see what gates its `0209A434` calls.
  2. If that fails too, record the 11 battles as a known gap in `docs/decisions.md` (their text is viewable with
     `view.py`) and pass the phase on the other scenes; the owner pre-approved such calls (D6).
  Then run the full `regen.py` once before flipping `passes`.
- Later: phase 5 must prove the U+E8xx code meanings.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
