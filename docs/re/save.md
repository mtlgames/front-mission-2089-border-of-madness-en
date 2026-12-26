# Save data and the debug tool

## Save layout (64 KB EEPROM) - verified: edited saves load

- Header `MTFS` with a small directory (`SYSTEM`, `QUICK`, `SAVE00`-`SAVE06`). Two 32 KB banks hold the same data.
- Block = `u16` CRC-16/CCITT-FALSE of the data, `u16` size, `u8 0`, data (arm9 CRC called from ov11 `021FA780`).
- Slot 1: block at `0x3100`, second copy `0xB080`; data is `0x6F0` bytes. Slot summary blocks (size `0x10`) at `0x80`/`0x8000`.
- Slot 1 data is bit-packed. Known bits:

| Byte | Meaning |
|---|---|
| 3 | flags: bit 2 cleared = "no mission accepted" |
| 4 bits 0-6 | event script started by leaving the base (59 = credits) |
| 4 bit 7, byte 5 bits 0-5 | mission index (name on the base screen): `b7 + 2*byte5` |
| 143 bit 7 on | hero's name: 6 `u16` codes (386 + place in the `font` group), end mark `FFFF`; `save.hero()` writes it |

- Set both to N for mission N (0-59; 47 = a name entry, 40 starts its mission on load).
- RAM after load: mission index `u8` at `0x02126812`, chapter index `u16` at `0x02126810`.

## Tools (`tools/debug/`)

- `regen.py [GLOB]`: every scene in `scenes.tsv` from a cold boot, state + shot in `work/states/`. It makes the base save
  itself (`work/saves/base.dsv`, route `tools/routes/save.txt` built by `mkroute.py`).
- `save.py BASE OUT OFF=VAL`: edit slot 1 and fix the CRC.
- `view.py FILE:INDEX`: draw any message in the command-post box (needs the `base_00` state).
- Recon probes: `dump.lua` (main RAM), `watch_r.lua` / `watch_w.lua`, `vars.lua`, `crc.lua`.

## Messages at run time

- Getter: ov0 `02046AD8(reader, index, part)`. At `02046B8C`: r10 = string start, r4 = end, r6 = index, r5 = part.
  Part 0 spans every part but the last. This is the hook for the viewer and for phase 5's marker tour.

## Base facilities - verified: scene shots

- ov6 `BASE` structs (pointer table `021D6208` by mission) hold 6 items as name / position / `FCLT` list: list
  pointers at `+0x18` office, `+0x24` station, `+0x30` hangar, `+0x3C` arena. A mission-1 save hides hangar and arena.
  `tools/debug/facility.lua` points the office at one of them (hangar, setup, shop, sell, collection, arena battle).

## Departure scenes 27, 34-37, 39, 41-44, 46 - partly reached

- With the plain base save the game aborts after the world map: `vector::at index out of range` (overlay
  `0207BC64` / `0207BB90`, panic via `02001140` / `02001150`, called from `0207A8A0`, script handler `020A6BBC`).
- Slot bytes `0xB0`-`0xBF` = `0x11` (meaning unknown) make them show the sortie selection screen: what the rows do.
- Past `Go` (tap 232,90, confirm) they still abort in the same `vector::at`: a lookup returns `INT_MIN`
  (guess: a unit or pilot the save's squad lacks). Ignoring the assert or using element 0 ends in a black screen.
  Next idea: decode the squad part of slot 1 (find the save serialiser; `tools/debug/watch_r.lua` on the loaded
  block), then give the 11 rows a full squad.

## Departure abort: what the trace shows (2026-12-26)

- Assert comes from the script handler around ov3 `020A6A80`: it looks up unit id `[event+4] & 0x7FFF` in the battle
  unit list (`020ABF78`, vector at `[*02098538()]+0x7E4`, elements 0x30, id at +4), gets -1 and passes it on. In go_27
  that list is **empty** at the first lookup (id 3).
- Player units are added by script native `0209A434(n, id, kind)` -> `02076C08` -> `020ABB54`. go_26 calls it for every
  unit; go_27 never does before the lookup. Untested guess: the script adds sortie members from a roster the warped save
  lacks (bytes `b0`-`bf` only fake the selection screen).
- NOPing the three "place unit" calls (`020A6BB8`, `020A7044`, `020A73F4`) only moves the assert to `02077B78`.
- Exec hooks need `--debugger` (they stay silent under JIT).

Second pass (2026-12-26): entering both pilots (tap each portrait, `a` past the "Storm must sortie" message), Go, then
はい (the box defaults to いいえ; bottom-screen 200,111) still panics the same way, and `0209A434` is not called after the
confirm. `b0`-`bf` = `01`/`22`/`33`/`FF`, or every empty 8-bit `FF` field in slot 1 filled with ids, also end black.
Known gap: `docs/decisions.md` D10.

## Battle screens - verified: scene shots

- `go_over`: go_26 battle, `hp.lua` holds both player bodies at 0, `seed.lua` fixes the RNG (ov3 `02094DF4` seeds a
  Mersenne Twister from r1; `02094DF8` `E5801000` -> `E580F000`, `str pc`), recorded end-turn inputs
  (`tools/routes/gameover.txt`, from a `play.py` session via `--route`). Defeat is checked when a unit is attacked,
  so 0 HP alone shows nothing until an enemy hits Storm. `regen.py` checks the GAME OVER pixels.
- `arena_lose`: arena battle, "give up" -> result screen (the win text shares that box; not warped).
- Unit table in mission battles `0x0228CFC0`, arena `0x0228DAA0`; stride 0xFC; parts of 6 bytes (current, max, id):
  body +0, arm +6, arm +12, legs +18. A broken part holds `FFFF`; a poked 0 shows "Broken" but the unit still attacks.
- What wins mission 02 (`go_01`, `disarm.lua`): with both arms of all three trainees broken (one of them by real hits) and
  each of them attacked after that, none leaves the field and the battle goes on. A trainee whose body is `FFFF`
  (`--var BODY=1`) leaves on the next attack, with Rick's defeat lines (`tactics_02:017`). So destroyed units count, as the
  objective's 撃墜 says, not disabled ones. The victory itself was not played to.
- Battle rolls differ between cold boots (release emulator follows the host clock): recorded battle inputs can miss,
  so a battle row needs its own proof and regen retries.

## Not reached yet

- Battles of missions 27, 34-37, 39, 41-44, 46.

## Debug scripts for text and crashes (`tools/debug/*.lua`, run with `emu.py --script`)

- `regen.py SCENES --rom BUILD --out DIR --log`: tour of another build with `textlog.lua` (messages fetched), `drawlog.lua`
  (glyph runs, surface sizes) and `panic.lua` (fails the scene when the game halts itself). `textmap.py LOG` reads the logs.
- `surface.lua` logs surface creation, `heap.lua` the free heap.
- On a marker ROM the long lines shift battle timing: `battle_command` and `go_over` miss their screen there, not on the
  original.
