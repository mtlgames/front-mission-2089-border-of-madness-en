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

## Not reached yet

- Hangar (`格納庫`), shop/setup screens and arena: the base menu (ov6, table `021D6208` by chapter) has 6 items
  (office, station, hanger, arena, save-load, exit) but shows 4 on a mission-1 save. No single byte of `0x40`-`0x2FF`
  or bit of bytes 3-`0x3F` unlocked them. Next idea: the `FCLT` entries of each item in that table.
