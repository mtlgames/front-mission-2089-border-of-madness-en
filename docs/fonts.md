# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/BarlowCondensed-SemiBold.ttf` | Google Fonts, Barlow Condensed | OFL 1.1 (`fonts/OFL-BarlowCondensed.txt`) | yes, as drawn glyphs | headers, buttons, cards (`tools/gfx.py`) | - |
| `fonts/RobotoCondensed-Bold.ttf` | Google Fonts, Roboto Condensed 3.008 | OFL 1.1 (`fonts/OFL-RobotoCondensed.txt`) | yes, as drawn glyphs | headers, banners (`tools/gfx.py`) | - |
| 3x5 letters `TINY` in `tools/gfx.py` | drawn for this project | same as the repo | yes | smallest text in pictures | - |
| the game's own font (`font/msgcmn.fnt`) | the ROM; read at build time, not in this repo | the game's | the patch holds only what changes | all text, some pictures | a 3 px space |
