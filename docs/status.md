# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: v1.0 (2026-12-27, build `a539604f`), published on GitHub at the owner's request (D32).
- **Human QA:** one short session by the owner (start of the game); report 001 (lone "check" after the name entry) fixed
  and accepted (D31). Next session: `skillrun.py humanqa.py serve --orca --play-arg=--strings=build/strings.tsv
  --play-arg=--hook=tools/debug/textlog.lua`. Keyboard and Page Down work in the DeSmuME window. Build fixes to another
  file (`build.py --out`) while the owner plays.
- **Agent playtest (phase 9):** missions 00-59 except 40 and 47, plus menus; reports in `docs/bugs.md`, all fixed or
  waived. Real bug found: the engine dropped a lone glyph after a variable ("Storm." lost its period); `layout.py` pads
  it. Most missions were read to the first turn or less; unit and system menus only on some.
- **After the fixes:** full QA tour run again; gates pass. `go_over` needed an English route
  (`tools/routes/gameover_en.txt`) and a cheat that finds the unit table (`tools/debug/hp.lua`): both ROMs pass.
- **To run the QA tour again:** `regen.py --rom build/fm2089bom_en.nds --out work/qa/tour_en --log --resume` (`go_*`,
  `attract`, `prologue`, `ending*`, `result`, `banner*`, `arena_noimage`, `icon_hanger2` with `--shot-every 90`),
  `regen.py <13 menu scenes> --hero WWWWWW --out work/qa/stress`, `viewall.py`, `swap.py`, `pics.py`, `sheets.py` (all in
  `tools/debug/`), then `textcover.py`, `qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob "*.png" --build ..`,
  `qa_gate.py todo`, `vqa.py codex`. About 40 minutes of emulator time with `EMU_SLOTS=14`. The stress sheets are made by
  hand: `sheet.py work/qa/stress/X.png --zoom 2 --out work/qa/tour/stress_X/screen.png`. Never run two regens into the
  same folder. Savestates from an older build show black in `view.py` once text moves: pass a fresh `--state`.
- **After any text change:** `batches.py fix FILE.tsv --since none`, `batches.py chapters`, `review.py story`,
  `review.py rest`, `batches.py approve` (commit `docs/reviewed.tsv`), `qa_gate.py init work/qa/story/manifest.tsv
  work/qa/story/chapters --glob "*.txt"`, `review.py verdicts`; then build and show the changed scenes again.
- **Phases 0-8 done:** checks in `docs/status.json`; formats and box limits in `docs/re/text.md`, pictures in
  `docs/re/graphics.md`, saves and warps in `docs/re/save.md`, rulings in `docs/decisions.md`.
- **Known gaps:** 11 departure battles have no warp (D10); their texts were shown in the text viewer, not in the battle.
  Mission result, ending scroll and "3 years later" were reached through `tools/debug/story.lua`, not by playing.
  Not tested on real hardware.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
