# Text, font, containers

## Messages: `data/font/*.msg` (155 files) - verified: parsed all, decodes to readable script

- Header: `u32 0`, `"TEXT"`, `u8 2`, `u16 n`, `u8 0`, `u32 file size`, then `2n` `u32` absolute offsets
  (little-endian), a pair per message. Strings are NUL-terminated and contiguous from `16 + 8n` to the end.
- A message is **every string from its first offset up to the next message** (two or more parts); its second offset
  points at the last part, which is usually empty. Offsets alone miss the middle parts. Parser: `tools/msg.py`
  (test: `tests/test_msg.py`). 11,500 messages, about 7,100 unique texts (guess: the figures were taken from the
  offset-referenced strings only).
- A part that is only U+E801 precedes some texts (meaning: guess, a speaker or name variable).
- Encoding: **UTF-8 whose code point is the glyph index** in `msgcmn.fnt`; table `tbl/jp.tbl` (read by eye; a few
  kanji may be wrong: check odd words against `work/re/font_*.png`).
- Groups: `station_*` and `tactics_*` = story dialogue, `tactics_command` battle messages, `parts_help_*` /
  `parts_menu_*` parts text, `name`, `mission_name`, `game`, `common`, `city_common`, `hanger`, `GeInfo`, `dead`,
  `Result`, `00system`. `dummy`, `WindowMessageForTest`, `font` look like test data (guess).

## Codes (U+E8xx) - meanings are guesses from context, prove them in phase 5

| Code | Count | Guess |
|---|---|---|
| E8FF | 13270 | line break |
| E801 | 1869 | name variable (inline in `city_common`), or a whole part of its own |
| E804-E807 | 126 | layout or variable inserts (`Result`, `tactics_command`, `hanger`) |
| E8F5-E8F9 | 153 | text colour (E8F9 = back to default) |
| FFFF | 16 | after E807 in `hanger`; argument |

## Font `data/font/msgcmn.fnt` - verified: rendered all glyphs and matched the script

- `u32 0`, `"FONT"`, `u8 12`, `u8 2`, `u16 1830` glyphs.
- `0x0C`: 128 `u16` ASCII code -> glyph index (FFFF = none). All of 0x20-0x7E is present.
- `0x10C`: 1830 `u32` glyph offsets (0 = blank).
- Glyph: `u8 width`, `u8 bytes per row`, then 12 rows, 2 bits per pixel, low bits first.
- Widths are per glyph (Latin 2-10 px, kanji 11): the game already draws proportionally (guess until a box shows it).
- `font_ncl.bin`: palette.

## Other text

- `data/AdDemo/AdDemo.script.pk` (LZ10, Shift-JIS): attract demo script; Japanese only in comments, the on-screen
  text is images.
- `data/Ending/ClosingCredits.txt.pk` (LZ10, Shift-JIS): staff roll, names already in English.
- arm9 and the 46 overlays (none compressed): no Shift-JIS or glyph-coded runs found. u16 glyph-index strings were
  not searched; the marker build (phase 5) is the check.

## Containers and space

- NitroFS, 6,369 files; rebuild with ndspy, so messages can grow (no pointer or free-space work).
  A no-edit repack through `tools/ndsrom.py` is byte-identical to the dump - verified: `tests/test_identity.py`.
  Save only through `ndsrom.save(rom, orig)`, never `rom.save()`.
- LZ10 (`0x10` header) on `.pk`, `.NPK` and many Nitro files. `.pk`/`.NPK` hold several members back to back.

## Earlier work (web search, 2026-12-26; nothing downloaded or checked)

- No finished human English patch found. A 2023 fan project (partial: part and pilot names), a machine-translated
  English beta (2026), a Spanish patch (github.com/alesssro/alesssro.github.io) and a Russian one.
- Not used: formats were read from the ROM. Official Latin spellings come from the game's own `name` messages.
