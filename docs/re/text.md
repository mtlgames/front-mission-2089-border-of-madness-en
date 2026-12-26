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
- Tokens: `[n]` E8FF, `[name]` E801+NUL, `[e801]`, `[e804]`-`[e807]`, `[ffff]`, `[c5]`-`[c9]` E8F5-E8F9, `[gN]` a
  blank or button glyph. An invisible U+FE0x after a character marks its second glyph (keeps the roundtrip exact).
- Roundtrip and coverage: `tests/test_extract.py` (every file rebuilds byte-identical from the script form).
- Test data, not yet proved unused (phase 5): `dummy`, `WindowMessageForTest`. `font` is a list of single kana
  (name entry, guess).
- No other file holds a `.msg` (`TEXT` magic), LZ10 files included.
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
