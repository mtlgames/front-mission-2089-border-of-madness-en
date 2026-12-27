# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `references/setup.md`: `emu.py --selfcheck` with the default Start key fails on NDS games whose first boot shows a touch/A-only save prompt; `--mash-key t128,96` passes.
- `scripts/scene_states.py`: scenes cannot each have their own `--sav`, so a save-edit warp needs a repo runner.
- `references/emulator-qa.md` §Debug tool: with DeSmuME, a Lua script's RAM writes at load are lost when `--state-in` restores the state; write inside the hook.
- `scripts/setup_repo.py`: its `.gitignore` lines cover `*.sav` and `*.ds[0-9]` but not DeSmuME's `*.dsv` (only the pre-commit hook rejects those).
- `references/platform-nds.md`: a DS game black after a scene change may be a failed assert in an SDK halt loop (PC in IRQ disable/enable, LR in `OS_Terminate`); scan the stack for code addresses to find it.
- `references/platform-nds.md`: some touch buttons need one tap to highlight and `a` (or a second tap) to press.
- `references/platform-nds.md`: DeSmuME QA fork qa-6 release build follows the host clock, so battle RNG differs between cold boots; recorded battle inputs need a proof per scene (gui.getpixel in Lua works headless) and retries.
- `scripts/play.py`: presses given on the call that creates a session are ignored (it only waits and shoots).
- `references/emulator-qa.md` §Debug tool: on a machine shared with other runs, emulator launches can fail with exit 0xC0000142 (3221225794); two regens of one repo also clobber each other's run dirs. Check no other run is alive, rerun.
- `references/pipeline.md` §Marker: a marker wider than its surface can corrupt memory and halt the game far from the box; markers must already keep to measured budgets, and variables and `[x]` columns must be counted.
- `references/pipeline.md` §Width gate: `boxes.py` has no "never drawn" wrap; drop those groups from its text file.
- `references/platform-nds.md`: `arm9.bin` is stored compressed; disassemble it from a RAM dump. The overlays here are plain.
- `scripts/emu.py`: a `timeout` around it can expire while it waits for one of the machine's emulator slots: rc 124 is then inconclusive, not a hang.
- `scripts/emu.py`: `--route-str` has no `N*(...)` repeat (this repo's `regen.py` expands it).
- `references/pipeline.md` §Checks: in some boxes a variable drawn off the row start vanishes (or eats the text after it), although the same code works in other boxes. Test one moved name per box, then lint: a name that starts a row in the Japanese starts one in the English.
- `references/translation.md` §Review: lines written straight into the script (UI fix files, rule-made part descriptions) are in no batch, so a "reviewed every batch" claim misses them. Check coverage against the script, not the batch files.
- `references/pipeline.md` §Recon: a name can live in a third list (ASCII captions in an overlay, ending in `@`); search every spelling of one name over all overlays before calling the lists paired.
- assets/batches.py: an `unreviewed` check that reads ignored work/ fails a clean clone; commit digests of reviewed text instead.
- `references/emulator-qa.md` §Long runs: stop your own runs by exact PID only. A "kill what matches this text" script had an empty pattern (`$args` inside a PowerShell `Where-Object` block is the block's own) and killed every Python and bash process on the machine, other projects' harness runs included. List the matches and read them before killing anything.
- `references/pipeline.md` §Width gate: test a row of exactly the budget with another row after it; the wrap test can count the gap after the last glyph, so the true limit is 1 px less.
- `references/platform-nds.md`: exec hooks on a typed-text drawer that log glyph and x are enough to prove a whole script page by page; holding B may type several times faster.
- references/graphics.md: test redraws by decoding the rebuilt files, not the pictures before save(): tile merging and bank choice recolour outside the redraw.
- references/emulator-qa.md: a savestate from an older build shows the string viewer a black frame ("not shown") once text moves; regenerate the state first.
- references/pipeline.md: a game can drop a single glyph after a variable code (NDS, "[v0]." lost its period); test variable-then-punctuation endings in the marker or QA pass.
- `references/human-qa.md` §Reproduce: a picture already on screen at the rewind point (an NDS typed strip) replays unchanged on the fixed build, so `accepted.png` keeps the old picture and `regress` can't guard that fix; the proof is a cold-boot shot.
