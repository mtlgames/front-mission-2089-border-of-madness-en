# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check: not started. Last build: whole script and pictures in English, smoke ok.
- **Phase 6 done (2026-12-26):** all 54 batches merged (every drawn string has English); Codex reviewed every batch and
  all 61 story chapters (`tools/review.py`), findings applied or turned down (D16-D18). Pictures: `tools/gfx.py`, every row
  of `docs/re/graphics.md`. Default name "Storm" works in the name entry and in new games.
- **Phase 6 review fixes (2026-12-26):** chapters write repeated lines out in full; one Codex reviewer per chapter, its
  verdict tied to the exact text it read (D21), reviewed again after each fix until 61/61 were `ok`; Minors in
  `docs/polish.md`. Mission 02's objective tested in the emulator (D20). `batches.py check` compares the Latin and Japanese
  name lists. Not yet seen in game: the "Quarters" icon and the "Missileer" portrait (checked as pictures only).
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
- **Next (phase 7):** `romdiff.py` with the allowed ranges (`.msg`, `msgcmn.fnt`, the pictures of `tools/gfx.py`,
  overlays 3 and 14 for the name), tick `docs/polish.md`, then one check command. Text changes: `batches.py fix FILE.tsv`,
  then `batches.py chapters`, `review.py story`, `qa_gate.py init`, `review.py verdicts` (an `issue` stays one: fix, repeat).
- **For phase 8:** pictures not yet seen in game are named in `docs/re/graphics.md`; the battle command menu's weapon rows
  use the same new layout as the Colosseum's, which was checked.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
