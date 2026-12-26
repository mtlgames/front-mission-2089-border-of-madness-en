"""Read and write data/font/*.msg (format: docs/re/text.md). A message's characters are glyph indices (tbl/jp.tbl)."""
import functools
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# control codes as [tokens]; "[name]" is U+E801 plus the NUL after it, which stays inside the main string
CODES = {"\ue801\0": "[name]", "\ue801": "[e801]", "\ue8ff": "[n]", "\uffff": "[ffff]",
         **{chr(c): f"[e{c - 0xE000:x}]" for c in range(0xE804, 0xE808)},
         **{chr(c): f"[c{c & 0xF}]" for c in range(0xE8F5, 0xE8FA)}}
RAW = {v: k for k, v in CODES.items()}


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
    spelled = names(tuple(glyphs))
    return "".join(CODES[t] if t in CODES else spelled[ord(t)]
                   for t in re.findall("\ue801\0|.", text, re.DOTALL))


@functools.lru_cache
def indices(glyphs):
    return {s: i for i, s in enumerate(names(glyphs))}


def encode(text, glyphs):
    """Script text -> the glyph-index string decode() read."""
    index = indices(tuple(glyphs))
    return "".join(RAW[t] if t in RAW else chr(index[t])
                   for t in re.findall("\\[[^]]*\\]|.[\ufe00-\ufe0f]?", text, re.DOTALL))
