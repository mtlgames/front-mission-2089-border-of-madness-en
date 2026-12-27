"""script/ English -> the text a box shows: the speaker's name on its own row, long lines wrapped at the box's pixels.

script/*.json holds plain English: no speaker label and no break the wrap can place; a [n] in it is a break that must
stay. tbl/speakers.tsv spells the speakers.
"""
import functools
import re

import build
import msg

SPEAKERS = build.ROOT / "tbl" / "speakers.tsv"
DIALOGUE = ("station", "tactics", "common", "dead")  # file groups


@functools.lru_cache
def speakers():
    """JP label -> English label."""
    rows = [r.split("\t") for r in SPEAKERS.read_text(encoding="utf-8").splitlines() if r and not r.startswith("#")]
    return {r[0]: r[1] for r in rows}


def speaker(e):
    """The English label of the entry's speaker; "" outside dialogue (menus have "heading:" lines of the same form).
    KeyError: add the label to tbl/speakers.tsv. An entry's own "label" wins: the original names the wrong speaker."""
    if not e.get("speaker") or e["box"] not in DIALOGUE:
        return ""
    return e.get("label") or speakers()[re.sub("[\ufe00-\ufe0f]", "", e["speaker"])]  # without the marks of second glyphs


# the font draws these with look-alikes (docs/re/text.md); readers and the glossary check get the real characters
REAL = str.maketrans({"―": "一", "〇": "O", "Ⅰ": "I", "□": "口", "ｰ": "ー", **dict.fromkeys(map(chr, range(0xFE00, 0xFE10)))})


def jp_body(e):
    """The Japanese to read: no speaker row (extract.py's speaker pattern), look-alike glyphs put right."""
    jp = e["jp"][len(e["speaker"]) + len("：[n]"):] if speaker(e) else e["jp"]
    return jp.translate(REAL).strip("　 ")


def line_width(line, glyphs, font, id_=None):
    """Pixels of one script line of entry `id_`; [xN] restarts at N, [dxN] moves by N."""
    x, right, widest = 0, 0, build.VARS | build.VARS_AT.get(id_, {})
    for token in msg.TOKEN.findall(line):
        if m := re.fullmatch(r"\[(x|dx|v)(-?\d+)\]", token):
            n = int(m[2])
            x = n if m[1] == "x" else x + (n if m[1] == "dx" else widest[n] + 1)
        else:
            if token not in font.advance:
                font.advance[token] = 0 if msg.raw_token(token) else font.width(ord(msg.encode_en(token, glyphs, font))) + 1
            x += font.advance[token]
        right = max(right, x)
    return right - 1


def wrap(line, limit, width):
    """`line` as rows of at most `limit` px (a longer word keeps its own row); no word alone on the last row, if it can be."""
    def greedy(limit):
        rows = []
        for word in re.split(r" (?![A-HJ-Z0-9](?!\w|[.'-]\w))", line):  # "Delta 1", "Point B" stay on one row
            if rows and width(f"{rows[-1]} {word}") <= limit:
                rows[-1] += " " + word
            else:
                rows.append(word)
        return rows
    rows = greedy(limit)
    if len(rows) > 1 and (" " not in rows[-1] or width(rows[-1]) < limit // 4):
        for px in range(limit // 2, limit, 4):  # balance: the narrowest box with as many rows
            tighter = greedy(px)
            if len(tighter) == len(rows) and " " in tighter[-1] and max(map(width, tighter)) <= limit:
                return tighter
    return rows


def shown(e, glyphs, font):
    """The English of entry `e` as the build stores it."""
    if not e["en"]:
        return ""
    group, out = build.group(e), []
    px, rows = build.boxes()[group]
    for i, line in enumerate(e["en"].split("[n]")):
        limit = px if i else build.FIRST_LINE.get(group, px)
        fits = rows == 1 or not line or line_width(line, glyphs, font, e["id"]) <= limit
        out += [line] if fits else wrap(line, limit, lambda s: line_width(s, glyphs, font, e["id"]))
    if speaker(e):
        out.insert(0, speaker(e) + ":")
    text = "[n]".join(out)
    # the engine drops a lone glyph after the last variable ("Storm." lost its period); a second one saves it
    return text + " " if re.search(r"\[v\d+\][^\[\]]\Z", text) else text
