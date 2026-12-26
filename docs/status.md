# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator: started, no sheet reviewed yet. Last build `9fe9818c`; smoke not run on it yet.
- **Phase 8 so far (2026-12-27):** message boxes hold 227 px, not 228 (a 228 px row got a blank row after it; about 230
  rows re-wrapped, 6 part texts reworded and reviewed). New tools: `tools/debug/viewall.py` (every message-box text in the
  game, glyphs and rows checked; resumable, 39 of 385 blocks done in `work/qa/view_all`), `swap.py` (terrain panel;
  untested), `sheets.py` (runs -> review sheets and `work/qa/cover`; untested), `regen.py --shot-every`, an English base
  save (`work/saves/base_en.dsv`), `build/strings.tsv` + `text.tsv`, `docs/visual-qa-brief.md`.
- **Phase 8, next steps:** (1) `viewall.py --jobs 5` to the end; (2) `regen.py --rom build/fm2089bom_en.nds --out
  work/qa/tour_en --log`: menus, `go_*` with `--shot-every 90`, a few `base_*`/`cmd_*` (`work/qa/run/tour.sh`; it started
  over at the end of this session); (3) terrain panel, answer lists, pictures not on any scene (attract, help and tutorial
  pictures, web page, banners, result, ending scroll), stress saves (`save.hero()` writes the name); (4) `sheets.py`, then
  `qa_gate.py init/todo`, `vqa.py codex`, `textcover.py`. `text.tsv` should hold the wrapped text, or `qa_gate.py scope`
  misses a change of layout only. The machine is shared: emulators queue for slots, so start runs in the background.
- **Phase 7 done (2026-12-26):** check in `docs/status.json` (`tools/check.py` now runs `batches.py lint` and `unreviewed`;
  `tests/test_build.py` proves the build writes only the allowed files and overlay ranges; `tests/test_gfx.py` bounds every
  redraw). `docs/polish.md` all ticked (D25); the reworded lines' chapters re-reviewed, 61/61 ok.
- **Phase 7 review fixes (2026-12-26):** hero name counts as 71 px (three defeat lines reworded, chapters re-reviewed);
  graphics test decodes the rebuilt ROM (93 px outside zones accepted, D26); `tests/test_build.py` checks every message
  slot, picture and overlay write and rejects the Japanese dump; review coverage is `docs/reviewed.tsv` (after any text
  change and its review: `batches.py approve`, commit the file).
- **Phase 6 done (2026-12-26):** all 54 batches merged (every drawn string has English); Codex reviewed every batch and
  all 61 story chapters (`tools/review.py`), findings applied or turned down (D16-D18). Pictures: `tools/gfx.py`, every row
  of `docs/re/graphics.md`. Default name "Storm" works in the name entry and in new games.
- **Phase 6 review fixes (2026-12-26):** chapters write repeated lines out in full; one Codex reviewer per chapter, its
  verdict tied to the exact text it read (D21), reviewed again after each fix until 61/61 were `ok`; Minors in
  `docs/polish.md`. Mission 02's objective tested in the emulator (D20). `batches.py check` compares the Latin and Japanese
  name lists. Not yet seen in game: the "Missileer" portrait (checked as a picture only).
- **Phase 6 second review fixes (2026-12-26):** Colosseum lines show the entrant again; names keep the row start (D22, lint);
  pilot captions follow the names (D23); Codex read the ~2,600 interface lines no batch held (`review.py rest`), findings
  applied but the two of D22; `batches.py unreviewed` proves coverage against the script (0 left). Seen on a cold boot:
  both Colosseum steps, "Pilot: Sutherland", "Yuji is listening.". Not seen in game: the reworded trade and sort lines
  (`hanger:054`, `055`, `079`) and the 116 longer part descriptions (width-checked only): put them in the phase 8 tour.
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
- **Next (phase 8):** QA tour (include `hanger:054`, `055`, `079`, part descriptions, ending scroll), `qa_gate.py check
  work/qa/manifest.tsv`. Text changes: `batches.py fix FILE.tsv`, then `batches.py chapters`, `review.py story`,
  `qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters --glob "*.txt"`, `review.py verdicts`,
  `batches.py approve` (`review.py rest` first for interface lines).
- **For phase 8:** pictures not yet seen in game are named in `docs/re/graphics.md`; the battle command menu's weapon rows
  use the same new layout as the Colosseum's, which was checked.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
