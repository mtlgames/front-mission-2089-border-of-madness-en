# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate: not started. Last build: no English yet, byte-identical to the dump, smoke ok.
- **Phase 5 done (2026-12-26):** marker ROM (`tools/build.py --marker`) boots and tours without a halt; every group has a
  budget and shot in `docs/boxes.tsv`; width gate `tools/fit.py`; codes, drawing and box limits in `docs/re/text.md`.
  The game's own font is proportional, so no font hack. Gaps: `Result` (mission result) and the save list's
  NO DATA / CLEARED / BROKEN cells were never on screen, their budgets are inferred; battle item, skill and link screens
  not toured. Second strings (`b` ids), `WindowMessageForTest` and most of `dummy` are never drawn: no English.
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
- **Next (phase 6):** glossary, then translate the groups in `docs/boxes.tsv` (wrap `-` groups need none) and redraw the
  rows of `docs/re/graphics.md`. Static text wider than its surface crashes the game: run `tools/fit.py` on every batch.
  Own task: name entry offers only kana; give it Latin letters (`font` group) and the default name "Storm" (its storage
  is not found yet, and existing saves keep the Japanese name).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
