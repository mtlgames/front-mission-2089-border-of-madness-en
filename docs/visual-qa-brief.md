# Visual-QA reviewer brief - Front Mission 2089: Border of Madness (NDS)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- The original ROM's sheets where they exist (`work/qa/tour_jp/`, same ids) and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, the sheet is too small: `issue`
  "unreadable at sheet scale". Zoom with `sheet.py SHEET.png --crop x,y,w,h --zoom 3`.
- When something looks wrong, compare the same id in the original. If the original shows the same thing, it is the game's
  own behaviour: `ok`, with a note.

## Judge
An `issue` is any of:
- Japanese still visible (text or drawn as a picture);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a one-word last line on a full box;
- an empty box where text belongs;
- a cursor or icon covering a letter; two choices joined on one line; a page whose first row is blank; text left over
  from the previous screen; Japanese pixels left beside English;
- a name that differs from the glossary;
- English that is wrong in itself: a typo, a missing word, a sentence that makes no sense.

Before you report a wording or punctuation issue, read the tile again letter by letter and quote it exactly as drawn: small
letters ("I", commas, the dots of "...") are easy to misread at sheet scale.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`.

Two kinds of sheet:
- **Text sheets** (id ends in `/text`, `/text_2`, ..): crops of the game's 3-row text box, one page of one line per tile, in script
  order. The first row is the speaker's name with a colon; a text without a speaker starts at once. A tool already proved
  that every tile holds exactly the script's letters: judge how it looks and reads. A line longer than one page goes on
  in the next tile, so a tile may start or end mid-sentence. The box scrolls row by row, so a tile can repeat the last
  row of the tile before, show the feet of an older row as specks along its top edge, or have a blank first or last row:
  the original does all three. All tiles share one background screen, whatever the scene.
  Texts of menus and parts have sample values for names and numbers (Sutherland, ZENITH V Body, 99, 999, Black): a sample
  that makes no sense in its sentence is not an issue.
- **Screens** (all others): full frames, both DS screens stacked, the original beside them where it exists.

Some screens are staged, to show what no save reaches. Judge the staged text or picture, not the screen around it:
- `.../box` sheets: one text after another put into the same list or panel, so the help line below it, the picture and the
  numbers beside it belong to another text;
- `pic_*` sheets: one picture after another loaded in the place of a title card, a header, an icon or a portrait;
- `stress_*`: the longest hero name, "WWWWWW" (the caption "Pilot: Storm" stays, as in the original);
- `ending_text`: the ending scroll runs over the title card of another mission; in the game the background is its own;
- `banner_1st`, `banner_2nd`, `icon_hanger2`, `arena_noimage`: a banner or icon in the place of another;
- `result`: the amounts are samples.
`.../play` sheets are frames from one scene in order: a black, half-faded or half-typed frame is a moment of the scene.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink, a scene still loading;
- anything identical in the original's sheet; the two games may stand at different moments of a scene or battle;
- part, weapon and unit names in capitals (ZENITH V, WOLF HEAD): the original's own;
- "Joe the Apache" clipped in the pilot caption (the original clips it too);
- the name-entry screen: it opens on the katakana page, and the typed name has wide gaps between its letters;
- the hero is called "Storm"; the base is "Headquarters", "Quarters", "Hangar", "Colosseum", "Mission Log", "Sortie";
- the small-font labels that were English in the original (AT, DF, Bullet, W/P, the captions under the set-up slots);
- the slot 54 defeat condition "[name] or Aisha is shot down.": the box has no room to name her carrier;
- a part description without "Hand/" or "Shoulder/": left out where the row is too narrow or the original leaves it out;
- a quotation that opens on one page and closes on the next;
- `pilot_check`: "Pilot name check", then "Verified" alone after the name is entered (the original shows 確認 alone);
- "Def" and "Atk" in part descriptions; "Rivers Gate Bridge"; "Block B" (not Building B) in slot 21;
- a scream or stammer alone on a row; station_48's "placeholder message", which the original also has;
- small colour differences of a few pixels around redrawn picture text;
- the tiny body text on the "web page" picture is filler, only its headings matter.

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
