# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build: not started. Last build: no-edit ndspy repack, byte-identical, smoke ok.
- **Phase 4 done (2026-12-26):** `script/*.json` (155 files, 11,670 strings, 9,110 unique) from `tools/extract.py`;
  byte-exact roundtrip in `tests/test_extract.py`. `tbl/jp.tbl` checked glyph by glyph (16 misreads fixed).
- **Phase 3 done (2026-12-26):** `tools/build.py` repacks through `tools/ndsrom.py`; test `tests/test_identity.py`.
- **Phase 2 done (2026-12-26):** save layout + editor, `tools/debug/regen.py` 201/201 scenes (base, command post,
  mercenary, mission battle, title/menu/name-entry/credits, hangar/setup/shop/sell/collection/arena, game over), string
  viewer `view.py` (checked on 4 ids). Details: `docs/re/save.md`. Known gap: 11 departure battles (D10).
  Full regen takes ~35 min; never run two at once (shared `work/states/_run`).
- **Phase 1 done:** `docs/re/text.md` (`.msg` format, glyph-index encoding, font with proportional Latin, ASCII table),
  `docs/re/graphics.md` (Japanese drawn as graphics), `tbl/jp.tbl`, `tools/msg.py`, `tools/gfxsweep.py`.
- **Done:** Phase 0 setup: repo wired, DeSmuME QA fork qa-6 in `tools/desmume/`, selfcheck ok with `--mash-key t128,96`, guard blocks the canary in session, smoke route `tools/routes/boot.txt` reaches the title.
- **Next (phase 5):** font/VWF decision (the game already draws Latin proportionally, guess), English encoder from the
  font's ASCII table, marker build (`msg.build`), box widths per `box` group + `docs/boxes.tsv`, name entry (`font`).
  Prove the `[...]` code meanings (U+E8xx), and whether `dummy` / `WindowMessageForTest` are shown anywhere.
  Not checked: u16 glyph-index strings in arm9/overlays (the marker tour is the check).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
