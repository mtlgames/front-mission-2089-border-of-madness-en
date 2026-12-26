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
