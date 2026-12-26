"""Draw the English into the game's pictures. The build calls apply(); no original art is stored in the repo.

    python -X utf8 tools/gfx.py [GLOB]      -> work/gfx/en/*.png and work/gfx/cmp/*.png (Japanese | English, 2x)

A picture is edited in RGB (`Pic.rgb`, h x w x 3) with `Pic.on` (False: transparent), then written back into its own
tiles at its own size: each touched 8x8 cell takes the palette bank that fits it best, and a tile shared with an
untouched cell is replaced by one nothing uses. File sizes and palettes never change.
"""
import fnmatch
import json
import struct
import sys
from pathlib import Path

import ndspy.lz10
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import fit
import gfxsweep as sweep
import msg

ROOT = Path(__file__).resolve().parent.parent
BARLOW, SANS, ROBOTO = (str(ROOT / "fonts" / f) for f in
                        ("BarlowCondensed-SemiBold.ttf", "LiberationSans-Bold.ttf", "RobotoCondensed-Bold.ttf"))


def nibbles(raw):
    out = np.empty(len(raw) * 2, np.uint8)
    out[0::2], out[1::2] = np.frombuffer(raw, np.uint8) & 15, np.frombuffer(raw, np.uint8) >> 4
    return out


class Pic:
    """at[y, x]: where the pixel lives in `px` (nibbles, 64 to a tile), -1 for none; bank[y, x]: its palette bank."""

    def __init__(self, px, at, bank, pal):
        self.px, self.at, self.bank = px, at, bank
        self.pal = np.array(pal, int)
        self.pal = np.vstack([self.pal, np.zeros((-len(self.pal) % 16, 3), int)]).reshape(-1, 16, 3)
        index = np.where(at < 0, 0, px[at])
        self.on = index > 0
        self.rgb = self.pal[bank, index].astype(float)
        self.old = self.rgb.copy(), self.on.copy()

    def changed(self):
        return (np.abs(self.rgb - self.old[0]).sum(2) > 0) & self.on | (self.on != self.old[1])

    def nearest(self, box, bank):
        """Palette indices for a box in a bank, and their squared error."""
        d = ((self.rgb[box][:, :, None] - self.pal[bank, 1:]) ** 2).sum(3)
        return np.where(self.on[box], d.argmin(2) + 1, 0), np.where(self.on[box], d.min(2), 0).sum()

    def save(self):
        """Sprite cells and plain tile sheets: every pixel keeps its place and bank."""
        for y, x in zip(*np.nonzero(self.changed())):
            if self.at[y, x] < 0:
                raise ValueError(f"nothing is stored at {x},{y}")
            self.px[self.at[y, x]] = self.nearest((slice(y, y + 1), slice(x, x + 1)), self.bank[y, x])[0][0, 0]


class Screen(Pic):
    """A BG screen: a map of 8x8 tiles, so a cell can change its bank and its tile."""

    def __init__(self, px, entries, wide, pal):
        self.entries, self.wide = entries, wide
        high = len(entries) // wide
        at = np.empty((high * 8, wide * 8), int)
        bank = np.empty_like(at)
        for i, e in enumerate(entries):
            tile = np.arange(64).reshape(8, 8) + (e & 1023) * 64
            tile = tile[:, ::-1] if e & 0x400 else tile
            y, x = i // wide * 8, i % wide * 8
            at[y:y + 8, x:x + 8] = tile[::-1] if e & 0x800 else tile
            bank[y:y + 8, x:x + 8] = e >> 12
        super().__init__(px, at, bank, pal)

    def merge(self, mine):
        """Free a tile: the two untouched cells that look most alike share one from now on."""
        cells = [i for i in range(len(self.entries)) if i not in mine]
        look = np.array([np.where(self.old[1][y:y + 8, x:x + 8, None], self.old[0][y:y + 8, x:x + 8], -99).ravel()
                         for i in cells for y, x in [(i // self.wide * 8, i % self.wide * 8)]], np.float32)
        size = (look ** 2).sum(1)
        apart = size[:, None] + size - 2 * look @ look.T
        tile = np.array([self.entries[i] & 1023 for i in cells])
        apart[tile[:, None] == tile] = np.inf
        times = {n: (tile == n).sum() for n in set(tile)}
        apart[np.array([times[n] > 1 for n in tile])] = np.inf  # the one that goes must be used once
        a, b = np.unravel_index(apart.argmin(), apart.shape)
        if apart[a, b] > 192 * 24 ** 2:
            raise ValueError("no free tile left, and no two tiles alike")
        gone = int(tile[a])
        self.entries[cells[a]] = self.entries[cells[b]]
        self.old[0][self.box(cells[a])] = self.old[0][self.box(cells[b])]
        return gone

    def box(self, i):
        y, x = i // self.wide * 8, i % self.wide * 8
        return slice(y, y + 8), slice(x, x + 8)

    def save(self):
        changed, todo = self.changed(), []
        for i in range(len(self.entries)):
            y, x = i // self.wide * 8, i % self.wide * 8
            if changed[y:y + 8, x:x + 8].any():
                todo.append((i, (slice(y, y + 8), slice(x, x + 8))))
        used = {e & 1023 for i, e in enumerate(self.entries) if i not in {t[0] for t in todo}}
        free = [n for n in range(len(self.px) // 64) if n not in used]
        known = {self.px[n * 64:n * 64 + 64].tobytes(): n for n in used}
        banks = sorted({e >> 12 for e in self.entries})
        for i, box in todo:
            index, bank = min(((self.nearest(box, b), b) for b in banks), key=lambda r: (r[0][1], r[1]))
            tile = index[0].astype(np.uint8).tobytes()
            if tile not in known:
                n = free.pop(0) if free else self.merge({t[0] for t in todo})
                known = {k: v for k, v in known.items() if v != n} | {tile: n}
                self.px[n * 64:n * 64 + 64] = np.frombuffer(tile, np.uint8)
            self.entries[i] = known[tile] | bank << 12


# ---- files -------------------------------------------------------------------------------------------------------

class Files:
    """The ROM's files by path under data/, unpacked; close() packs the touched ones again."""

    def __init__(self, rom):
        self.rom, self.ids = rom, {n[5:]: i for n, i in sweep.walk(rom.filenames) if n.startswith("data/")}
        self.open, self.pics = {}, []

    def data(self, name):
        if name not in self.open:
            raw = bytes(self.rom.files[self.ids[name]])
            self.open[name] = bytearray(sweep.unlz(raw)), raw[:1] == b"\x10"
        return self.open[name][0]

    def chars(self, name):
        """(nibbles, offset) of the picture data in a file."""
        d = self.data(name)
        o = d.find(b"RAHC")
        if o >= 0:
            size = struct.unpack_from("<I", d, o + 24)[0]
            start = o + 32
        else:
            o = d.find(b"NCG\0")
            size, start = struct.unpack_from("<I", d, o + 4)[0] * 32, o + 8
        return nibbles(bytes(d[start:start + size])), start

    def colours(self, name):
        d = bytes(self.data(name))
        if b"TTLP" in d:
            return sweep.nitro_pal(d)
        o = d.find(b"NCL\0")
        return sweep.rgb555(d[o + 8:o + 8 + 2 * struct.unpack_from("<I", d, o + 4)[0]])

    def add(self, name, pic, put):
        self.pics.append((name, pic, put))
        return pic

    def screen(self, stem):
        """`X_ncg.bin` + `_ncl` + `_nsc`, or an .msur.pk pack of the three."""
        ncg, ncl, nsc = (stem,) * 3 if stem.endswith(".pk") else (f"{stem}_{k}.bin" for k in ("ncg", "ncl", "nsc"))
        px, start = self.chars(ncg)
        d = self.data(nsc)
        o = d.find(b"NSC\0")
        count, wide = struct.unpack_from("<IB", d, o + 4)
        pic = Screen(px, list(struct.unpack_from(f"<{count}H", d, o + 12)), wide or 32, self.colours(ncl))

        def put():
            self.put_chars(ncg, start, px)
            struct.pack_into(f"<{count}H", d, o + 12, *pic.entries)
        return self.add(stem, pic, put)

    def put_chars(self, name, start, px):
        self.data(name)[start:start + len(px) // 2] = (px[0::2] | px[1::2] << 4).tobytes()

    def sheet(self, chars, colours, wide, bank=0):
        """Tiles as they are stored, `wide` to a row (one with no map)."""
        px, start = self.chars(chars)
        n = len(px) // 64 // wide * wide
        at = np.arange(n * 64).reshape(-1, wide, 8, 8).swapaxes(1, 2).reshape(-1, wide * 8)
        pic = Pic(px, at, np.full_like(at, bank), self.colours(colours))
        return self.add(chars, pic, lambda: self.put_chars(chars, start, px))

    def cells(self, chars, ncer, colours):
        """One Pic per NCER cell, all over the same pixels."""
        px, start = self.chars(chars)
        d = bytes(self.data(chars))
        _, _, linear, width = sweep.nitro_chars(d)
        bank_ = sweep.block(bytes(self.data(ncer)), b"KBEC")
        count, extended, offset, mapping = struct.unpack_from("<HHII", bank_, 0)
        entry, out = 16 if extended & 1 else 8, []
        for i in range(count):
            objects, _, first = struct.unpack_from("<HHI", bank_, offset + i * entry)
            parts = []
            for k in range(objects):
                a0, a1, a2 = struct.unpack_from("<HHH", bank_, offset + count * entry + first + 6 * k)
                w, h = sweep.SIZES[a0 >> 14][a1 >> 14], sweep.HEIGHTS[a0 >> 14][a1 >> 14]
                x, y = ((a1 & 511) + 256) % 512 - 256, ((a0 & 255) + 128) % 256 - 128
                tile = (a2 & 1023) << (mapping & 7)
                if linear:
                    at = tile * 64 + np.arange(w * h).reshape(h, w)
                else:
                    n = np.arange(w * h // 64).reshape(h // 8, w // 8)
                    n = tile + n if width == 0xFFFF else (a2 & 1023) + n // (w // 8) * width + n % (w // 8)
                    at = (n[:, :, None, None] * 64 + np.arange(64).reshape(8, 8)).swapaxes(1, 2).reshape(h, w)
                parts.append((x, y, at[::-1 if a1 & 0x2000 else 1, ::-1 if a1 & 0x1000 else 1], a2 >> 12))
            if not parts:
                continue
            x0, y0 = min(p[0] for p in parts), min(p[1] for p in parts)
            at = np.full((max(p[1] + len(p[2]) for p in parts) - y0, max(p[0] + p[2].shape[1] for p in parts) - x0), -1)
            pal = np.zeros_like(at)
            for x, y, part, colour in reversed(parts):
                box = slice(y - y0, y - y0 + part.shape[0]), slice(x - x0, x - x0 + part.shape[1])
                at[box], pal[box] = part, colour
            at[at >= len(px)] = -1
            out.append(self.add(f"{chars}#{i}", Pic(px, at, pal, self.colours(colours)),
                                lambda: self.put_chars(chars, start, px)))
        return out

    def close(self):
        for name, pic, put in self.pics:
            try:
                pic.save()
            except ValueError as e:
                raise ValueError(f"{name}: {e}") from None
            put()
        for name, (d, packed) in self.open.items():
            if packed:
                back = ndspy.lz10.compress(bytes(d))
                if ndspy.lz10.decompress(back) != bytes(d):
                    raise ValueError(f"{name}: does not unpack to what was packed")
            self.rom.files[self.ids[name]] = back if packed else bytes(d)


# ---- drawing -----------------------------------------------------------------------------------------------------

def game_mask(text):
    """The dialogue font's own pixels: 10 rows high, baseline under row 9, one pixel between letters."""
    font, glyphs = fit.english_font(), msg.table()
    columns = []
    for c in text:
        o = font.offsets[ord(msg.encode_en(c, glyphs, font))]
        w, stride = font.data[o], font.data[o + 1]
        rows = np.frombuffer(bytes(font.data[o + 2:o + 2 + 12 * stride]), np.uint8).reshape(12, stride)
        bits = np.stack([rows >> s & 3 for s in (0, 2, 4, 6)], 2).reshape(12, -1)[:, :w]
        columns += [(bits == 1).astype(float), np.zeros((12, 1))]
    return np.hstack(columns[:-1])


def mask(text, font=None, size=0, squeeze=1.0):
    """Ink of one line of text, 0..1, cut to its width; rows are the same for every text in a font."""
    if font is None:
        return game_mask(text)
    f = ImageFont.truetype(font, size)
    im = Image.new("L", (int(f.getlength(text)) + 8, size * 2))
    ImageDraw.Draw(im).text((4, size * 3 // 2), text, 255, f, anchor="ls")  # baseline at 1.5 x size
    if squeeze != 1:
        im = im.resize((round(im.width * squeeze), im.height), Image.LANCZOS)
    a = np.asarray(im, float) / 255
    cols = np.nonzero(a.any(0))[0]
    return a[:, cols[0]:cols[-1] + 1]


def grow(m, n=1, corners=True):
    """The ink and `n` pixels around it (the array grows by n on every side)."""
    m = np.pad(m, n)
    for _ in range(n):
        p = np.pad(m, 1)
        near = [p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx]
                for dy in (-1, 0, 1) for dx in (-1, 0, 1) if corners or not dx or not dy]
        m = np.max(near, 0)
    return m


def blend(pic, m, x, y, colour):
    """Lay `colour` over the picture through mask m, its top left corner at x, y; clipped to the picture."""
    h, w = pic.on.shape
    y0, x0, y1, x1 = max(y, 0), max(x, 0), min(y + m.shape[0], h), min(x + m.shape[1], w)
    if m[:max(0, -y)].any() or m[h - y:].any() or m[:, :max(0, -x)].any() or m[:, w - x:].any():
        raise ValueError(f"text runs out of the picture at {x},{y}")
    a = m[y0 - y:y1 - y, x0 - x:x1 - x, None]
    box = slice(y0, y1), slice(x0, x1)
    on = pic.on[box][:, :, None]
    pic.rgb[box] = np.where(on, pic.rgb[box] * (1 - a) + np.array(colour) * a, np.where(a > 0.4, colour, pic.rgb[box]))
    pic.on[box] |= a[:, :, 0] > 0.4


def write(pic, text, x, y, colour, font=None, size=0, align="l", around=(), room=None, squeeze=1.0):
    """One line with its baseline on row y; `around`: (pixels, colour[, strength]) glows or outlines, widest first."""
    m = mask(text, font, size, squeeze)
    if room and m.shape[1] > room:
        raise ValueError(f"{text!r} is {m.shape[1]} px wide, room is {room}")
    base = 10 if font is None else size * 3 // 2
    x -= {"l": 0, "c": m.shape[1] // 2, "r": m.shape[1]}[align]
    for n, c, *strength in around:
        blend(pic, trim(grow(m, n)) * (strength or [1])[0], x - n, y - base - n + trimmed(grow(m, n)), c)
    blend(pic, trim(m), x, y - base + trimmed(m), colour)
    return x, x + m.shape[1]


def trimmed(m):
    return np.nonzero(m.any(1))[0][0]


def trim(m):
    rows = np.nonzero(m.any(1))[0]
    return m[rows[0]:rows[-1] + 1]


def clear(pic, x, y, w, h, like):
    """Fill a box with what stands in column(s) `like` of the same rows, repeated: bars that are even along a row."""
    like = np.atleast_1d(like)
    for i in range(w):
        pic.rgb[y:y + h, x + i], pic.on[y:y + h, x + i] = pic.rgb[y:y + h, like[i % len(like)]], pic.on[y:y + h, like[i % len(like)]]


def heal(pic, m, x, y):
    """Paint over mask m by running each row's picture across the gap from both sides."""
    h, w = m.shape
    for r in range(h):
        gap = np.nonzero(m[r])[0]
        if not len(gap):
            continue
        for run in np.split(gap, np.nonzero(np.diff(gap) > 1)[0] + 1):
            a, b = x + run[0] - 1, x + run[-1] + 1
            left = pic.rgb[y + r, max(a, 0)] if a >= 0 else pic.rgb[y + r, b]
            right = pic.rgb[y + r, b] if b < pic.rgb.shape[1] else left
            t = ((run + 1 - run[0]) / (len(run) + 1))[:, None]
            pic.rgb[y + r, x + run] = left * (1 - t) + right * t


def blank(pic, x, y, w, h):
    pic.on[y:y + h, x:x + w] = False


# ---- the pictures ------------------------------------------------------------------------------------------------

HEADERS = {
    "title/startmenu.msur.pk": "Start Menu", "title/newgame.msur.pk": "New Game",
    "title/nextnewgame.msur.pk": "New Game Plus", "title/loadgame.msur.pk": "Load Game",
    "title/config.msur.pk": "Settings",
    "Base/ArenaBG.msur.pk": "Colosseum", "Base/CommandPostLowerBG.msur.pk": "Headquarters",
    "Base/CommandPostLowerBG": "Headquarters", "Base/GoOutBG.msur.pk": "Select Sortie WAPs",
    "Base/MercenaryPostLowerBG.msur.pk": "Mercenary Quarters", "Base/MercenaryPostLowerBG": "Mercenary Quarters",
    "Base/SaveAndLoadBG.msur.pk": "Mission Log",
    "setup/BackGround/atr-select_bg": "Resistances", "setup/BackGround/buyitem_bg": "Buy Items",
    "setup/BackGround/buysetup_bg": "Buy and Setup", "setup/BackGround/col-select_bg": "WAP Colors",
    "setup/BackGround/collection_bg_top": "Parts Collection", "setup/BackGround/hanger_bg": "Hangar",
    "setup/BackGround/sellitem_bg": "Sell Items", "setup/BackGround/sellparts_bg_top": "Sell Unequipped Parts",
    "setup/BackGround/sellsetup_bg": "Sell Parts", "setup/BackGround/setup_select": "Setup",
    "setup/BackGround/stocksetup_bg": "Setup with Owned Parts", "setup/BackGround/tradeitem_bg": "Trade Items",
}
PALE = 192, 208, 200


def header(pic, text):
    """The 16 px bar at the top left: even along each row, 128 or 168 px wide."""
    edge = next(x for x in range(100, 200) if abs(pic.rgb[1, x] - pic.rgb[1, x - 1]).sum() > 24)
    clear(pic, 2, 2, edge - 4, 12, edge - 3)
    write(pic, text, 4, 12, PALE, ROBOTO, 12, room=edge - 8)


def headers(files):
    for stem, text in HEADERS.items():
        header(files.screen(stem), text)
    pic = files.cells(*["Base/GoOut/sally.mspr.pk"] * 3)[0]
    header(pic, "Select Sortie WAPs")


def missions(files):
    """The mission name, black in a pale line with a glow, at the right over the photo."""
    names = json.loads((ROOT / "script" / "mission_name.json").read_text(encoding="utf-8"))
    for n, e in enumerate(names, 1):
        if not e["en"]:
            continue
        name = e["en"].split(" ", 1)[1]
        name = "And Then..." if n == 60 else name
        pic = files.screen(f"bg/mtittle_bg_{n:02d}")
        # the old name: everything pale or walled in by it, right of "Mission NN"
        box = pic.rgb[108:166, 84:256]
        pale = box.min(2) > 120
        heal(pic, grow(pale[4:-4, 4:-4], 4), 84, 108)
        lines = [name]
        if mask(name, BARLOW, 24).shape[1] > 160:
            words = name.split()
            lines = min(([" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words))),
                        key=lambda p: max(mask(t, BARLOW, 24).shape[1] for t in p))
        for i, line in enumerate(lines):
            write(pic, line, 244, 160 - 23 * (len(lines) - 1 - i), (0, 0, 0), BARLOW, 24, "r",
                  ((2, (120, 110, 90), .5), (1, (232, 232, 216))), 166)


GROUPS = {"headers": headers, "missions": missions}


def apply(rom, only="*"):
    files = Files(rom)
    for name, group in GROUPS.items():
        if fnmatch.fnmatch(name, only):
            try:
                group(files)
            except ValueError as e:
                raise ValueError(f"{name}: {e}") from None
    files.close()
    return files


def main():
    import ndspy.rom
    import build
    rom = ndspy.rom.NintendoDSRom(build.ROM.read_bytes())
    files = apply(rom, sys.argv[1] if len(sys.argv) > 1 else "*")
    for d in ("en", "cmp"):
        (ROOT / "work/gfx" / d).mkdir(parents=True, exist_ok=True)
    for name, pic, _ in files.pics:
        index = np.where(pic.at < 0, 0, pic.px[pic.at])
        if isinstance(pic, Screen):  # as stored, not as drawn: the map and the banks may have moved
            pic = Screen(pic.px, pic.entries, pic.wide, pic.pal.reshape(-1, 3))
        else:
            pic = Pic(pic.px, pic.at, pic.bank, pic.pal.reshape(-1, 3))
        new = np.where(pic.on[:, :, None], pic.rgb, (255, 0, 255)).astype(np.uint8)
        stem = name.replace("/", "__").replace("#", "_")
        Image.fromarray(new).save(ROOT / "work/gfx/en" / f"{stem}.png")
    print(f"gfx: {len(files.pics)} pictures")


if __name__ == "__main__":
    main()
