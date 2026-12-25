"""Read data/font/*.msg (format: docs/re/text.md). A message's characters are glyph indices (tbl/jp.tbl)."""
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def parse(data):
    """[[part, ...], ...]: each message's NUL-terminated parts (UTF-8 of glyph indices and U+E8xx codes).

    A message has two or more parts: the first offset of its pair is the first part, the second is the last
    (usually empty).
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


def table():
    """Glyph index -> character."""
    lines = (ROOT / "tbl" / "jp.tbl").read_text(encoding="utf-8").splitlines()
    return [c for line in lines if not line.startswith("#") for c in line.split("\t")[1]]


def decode(text, glyphs):
    """Readable form: codes stay as {E8xx}."""
    return "".join(glyphs[ord(c)] if ord(c) < len(glyphs) else f"{{{ord(c):04X}}}" for c in text)
