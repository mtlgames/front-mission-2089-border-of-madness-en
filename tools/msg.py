"""Read and write data/font/*.msg (format: docs/re/text.md). A message's characters are glyph indices (tbl/jp.tbl)."""
import functools
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# control codes as [tokens] (interpreter: ov3 020BB2AC, docs/re/text.md); a NUL inside a string is variable 0's number
CODES = {"\ue8ff": "[n]", **{chr(c): f"[c{c & 0xF}]" for c in range(0xE8F5, 0xE8FA)}}
RAW = {v: k for k, v in CODES.items()}
# codes followed by one character whose value is a number (signed for dx): [v0], [x66], [dx-1]
ARG_CODES = {"\ue801": "v", "\ue804": "se", "\ue805": "x", "\ue806": "y", "\ue807": "dx"}
RAW_ARG = {v: k for k, v in ARG_CODES.items()}


def parse(data):
    """[[part, ...], ...]: each message's NUL-terminated parts (UTF-8 of glyph indices and U+E8xx codes).

    A message is two strings: the main one (parts[:-1]; a NUL follows each U+E801 inside it) and a second one
    (parts[-1], usually empty). The first offset of its pair points at the main string, the second at the second.
    """
    zero, magic, version, count, pad, size = struct.unpack_from("<I4sBHBI", data)
    if (zero, magic, version, pad, size) != (0, b"TEXT", 2, 0, len(data)):
        raise ValueError("not a .msg file")
    offsets = struct.unpack_from(f"<{2 * count}I", data, 16)
    starts = [*offsets[::2], len(data)]
    if starts[0] != 16 + 8 * count:
        raise ValueError("first message does not follow the offset table")
    messages = []
    for start, last, end in zip(starts, offsets[1::2], starts[1:]):
        block = bytes(data[start:end])
        if not block.endswith(b"\0"):
            raise ValueError(f"message at {start:#x} is not NUL-terminated")
        parts = block[:-1].split(b"\0")
        if last != end - len(parts[-1]) - 1:
            raise ValueError(f"message at {start:#x}: second offset is not its last part")
        messages.append([p.decode("utf-8") for p in parts])
    return messages


def build(messages):
    """The .msg file holding `messages` (parse()'s shape)."""
    pos, offsets, blocks = 16 + 8 * len(messages), [], []
    for parts in messages:
        block = b"".join(p.encode("utf-8") + b"\0" for p in parts)
        offsets += [pos, pos + len(block) - len(parts[-1].encode("utf-8")) - 1]
        pos += len(block)
        blocks.append(block)
    head = struct.pack("<I4sBHBI", 0, b"TEXT", 2, len(messages), 0, pos)
    return head + struct.pack(f"<{len(offsets)}I", *offsets) + b"".join(blocks)


def table():
    """Glyph index -> character."""
    lines = (ROOT / "tbl" / "jp.tbl").read_text(encoding="utf-8").splitlines()
    return [c for line in lines if not line.startswith("#") for c in line.split("\t")[1]]


@functools.lru_cache
def names(glyphs):
    """Glyph index -> its spelling in script/, unique so it encodes back: a later glyph drawing the same character
    carries an invisible variation selector; blank and button glyphs are [gN]. `glyphs`: a tuple."""
    seen, out = {}, []
    for i, c in enumerate(glyphs):
        if c in "\ufffd\u25a3":
            out.append(f"[g{i}]")
            continue
        n = seen[c] = seen.get(c, -1) + 1
        out.append(c + chr(0xFE00 + n - 1) if n else c)
    return out


def decode(text, glyphs):
    """A main or second string of parts joined by NUL -> script text."""
    spelled, out, chars = names(tuple(glyphs)), [], iter(text)
    for c in chars:
        if c in ARG_CODES:
            n = ord(next(chars))
            out.append(f"[{ARG_CODES[c]}{n - 0x10000 if n > 0x7FFF else n}]")
        else:
            out.append(CODES[c] if c in CODES else spelled[ord(c)])
    return "".join(out)


def raw_token(token):
    """[n], [c7], [v0]... -> its characters; None when `token` is a plain character or a [gN] glyph."""
    if m := re.fullmatch(r"\[([a-z]+)(-?\d+)\]", token):
        if m[1] in RAW_ARG:
            return RAW_ARG[m[1]] + chr(int(m[2]) & 0xFFFF)
    return RAW.get(token)


@functools.lru_cache
def indices(glyphs):
    return {s: i for i, s in enumerate(names(glyphs))}


TOKEN = re.compile("\\[[^]]*\\]|.[\ufe00-\ufe0f]?", re.DOTALL)


def encode(text, glyphs):
    """Script text -> the glyph-index string decode() read."""
    index = indices(tuple(glyphs))
    return "".join(raw_token(t) or chr(index[t]) for t in TOKEN.findall(text))


SPACE = 453  # a blank slot of the original font: the English word space (font_en)
SPACE_W = 3
# '"' and '~' are wrong in the font's ASCII table (an empty glyph, a quote); it has no dash but the kanji for "one"
ALIAS = {'"': '"', "~": "～", "—": "―"}


class Font:
    """data/font/msgcmn.fnt (format: docs/re/text.md)."""

    def __init__(self, data):
        self.data = bytes(data)
        self.count = struct.unpack_from("<H", self.data, 10)[0]
        self.ascii = struct.unpack_from("<128H", self.data, 12)
        self.offsets = struct.unpack_from(f"<{self.count}I", self.data, 0x10C)
        self.advance = {}  # token -> px, filled by layout.line_width

    def width(self, glyph):
        return self.data[self.offsets[glyph]] if self.offsets[glyph] else 0

    def text_width(self, raw):
        """Pixels of one line of glyph indices: 1 px after every glyph but the last; codes and inserts count nothing."""
        raw = re.sub("[\ue800-\ue808].", "", raw, flags=re.DOTALL)
        ws = [self.width(ord(c)) + 1 for c in raw if ord(c) < self.count]
        return sum(ws) - 1 if ws else 0


def font_en(data):
    """The font with a narrow word space in slot SPACE (the game's own space is 6 px)."""
    font = Font(data)
    if font.offsets[SPACE]:
        raise ValueError(f"glyph {SPACE} is not blank")
    out = bytearray(font.data)
    out += bytes(-len(out) % 4)
    struct.pack_into("<I", out, 0x10C + 4 * SPACE, len(out))
    return bytes(out + bytes([SPACE_W, 1]) + bytes(12))


def encode_en(text, glyphs, font):
    """English script text -> glyph indices: ASCII through the font's own table, [tokens] and other glyphs as in jp."""
    index, out = indices(tuple(glyphs)), []
    for t in TOKEN.findall(text):
        if raw := raw_token(t):
            out.append(raw)
        elif t == " ":
            out.append(chr(SPACE))
        elif t in ALIAS:
            out.append(chr(index[ALIAS[t]]))
        elif len(t) == 1 and " " < t < "\x7f":
            out.append(chr(font.ascii[ord(t)]))
        elif t in index:
            out.append(chr(index[t]))
        else:
            raise ValueError(f"no glyph for {t!r} in {text!r}")
    return "".join(out)


def replace(data, texts):
    """The .msg `data` with {(message, is_second): glyph-index string} put in."""
    messages = parse(data)
    for (i, second), raw in texts.items():
        if second:
            messages[i][-1:] = [raw]
        else:
            messages[i][:-1] = raw.split("\0")
    return build(messages)
