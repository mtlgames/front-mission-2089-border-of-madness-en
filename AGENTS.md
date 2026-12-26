# Front Mission 2089: Border of Madness (Nintendo DS) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: SKILL.md in the folder `python tools/skill.py` prints). Read it before ROM, text or QA work.

## Commands (run from repo root, in Git Bash)
- Setup:    `git config core.hooksPath tools/hooks` (once per clone)
- Build:    `python -X utf8 tools/build.py`        -> build/fm2089bom_en.nds (checks the dump against `rom.sha1` first)
- Widths:   `python -X utf8 tools/fit.py` (budgets in `docs/boxes.tsv`; static text past its surface crashes the game). Marker ROM: `tools/build.py --marker`
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Smoke:    `python -X utf8 tools/skillrun.py emu.py build/fm2089bom_en.nds --out work/qa/smoke --route tools/routes/boot.txt --smoke` (`skillrun.py` runs any of the skill's scripts)
- Warp:     `python -X utf8 tools/debug/regen.py [GLOB]` (scenes in `tools/debug/scenes.tsv` -> `work/states/`); any message in a game box: `tools/debug/view.py FILE:INDEX`. Details: `docs/re/save.md`. Never ask the user to play to a scene.
- Release:  `python -X utf8 tools/release.py --version X.Y` (added in phase 9; patch + verify; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/Front Mission 2089 - Border of Madness.nds` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`; game code YFLJ). Emulator: this repo's own copy in `tools/desmume/` (DeSmuME QA fork, release `qa-6`, `https://github.com/mtlgames/desmume/releases/download/qa-6/desmume-qa-219209b-win64.zip`; gitignored; fetch with the skill's `fetch_emu.py desmume --version qa-6`). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/` (format set in phase 4). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- A blank save boots to an "initialise the save data" prompt that needs a tap (or A) before the title; start routes from `tools/routes/boot.txt`. Emulator selfcheck needs `--mash-key t128,96` (Start does nothing there).

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
