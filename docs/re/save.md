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

## Not reached yet

- Those 11 missions' battles; battle result and game-over screens (from a battle state such as `base_05`).
