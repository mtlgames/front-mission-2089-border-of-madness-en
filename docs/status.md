# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: next, not started. Current build `5ec3f5e0`; smoke ok on it.
- **Next (phase 9):** copy the skill's `assets/release.py` to `tools/release.py` and adapt it (NDS ROM path, xdelta, this
  repo's checks); 4 page images in `docs/screenshots/`; README placeholders; agent playtest of every chapter on the release
  candidate (`assets/playtester-brief.md` -> `docs/`, `play.py`), findings in `docs/bugs.md`; then
  `release.py --version X.Y`. Never publish without the user.
- **Phase 8 done (2026-12-27):** 674 sheets, all with an ok verdict from Codex except one overruled by the main agent
  (`work/qa/verdicts/recheck_2.tsv`: it read "expected" as "executed"). 8,742 of 8,743 strings shown in the emulator, 1
  waived (`docs/text_unshown.tsv`: no code asks for it). Every redrawn picture seen on screen.
  - The full tour ran on `75c4ba27`. The current build differs from it in one file, `name/EntryCheck_ncg.bin`; the four
    scenes that open it were run again, and `qa_gate.py waive` records this.
  - Found and fixed: part descriptions lost Power and Weight in the hangar and Parts Data panels, now two rows (D27); "Pilot
    name confir" was cut at 96 px before the name entry; "Ammo" shown twice in the Colosseum; one-word last rows (D28).
  - No text is centred in its box: choices and menus are left-aligned, set-up slots right-aligned, as in the original, so
    `inkbox.py` has nothing to compare. Stress save: hero name "WWWWWW", 13 menu scenes, sheets passed.
- **To run the QA tour again:** `regen.py --rom build/fm2089bom_en.nds --out work/qa/tour_en --log --resume` (`go_*` with
  `--shot-every 90`), `regen.py --hero WWWWWW --out work/qa/stress`, `viewall.py`, `swap.py`, `pics.py`, `sheets.py` (all in
  `tools/debug/`), then `textcover.py`, `qa_gate.py init/todo`, `vqa.py codex`. About 35 minutes of emulator time with
  `EMU_SLOTS=14`. The stress sheets are made by hand: `sheet.py work/qa/stress/X.png --zoom 2 --out
  work/qa/tour/stress_X/screen.png`. Never run two regens into the same folder.
- **After any text change:** `batches.py fix FILE.tsv`, `batches.py chapters`, `review.py story`, `review.py rest`,
  `batches.py approve` (commit `docs/reviewed.tsv`), `qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters --glob
  "*.txt"`, `review.py verdicts`; then build and show the changed scenes again.
- **Phases 0-7 done (2026-12-26):** checks in `docs/status.json`; formats and box limits in `docs/re/text.md`, pictures in
  `docs/re/graphics.md`, saves and warps in `docs/re/save.md`, rulings in `docs/decisions.md`.
- **Known gaps:** 11 departure battles have no warp (D10); their texts were shown in the text viewer, not in the battle.
  Mission result, ending scroll and "3 years later" were reached through `tools/debug/story.lua`, not by playing.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
