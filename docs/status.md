# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool: not started. Last build: plain copy of the dump (2026-12-26), boots to the title.
- **Phase 1 done:** `docs/re/text.md` (`.msg` format, glyph-index encoding, font with proportional Latin, ASCII table),
  `docs/re/graphics.md` (Japanese drawn as graphics), `tbl/jp.tbl`, `tools/msg.py`, `tools/gfxsweep.py`.
- **Done:** Phase 0 setup: repo wired, DeSmuME QA fork qa-6 in `tools/desmume/`, selfcheck ok with `--mash-key t128,96`, guard blocks the canary in session, smoke route `tools/routes/boot.txt` reaches the title.
- **Next:** Phase 2: debug tool (`tools/debug/warp.lua`, `scenes.tsv`): find scene/mission ids and flags in RAM
  (station/tactics message groups and mission cards give the ids). Phase 5 must prove the U+E8xx code meanings.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
