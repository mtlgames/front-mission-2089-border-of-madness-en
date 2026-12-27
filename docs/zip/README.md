# Front Mission 2089: Border of Madness - English translation v{VERSION}

Unofficial English fan translation of the Nintendo DS game (Square Enix, 2008). Not affiliated with Square Enix.
This package holds a patch only: you need your own dump of the Japanese game. No patched ROMs are offered.

## What is translated

Dialogue and story, mission briefings and title cards, menus and setup screens, part, weapon and skill names and
descriptions, name entry, and the text drawn as pictures. The game's English logo is kept; the small Japanese subtitle
under it is removed.

## Apply the patch

1. Check your dump (game code YFLJ):
   {BASE}
2. Apply the `.xdelta` file with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases), or:
   `xdelta3 -d -s "your dump.nds" FrontMission2089BoM_EN_v{VERSION}.xdelta "Front Mission 2089 EN.nds"`
3. The patched ROM should be:
   {PATCHED}

Boot the patched game from the start (not from an emulator savestate made on the Japanese game: it keeps the old text
in memory). In-game saves carry over; a hero or pilot name already saved in Japanese stays as it was saved.

## Testing and known limits

Tested in the DeSmuME emulator, not yet on real hardware. It was checked by scripted runs through the scenes and by
agent playtests, not by a person playing from start to finish.

## Credits

Translation and tools by minhnhattonthat, made with extensive AI assistance (Claude by Anthropic). Bug reports:
https://github.com/mtlgames/front-mission-2089-border-of-madness-en/issues
