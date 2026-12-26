# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract: not started. Last build: no-edit ndspy repack, byte-identical to the dump, smoke ok.
- **Phase 3 done (2026-12-26):** `tools/build.py` repacks through `tools/ndsrom.py`; test `tests/test_identity.py`.
- **Phase 2 done (2026-12-26):** save layout + editor, `tools/debug/regen.py` 201/201 scenes (base, command post,
  mercenary, mission battle, title/menu/name-entry/credits, hangar/setup/shop/sell/collection/arena, game over), string
  viewer `view.py` (checked on 4 ids). Details: `docs/re/save.md`. Known gap: 11 departure battles (D10).
  Full regen takes ~35 min; never run two at once (shared `work/states/_run`).
- **Phase 1 done:** `docs/re/text.md` (`.msg` format, glyph-index encoding, font with proportional Latin, ASCII table),
  `docs/re/graphics.md` (Japanese drawn as graphics), `tbl/jp.tbl`, `tools/msg.py`, `tools/gfxsweep.py`.
- **Done:** Phase 0 setup: repo wired, DeSmuME QA fork qa-6 in `tools/desmume/`, selfcheck ok with `--mash-key t128,96`, guard blocks the canary in session, smoke route `tools/routes/boot.txt` reaches the title.
- **Next (phase 4):** extract the 155 `.msg` files (`tools/msg.py`) to the repo's text format with a roundtrip test
  and full coverage (`references/pipeline.md` §Extract); set the phase 4 `check` in `docs/status.json`.
- Later: phase 5 must prove the U+E8xx code meanings.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
