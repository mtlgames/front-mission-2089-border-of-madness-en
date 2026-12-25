# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `references/setup.md`: `emu.py --selfcheck` with the default Start key fails on NDS games whose first boot shows a touch/A-only save prompt; `--mash-key t128,96` passes.
- `scripts/setup_repo.py`: its `.gitignore` lines cover `*.sav` and `*.ds[0-9]` but not DeSmuME's `*.dsv` (only the pre-commit hook rejects those).
