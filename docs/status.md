# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon: not started. Last build: plain copy of the dump (2026-12-26), boots to the title.
- **Done:** Phase 0 setup: repo wired, DeSmuME QA fork qa-6 in `tools/desmume/`, selfcheck ok with `--mash-key t128,96`, guard blocks the canary in session, smoke route `tools/routes/boot.txt` reaches the title.
- **Next:** Phase 1: look for earlier patches and docs, map the NitroFS, text encoding, pointers, compression, graphics-text survey. Record in `docs/re/`.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Not checked: keyboard input in the DeSmuME window (`tools/desmume/desmume-qa/DeSmuME.exe`); the run is unattended, and scripted touch input works. Check it before the first human playtest.
