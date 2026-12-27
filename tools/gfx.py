"""Draw the English into the game's pictures. The build calls apply(); no original art is stored in the repo.

    python -X utf8 tools/gfx.py [GROUP]     -> work/gfx/en/*.png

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
BARLOW, ROBOTO = (str(ROOT / "fonts" / f) for f in ("BarlowCondensed-SemiBold.ttf", "RobotoCondensed-Bold.ttf"))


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
        at[at >= len(px)] = -1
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
            keep = self.old[1][box] & ~changed[box]  # pixels of the cell the redraw leaves alone

            def cost(r):  # a bank that would recolour those costs 200 (squared error) a pixel
                (index, error), bank = r
                return error + 200 * ((self.pal[bank, index] != self.old[0][box]).any(2) & keep).sum(), bank
            index, bank = min(((self.nearest(box, b), b) for b in banks), key=cost)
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
        self.open, self.pics, self.calls = {}, [], []  # calls: (loader, args) per picture file, to decode another ROM alike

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
        self.calls.append(("screen", (stem,)))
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
        self.calls.append(("sheet", (chars, colours, wide, bank)))
        px, start = self.chars(chars)
        n = -(-len(px) // 64 // wide) * wide
        at = np.arange(n * 64).reshape(-1, wide, 8, 8).swapaxes(1, 2).reshape(-1, wide * 8)
        at[at >= len(px)] = -1
        pic = Pic(px, at, np.full_like(at, bank), self.colours(colours))
        return self.add(chars, pic, lambda: self.put_chars(chars, start, px))

    def cells(self, chars, ncer, colours):
        """One Pic per NCER cell, all over the same pixels."""
        self.calls.append(("cells", (chars, ncer, colours)))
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
    a = np.where(a < .1, 0, a)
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


def blend(pic, m, x, y, colour, cut=.4):
    """Lay `colour` over the picture through mask m, its top left corner at x, y; where the picture is transparent,
    pixels with more ink than `cut` become solid."""
    h, w = pic.on.shape
    y0, x0, y1, x1 = max(y, 0), max(x, 0), min(y + m.shape[0], h), min(x + m.shape[1], w)
    if m[:max(0, -y)].any() or m[h - y:].any() or m[:, :max(0, -x)].any() or m[:, w - x:].any():
        raise ValueError(f"text runs out of the picture at {x},{y}")
    a = m[y0 - y:y1 - y, x0 - x:x1 - x, None]
    box = slice(y0, y1), slice(x0, x1)
    on = pic.on[box][:, :, None]
    pic.rgb[box] = np.where(on, pic.rgb[box] * (1 - a) + np.array(colour) * a, np.where(a > cut, colour, pic.rgb[box]))
    pic.on[box] |= a[:, :, 0] > cut


def write(pic, text, x, y, colour, font=None, size=0, align="l", around=(), room=None, squeeze=1.0,
          cut=.4):
    """One line with its baseline on row y; `around`: (pixels, colour[, strength]) glows or outlines, widest first."""
    m = mask(text, font, size, squeeze)
    if room and m.shape[1] > room:
        raise ValueError(f"{text!r} is {m.shape[1]} px wide, room is {room}")
    base = 10 if font is None else size * 3 // 2
    x -= {"l": 0, "c": m.shape[1] // 2, "r": m.shape[1]}[align]
    for n, c, *strength in around:
        blend(pic, trim(grow(m, n)) * (strength or [1])[0], x - n, y - base - n + trimmed(grow(m, n)), c)
    blend(pic, trim(m), x, y - base + trimmed(m), colour, cut)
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


def soak(pic, m, x, y):
    """Paint over mask m by letting the picture around it run in from every side."""
    h, w = m.shape
    pad = [slice(max(y - 1, 0), y + h + 1), slice(max(x - 1, 0), x + w + 1)]
    area, gap = pic.rgb[tuple(pad)], np.zeros(pic.on.shape, bool)
    gap[y:y + h, x:x + w] = m > 0
    gap = gap[tuple(pad)]
    while gap.any():
        known, total = np.pad(~gap, 1).astype(float), np.pad(np.where(gap[:, :, None], 0, area), ((1, 1), (1, 1), (0, 0)))
        near, sums = np.zeros(gap.shape), np.zeros(area.shape)
        for dy, dx in ((0, 1), (1, 0), (1, 2), (2, 1)):
            near += known[dy:dy + gap.shape[0], dx:dx + gap.shape[1]]
            sums += total[dy:dy + gap.shape[0], dx:dx + gap.shape[1]]
        ready = gap & (near > 0)
        if not ready.any():
            raise ValueError("nothing around the text to paint with")
        area[ready] = sums[ready] / near[ready][:, None]
        gap &= ~ready


def pale(pic, x, y, w, h, over=200):
    """The white text in a box: 1 where every channel is over `over`."""
    return (pic.rgb[y:y + h, x:x + w].min(2) > over).astype(float)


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
        heal(pic, grow(pale(pic, 78, 112, 174, 50, 120), 4), 74, 108)
        lines = [name]
        if mask(name, BARLOW, 24).shape[1] > 160:
            words = name.split()
            lines = min(([" ".join(words[:i]), " ".join(words[i:])] for i in range(1, len(words))),
                        key=lambda p: max(mask(t, BARLOW, 24).shape[1] for t in p))
        for i, line in enumerate(lines):
            write(pic, line, 244, 160 - 23 * (len(lines) - 1 - i), (0, 0, 0), BARLOW, 24, "r",
                  ((2, (120, 110, 90), .5), (1, (232, 232, 216))), 166)


WHITE, ORANGE = (248, 248, 248), (248, 72, 0)


def icons(files):
    """64x32 menu pictures: the place name at the bottom left, two white lines running from it to the edge."""
    for name, text in {"arena": "Colosseum", "exit": "Sortie", "hanger": "Hangar", "hanger2": "Hangar",
                       "office": "Headquarters", "save-load": "Mission Log", "station": "Quarters"}.items():
        pic = files.cells(*[f"Base/Entrance/{name}_icon.mspr.pk"] * 3)[0]
        lines = [y for y in range(20, 32) if pale(pic, 58, y, 6, 1, 180).all()]
        colour = pic.rgb[lines[0], 60].copy()
        white = pale(pic, 0, 18, 64, 14, 100)
        white *= np.ptp(pic.rgb[18:32], 2) < 48
        for y in lines:
            white[y - 18] = 1
        soak(pic, white, 0, 18)
        _, end = write(pic, text, 2, 28, WHITE, ROBOTO, 11, around=((1, (16, 16, 16), .8),), room=60)
        for y in lines:
            pic.rgb[y, end + 2:] = colour


def slots(pic):
    """The setup screen's buttons: a word over the small English that is already there."""
    left, middle, right, side = (8, "Shoulder", "Arm", "Grip", "Backpack"), (72, "Computer", "Body", "Legs"), \
        (136, "Shoulder", "Arm", "Grip", "Item"), (200, "Color", "Resistance")
    for (x, *words), top, pitch in ((left, 16, 32), (middle, 32, 32), (right, 16, 32), (side, 24, 40)):
        for i, word in enumerate(words):
            y = top + i * pitch
            ink = (pic.rgb[y + 1:y + 16, x + 1:x + 47, 0] > 88).astype(float)
            ink[:, 0] = ink[0] = ink[-1] = 0
            for r, c in zip(*np.nonzero(ink)):  # the dark noise from under the clean top left corner
                pic.rgb[y + 1 + r, x + 1 + c] = NOISE[(r * 5 + c * 3) % len(NOISE)] if x < 190 else (0, 0, 0)
            write(pic, word, x + 45, y + 15, (240, 88, 16), BARLOW, 13, "r", room=44, squeeze=.86)


NOISE = [(56, 16, 8), (56, 16, 8), (40, 16, 8), (56, 16, 8), (72, 24, 8), (56, 16, 8), (40, 16, 8)]
LISTS = {  # picture: header, x of the list, y of the first row's top line, {row: text}
    "image0001": (None, 9, 24, {0: "Setup", 1: "Sell Unequipped Parts", 2: "Parts Collection"}),
    "image0002": ("Setup", 138, 24, {0: "Storm", 1: "Rain"}),
    "image0004": ("Setup with Owned Parts", 138, 24, {}), "image0005": ("Setup with Owned Parts", 138, 24, {}),
    "image0006": ("Buy and Setup", 138, 24, {}), "image0007": ("Buy and Setup", 138, 24, {}),
    "image0008": ("Sell Parts", 138, 24, {}),
    "image0009": ("Setup with Owned Parts", 138, 24, dict.fromkeys(range(4), "Empty")),
    "image0010": ("Setup with Owned Parts", 138, 24, dict.fromkeys(range(1, 4), "Empty")),
    "image0011": ("Setup with Owned Parts", 138, 24, {0: "Remove Item"}),
    **{f"image00{n}": ("Setup with Owned Parts", 138, 24, {}) for n in range(12, 16)},
    "tutorial_bg_04": (None, 138, 24, {0: "Move", 1: "Item"}),
    "tutorial_bg_06": (None, 138, 24, {0: "Attack", 1: "Link Attack", 2: "Item", 3: "End"}),
    "tutorial_bg_07": (None, 138, 24, {0: "Attack", 1: "Link Attack", 2: "Item", 3: "End"}),
}


def helps(files):
    """The help and tutorial screenshots: the menus as the English game shows them."""
    slots(files.screen("setup/BackGround/setup_bg"))
    slots(files.screen("bg/image0003"))
    for name, (title, x, y, rows) in LISTS.items():
        pic = files.screen(f"bg/{name}")
        if title:
            header(pic, title)
        for row, text in rows.items():
            top = y + 16 * row
            soak(pic, pale(pic, x, top + 2, 170 if x < 100 else 92, 12), x, top + 2)
            write(pic, text, x, top + 13, WHITE)


NARRATION = [["2089"], ["Huffman, an island in the Pacific."],
             ["Nineteen years after the last war,", "the scent of battle hung over it once more."],
             ["The two great powers that split the island", "hired many mercenaries to guard the border."],
             ["Mercenaries whose names", "history would never record..."],
             ["Among them were some who were drawn into", "the great powers' schemes, to strange fates."],
             ["On this island at the border of madness,", "their battle now begins\u2014"]]
ENDING = ["The fight of Delta and C.I.S.U.", "to uncover the truth bore fruit at last.",
          "In 2094, the O.C.U. and U.S.N.", "both admitted their part in",
          "the Sakata Industries incident", "during the Second Huffman Conflict.",
          "The plot around the PS Plan,", "B Organization and the weapon B.D.",
          "seemed to have come to light.", "", "But what shadow will the new B.D.",
          "found by Delta cast upon the future...?", "They have yet to find out."]


def narration(files):
    """Pale text with a black line on nothing: the opening's cards, the ending's scroll."""
    cards = [(f"AdDemo/Text{n:02d}", lines, 101 - 8 * (len(lines) - 1), 16) for n, lines in enumerate(NARRATION, 1)]
    for stem, lines, y, pitch in cards + [("Ending/ed_text.msur.pk", ENDING, 212, 16)]:
        pic = files.screen(stem)
        ink = pic.rgb[pic.on].max(0)
        blank(pic, 0, 0, *pic.on.shape[::-1])
        for i, line in enumerate(lines):
            if line:
                write(pic, line, 128, y + i * pitch, ink, align="c", around=((1, (0, 0, 0)),), room=250)


def title(files):
    """The katakana under the English logo goes; the brush strokes it stood on run through from above to below."""
    pic = files.screen("title/title.msur.pk")
    pic.rgb[121:132, 80:186] = pic.rgb[125, 70]
    columns = np.arange(186, 240)
    for y in range(121, 131):
        t = (y - 120) / 11
        above = pic.rgb[120, np.minimum(columns + round(20 * t), 255)]
        below = pic.rgb[131, columns - round(20 * (1 - t))]
        pic.rgb[y, columns] = above if t < .5 else below


def result(files):
    """The word pressed into the background of the result screen."""
    pic = files.screen("result/ResultBG")
    box = slice(70, 122), slice(4, 252)
    grey = pic.rgb[box].sum(2)
    smooth = np.median([np.roll(grey, (dy, dx), (0, 1)) for dy in range(-6, 7, 3) for dx in range(-6, 7, 3)], 0)
    soak(pic, grow((np.abs(grey - smooth) > 9).astype(float)[2:-2, 2:-2], 2), 4, 70)
    flat = pic.rgb.copy()
    write(pic, "MISSION REPORT", 127, 111, (8, 16, 16), ROBOTO, 36, "c", squeeze=.92)
    write(pic, "MISSION REPORT", 129, 113, (56, 72, 72), ROBOTO, 36, "c", squeeze=.92)
    face = mask("MISSION REPORT", ROBOTO, 36, .92)
    y, x = 112 - 54, 128 - face.shape[1] // 2
    spot = slice(y, y + face.shape[0]), slice(x, x + face.shape[1])
    pic.rgb[spot] = pic.rgb[spot] * (1 - face[:, :, None]) + flat[spot] * face[:, :, None]


def sprites(files):
    pic = files.cells(*["Base/Arena/noimage.mspr.pk"] * 3)[0]
    clear(pic, 4, 3, 144, 15, 3)
    write(pic, "Cannot Display WAP", 76, 16, (80, 72, 56), ROBOTO, 13, "c", room=140)
    for name, text in (("1stattack", "First Attack"), ("2ndattack", "Second Attack")):
        pic = files.cells(f"slg/global/{name}.NCBR", f"slg/global/{name}.NCER", f"slg/global/{name}.NCLR")[0]
        pic.rgb[8:56, 8:152] = pic.rgb[10, 10]
        write(pic, text, 80, 41, ORANGE, BARLOW, 26, "c", room=136)
    for name, text in (("Attacker", "Attacker"), ("Commander", "Commander"), ("Missiler", "Missileer")):
        pic = files.cells(*[f"bustup/{name}.NPK"] * 3)[0]
        red = pic.rgb.sum(2) > 60
        ink = pic.rgb[red & pic.on].max(0)
        pic.rgb[red & pic.on] = 0
        write(pic, text, 50, 100, ink, BARLOW, 12, "c", room=54)
    pic = files.screen("bg/Mission01_Logo")
    blank(pic, 0, 40, 256, 88)
    write(pic, "Tutorial", 8, 100, (0, 0, 0), ROBOTO, 48)


def names(files):
    """Name entry, and the terrain panel."""
    pics = files.cells("name/NameEntryEnv.NCGR", "name/NameEntryEnv.NCER", "name/NameEntryEnv.NCLR")
    words = iter(("Erase", "Back", "OK", "Members"))
    for pic in pics:
        if pic.on.shape in ((16, 32), (16, 64)) and pic.on.sum() < 200:
            ink = pic.rgb[pic.on].max(0)
            blank(pic, 0, 0, *pic.on.shape[::-1])
            write(pic, next(words), pic.on.shape[1] // 2, 13, ink, align="c", room=pic.on.shape[1])
    pic = files.sheet("name/EntryCheck_ncg.bin", "name/EntryCheck_ncl.bin", 32)
    ink = pic.rgb[pic.on].max(0)
    blank(pic, 0, 0, 256, 32)
    # typed in 16 px steps: "搭乗者名確認" is px 0-95 before the name entry; "確認" alone after it was px 64-95, now
    # px 176-223, after "Callsign", which nothing types (build.default_name)
    for x, y, room, text in ((2, 13, 61, "Pilot name"), (65, 13, 30, "check"), (98, 13, 77, '"Callsign"'),
                             (178, 13, 46, "Verified"), (2, 29, 126, "Mission briefing file"), (146, 29, 62, "Open")):
        write(pic, text, x, y, ink, room=room)
    pic = files.cells("slg/ge/GeInfoMsg.NCGR", "slg/ge/GeInfoMsg.NCER", "slg/ge/GeInfoMsg.NCLR")[0]
    ink = pic.rgb[pic.on].min(0)
    blank(pic, 0, 0, 80, 16)
    write(pic, "Terrain Effect:", 1, 13, ink, BARLOW, 14, room=78)
    for x, y, text in ((4, 28, "Normal:"), (64, 28, "Hover:"), (4, 44, "Tank:"), (64, 44, "Tire:")):
        blank(pic, x - 4, y - 12, 36, 16)
        write(pic, text, x, y, ink, ROBOTO, 10, room=32, cut=.55)


TINY = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,:-&'", (  # 3x5 capitals drawn for this project, five rows of three bits each
    "25755 65656 34443 65556 74647 74644 34553 55755 72227 11153 55655 44447 57755 65555 25552 65644 25563 65655 34216 "
    "72222 55557 55552 55775 55255 55222 71247 75557 26227 61247 61216 55711 74616 34652 71222 25252 25316 00002 00024 "
    "02020 00700 25253 22000").split()))
MENU = ["ISLAND BASICS", "TRAVEL ADVICE", "SIGHTSEEING", "MAJOR CITIES", "TRANSPORT", "CLIMATE", "INSTITUTIONS", "GALLERY",
        "CONGLOMERATES", "LINKS"]


def tiny(pic, text, x, y, colour):
    """3x5 letters for print that is only decoration; y is the top row."""
    for i, c in enumerate(text):
        for r, bits in enumerate(TINY.get(c, "00000")):
            for b in range(3):
                if int(bits) >> (2 - b) & 1:
                    pic.rgb[y + r, x + 4 * i + b] = colour


def web(files):
    """The island's home page Rain shows (two copies)."""
    for n in (48, 61):
        pic = files.screen(f"bg/mtittle_bg_{n}")
        for i, text in enumerate(MENU):
            y = 21 + round(7.2 * i)
            soak(pic, np.ones((7, 50)), 9, y - 1)
            tiny(pic, text, 9, y, ORANGE if i == 0 else WHITE if i < 7 else (0, 24, 80))
        soak(pic, np.ones((8, 64)), 90, 43)
        write(pic, "Huffman Island Basics", 91, 51, WHITE, ROBOTO, 10)
        white, ink = (248, 248, 248), (40, 48, 72)
        for x, y, w, h in ((15, 161, 32, 9), (171, 161, 18, 9), (3, 172, 153, 20), (160, 172, 92, 20)):
            pic.rgb[y:y + h, x:x + w] = white
        tiny(pic, "HUFFMAN ISLAND", 16, 163, ink)
        tiny(pic, "DATA", 172, 163, ink)
        for y, left, name, value in ((173, "A VOLCANIC ISLAND BORN IN THE PACIFIC", "NAME", "HUFFMAN ISLAND"),
                                     (180, "OCEAN, NOW SPLIT BETWEEN THE O.C.U.", "SITE", "PACIFIC OCEAN"),
                                     (187, "AND THE U.S.N. ALONG THE MAIL RIVER.", "AREA", "SEE THE MAP")):
            tiny(pic, left, 4, y, ink)
            tiny(pic, name, 161, y, ink)
            tiny(pic, ":" + value, 187, y, ink)


GROUPS = {"web": web, "headers": headers, "missions": missions, "icons": icons, "helps": helps, "narration": narration,
          "title": title, "result": result, "sprites": sprites, "names": names}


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
