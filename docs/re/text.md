# Text, font, containers

## Messages: `data/font/*.msg` (155 files) - verified: parsed all, decodes to readable script

- Header: `u32 0`, `"TEXT"`, `u8 2`, `u16 n`, `u8 0`, `u32 file size`, then `2n` `u32` absolute offsets
  (little-endian), a pair per message. Strings are NUL-terminated and contiguous from `16 + 8n` to the end.
- A message is **two strings**, one per offset: the main one and a second, usually empty (filled in 455 messages:
  `parts_*`, one in `tactics_command`). The main string holds a NUL after most U+E801 (1833 of 1902), so offsets alone
  miss text; every NUL inside it follows U+E801. Parser and writer: `tools/msg.py`.
- 11,500 messages, 11,670 non-empty strings (9,110 unique per group), about 181k Japanese characters unique.
- Encoding: **UTF-8 whose code point is the glyph index** in `msgcmn.fnt`; table `tbl/jp.tbl` - verified: all 1830
  glyphs compared by eye with MS Gothic renders. Some characters have two glyphs (mostly Latin letters and the space).

## Script (`script/<name>.json`, from `tools/extract.py`)

- Entries `id` (`name:message`, `b` = second string), `jp`, `en`, `box` (file group), `speaker`, `dup` (same jp).
- Tokens: the codes below, and `[gN]` a
  blank or button glyph. An invisible U+FE0x after a character marks its second glyph (keeps the roundtrip exact).
- Roundtrip and coverage: `tests/test_extract.py` (every file rebuilds byte-identical from the script form).
- No other file holds a `.msg` (`TEXT` magic), LZ10 files included.
- Groups: `station_*` and `tactics_*` = story dialogue, `tactics_command` battle messages, `parts_help_*` /
  `parts_menu_*` parts text, `name`, `mission_name`, `game`, `common`, `city_common`, `hanger`, `GeInfo`, `dead`,
  `Result`, `00system`. `font` = name-entry kana.

## Codes (U+E8xx) - verified: interpreter ov3 `020BB2AC` / `020BB540` read, tokens drawn in game (torture line)

| Code | Token | Meaning |
|---|---|---|
| E8FF | `[n]` | line break |
| E801 n | `[vN]` | insert variable n; 0 is the hero's name in dialogue |
| E804 n | `[seN]` | play sound effect n (`Result` types itself out with it) |
| E805 n | `[xN]` | set x (E800 does the same). In the save list the shown x is N - 24 |
| E806 n | `[yN]` | set y |
| E807 n | `[dxN]` | move x by signed n |
| E8F5-E8F9 | `[c5]`-`[c9]` | text colour: black, red, yellow, blue, white (default) |

A lone glyph after the last variable is not drawn ("you, [v0]." loses its period; two or more glyphs draw) - verified
with test builds in the command-post box; `tools/layout.py` adds a space.

A name variable that starts a row in the Japanese must start one in the English, outside typed dialogue - verified in
game with test builds: in `city_common:048` (Colosseum) `[v1]` draws nothing anywhere but at the start of a row, any row;
in `city_common:024` (Quarters) a mid-row `[v1]` drew, but the full stop after it didn't. Not every screen does it
(`city_common:022` and the paints in `hanger:047`, `hanger:049` draw whole mid-row); cause not traced. `batches.py check`
enforces the rule.

E802, E803, E808 and E8FA-E8FE exist in the interpreter; the script doesn't use them. `tools/msg.py` holds the tokens.

## Drawing and boxes - verified: disassembly plus draw logs (`tools/debug/drawlog.lua`, `textlog.lua`, `textmap.py`)

- Getter ov0 `02046AD8` (reader, index, part). Part comes from byte `021C80D0`, read once and never written: the second
  strings (`b` ids) are never shown. `WindowMessageForTest` was never fetched; `dummy` only 0, 19, 20, 30.
- Glyph drawer ov0 `020468DC`; the pen moves by glyph width + 1, so the game already has a VWF: no font hack.
- Typed dialogue `020B18BC`: surface 240x80, 3 rows, scrolls. A line past 228 px breaks mid-word, and a line of exactly
  228 px gets a blank row after it (the pen, 1 px further, passes the limit: ov3 `020BB070`), so the budget is 227.
- Static text `020BAEB4`: breaks at the surface's width onto rows that may not exist, which overwrites memory. The first
  marker build (139 px in a 72 px yes/no row) went black in `OS_Terminate` (`0200D194`); the build that keeps to
  `docs/boxes.tsv` doesn't. **Overflow is a crash, not a cosmetic bug**: `tools/fit.py` must stay green.
- Budgets, surfaces and shots per group: `docs/boxes.tsv`. Widest variables: `VARS` in `tools/build.py`.
- `.msg` files may grow: about 1.1 MB of heap was free at the command post.
- The name-entry screen offers kana, then A-Z and a-z further down (its own tiles, `name/fon00-04`). A stored name is
  codes: 386 + place in the `font` group. Default name (verified in game, `build.default_name`): ov3 `0209806C` builds it
  when the saved codes at `02127C80` are empty; the screen itself starts from ov14 `021FAD58` (places in the code list
  `021FAE7A`, end mark `FFFF`).

## Font `data/font/msgcmn.fnt` - verified: rendered all glyphs and matched the script

- `u32 0`, `"FONT"`, `u8 12`, `u8 2`, `u16 1830` glyphs.
- `0x0C`: 128 `u16` ASCII code -> glyph index (FFFF = none). All of 0x20-0x7E is present.
- `0x10C`: 1830 `u32` glyph offsets (0 = blank).
- Glyph: `u8 width`, `u8 bytes per row`, then 12 rows, 2 bits per pixel, low bits first.
- Widths are per glyph (Latin 2-10 px, kanji 11): the game draws proportionally (verified).
- English (`msg.encode_en`) uses the ASCII table. The font's space is 6 px, so `msg.font_en` fills the empty glyph 453
  as a 3 px one. A backslash shows as a yen sign.
- `font_ncl.bin`: palette.

## Other text

- `data/AdDemo/AdDemo.script.pk` (LZ10, Shift-JIS): attract demo script; Japanese only in comments, the on-screen
  text is images.
- `data/Ending/ClosingCredits.txt.pk` (LZ10, Shift-JIS): staff roll, names already in English.
- arm9 and the 46 overlays (none compressed): no Shift-JIS or glyph-coded runs found. u16 glyph-index strings were
  not searched. On the marker screens toured in phase 5 the only Japanese left was graphics, names stored in the
  save and kept part names.
- Pilot captions ("Pilot: Storm" under a portrait, tile font): a third copy of the names, ASCII ending in `@`, at file
  offset `0xB92D8`-`0xB9658` of ov3. 969 pilot records of `0x2C` bytes at `0x9B9D4` point at them (nothing else does);
  the u16 at +8 is the name's message, 834 = `name:000`. `build.pilot_captions` respells the 21 that differ from the name.
- Other `@` strings (stat labels, unit names such as "WOLF HEAD") are English in the original and left alone.

## Containers and space

- NitroFS, 6,369 files; rebuild with ndspy, so messages can grow (no pointer or free-space work).
  A no-edit repack through `tools/ndsrom.py` is byte-identical to the dump - verified: `tests/test_identity.py`.
  Save only through `ndsrom.save(rom, orig)`, never `rom.save()`.
- LZ10 (`0x10` header) on `.pk`, `.NPK` and many Nitro files. `.pk`/`.NPK` hold several members back to back.

## Earlier work (web search, 2026-12-26; nothing downloaded or checked)

- No finished human English patch found. A 2023 fan project (partial: part and pilot names), a machine-translated
  English beta (2026), a Spanish patch (github.com/alesssro/alesssro.github.io) and a Russian one.
- Not used: formats were read from the ROM. Official Latin spellings come from the game's own `name` messages.
