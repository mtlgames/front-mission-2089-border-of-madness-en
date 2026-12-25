"""Graphics-text survey: render every tile/screen/sprite/texture source in the ROM to labelled PNG sheets.

    python -X utf8 tools/gfxsweep.py          -> work/sweep/sheet_*.png + index.tsv + skipped.tsv

Sources: NCG/NCL/NSC .bin triples, Nitro NCGR/NCBR (+NCLR), the same inside LZ10 and .pk/.NPK packs,
and the slg/*_tga .ntft textures.
"""
import os
import struct
import sys

import ndspy.lz10
import ndspy.rom
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "work", "sweep")


def unlz(d):
    if d[:1] == b"\x10":
        try:
            return bytes(ndspy.lz10.decompress(d))
        except Exception:
            return d
    return d


def walk(folder, prefix=""):
    for i, name in enumerate(folder.files):
        yield prefix + name, folder.firstID + i
    for name, sub in folder.folders:
        yield from walk(sub, prefix + name + "/")


def rgb555(data):
    return [((c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8)
            for (c,) in struct.iter_unpack("<H", data[: len(data) & ~1])]


def tiles_4(data, bpp):
    size = 8 * bpp
    out = []
    for o in range(0, len(data) - size + 1, size):
        chunk = data[o:o + size]
        if bpp == 4:
            px = bytearray(64)
            px[0::2] = bytes(b & 15 for b in chunk)
            px[1::2] = bytes(b >> 4 for b in chunk)
        else:
            px = chunk
        out.append(bytes(px))
    return out


def tile_image(px, pal, base=0):
    im = Image.new("RGB", (8, 8))
    im.putdata([pal[(base + p) % len(pal)] if p else (255, 0, 255) for p in px])
    return im


def sheet_tiles(tiles, pal, cols=32):
    rows = max(1, (len(tiles) + cols - 1) // cols)
    im = Image.new("RGB", (cols * 8, rows * 8), (255, 0, 255))
    for i, t in enumerate(tiles):
        im.paste(tile_image(t, pal), (i % cols * 8, i // cols * 8))
    return im


def screen_image(tiles, pal, nsc, w, h, bpp):
    entries = [e for (e,) in struct.iter_unpack("<H", nsc[: len(nsc) & ~1])]
    im = Image.new("RGB", (w, h), (255, 0, 255))
    tw, th = w // 8, h // 8
    for i, e in enumerate(entries[: tw * th]):
        # text BG screens wider/taller than 256 are stored as 32x32 blocks
        block, rest = divmod(i, 1024)
        bw = max(1, tw // 32)
        x = (block % bw) * 32 + rest % min(tw, 32)
        y = (block // bw) * 32 + rest // min(tw, 32)
        n = e & 0x3FF
        if n >= len(tiles):
            continue
        t = tile_image(tiles[n], pal, (e >> 12) * 16 if bpp == 4 else 0)
        if e & 0x400:
            t = t.transpose(Image.FLIP_LEFT_RIGHT)
        if e & 0x800:
            t = t.transpose(Image.FLIP_TOP_BOTTOM)
        im.paste(t, (x * 8, y * 8))
    return im


def block(data, magic):
    """The Nitro block with this (reversed) magic inside `data`, without its 8-byte header."""
    o = data.find(magic)
    if o < 0:
        return None
    size = struct.unpack_from("<I", data, o + 4)[0]
    return data[o + 8:o + size]


def nitro_pal(data):
    b = block(data, b"TTLP")
    if b is None:
        return None
    size = struct.unpack_from("<I", b, 8)[0]
    return rgb555(b[16:16 + size]) or None


def nitro_chars(data):
    b = block(data, b"RAHC")
    if b is None:
        return None
    height, width, fmt = struct.unpack_from("<HHI", b, 0)
    linear = struct.unpack_from("<I", b, 12)[0] & 0xFF
    size = struct.unpack_from("<I", b, 16)[0]
    raw = b[24:24 + size]
    return raw, (4 if fmt == 3 else 8), linear, width


def nitro_image(data, pal):
    got = nitro_chars(data)
    if got is None:
        return None
    raw, bpp, linear, width = got
    pal = pal or [(i, i, i) for i in range(0, 256, 17 if bpp == 4 else 1)]
    if linear:
        px = bytearray()
        for b in raw:
            px += bytes((b & 15, b >> 4)) if bpp == 4 else bytes((b,))
        w = width * 8 if width != 0xFFFF else 256
        im = Image.new("RGB", (w, max(1, len(px) // w)), (255, 0, 255))
        im.putdata([pal[p % len(pal)] if p else (255, 0, 255) for p in px[: im.width * im.height]])
        return im
    cols = width if 0 < width <= 64 else 32
    return sheet_tiles(tiles_4(raw, bpp), pal, cols)


SIZES = {0: (8, 16, 32, 64), 1: (16, 32, 32, 64), 2: (8, 8, 16, 32)}  # shape -> widths
HEIGHTS = {0: (8, 16, 32, 64), 1: (8, 8, 16, 32), 2: (16, 32, 32, 64)}


def cells_image(chars, ncer, pal):
    """Assemble each NCER cell from its OBJs; all cells stacked into one column-wrapped image."""
    got, bank = nitro_chars(chars), block(ncer, b"KBEC")
    if got is None or bank is None:
        return None
    raw, bpp, linear, width = got
    pal = pal or [(i, i, i) for i in range(0, 256, 17 if bpp == 4 else 1)]
    count, extended, offset, mapping = struct.unpack_from("<HHII", bank, 0)
    entry = 16 if extended & 1 else 8
    oam_base = offset + count * entry
    shots = []
    for i in range(min(count, 60)):
        objects, _, at = struct.unpack_from("<HHI", bank, offset + i * entry)
        parts = []
        for k in range(objects):
            a0, a1, a2 = struct.unpack_from("<HHH", bank, oam_base + at + 6 * k)
            shape, size = a0 >> 14, a1 >> 14
            if shape > 2:
                continue
            w, h = SIZES[shape][size], HEIGHTS[shape][size]
            x, y = a1 & 0x1FF, a0 & 0xFF
            x, y = x - 512 if x >= 256 else x, y - 256 if y >= 128 else y
            tile = (a2 & 0x3FF) << (mapping & 7)
            base = (a2 >> 12) * 16 if bpp == 4 else 0
            step = 8 * bpp
            if linear:
                data = raw[tile * 32:tile * 32 + w * h * bpp // 8]
                px = [v for b in data for v in ((b & 15, b >> 4) if bpp == 4 else (b,))]
            else:
                px = [0] * (w * h)
                for n in range(w * h // 64):
                    num = tile * 32 // step + n if width == 0xFFFF else (a2 & 0x3FF) + n // (w // 8) * width + n % (w // 8)
                    chunk = tiles_4(raw[num * step:(num + 1) * step], bpp)
                    if not chunk:
                        continue
                    for row in range(8):
                        start = (n // (w // 8) * 8 + row) * w + n % (w // 8) * 8
                        px[start:start + 8] = chunk[0][row * 8:row * 8 + 8]
            px = (px + [0] * (w * h))[: w * h]
            im = Image.new("RGBA", (w, h))
            im.putdata([(*pal[(base + p) % len(pal)], 255) if p else (0, 0, 0, 0) for p in px])
            if a1 & 0x1000:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            if a1 & 0x2000:
                im = im.transpose(Image.FLIP_TOP_BOTTOM)
            parts.append((x, y, im))
        if not parts:
            continue
        x0, y0 = min(p[0] for p in parts), min(p[1] for p in parts)
        cell = Image.new("RGBA", (max(p[0] + p[2].width for p in parts) - x0,
                                  max(p[1] + p[2].height for p in parts) - y0), (255, 0, 255, 255))
        for x, y, im in reversed(parts):
            cell.alpha_composite(im, (x - x0, y - y0))
        shots.append(cell.convert("RGB"))
    if not shots:
        return None
    x = y = row = 0
    places = []
    for cell in shots:
        if x + cell.width > 256 and x:
            x, y, row = 0, y + row + 2, 0
        places.append((x, y))
        x, row = x + cell.width + 2, max(row, cell.height)
    out = Image.new("RGB", (max(256, max(c.width for c in shots)), y + row), (90, 0, 90))
    for cell, at in zip(shots, places):
        out.paste(cell, at)
    return out


def custom_triple(ncg, ncl, nsc):
    """The game's own NCG/NCL/NSC files: 4-byte magic, u32 size field(s), then raw data."""
    ncg, ncl = unlz(ncg), unlz(ncl)
    colors = struct.unpack_from("<I", ncl, 4)[0]
    pal = rgb555(ncl[8:8 + colors * 2])
    count = struct.unpack_from("<I", ncg, 4)[0]
    bpp = 4 if count and (len(ncg) - 8) // count < 48 else 8
    bpp = 4 if count and (len(ncg) % (count * 32)) < 64 and len(ncg) < count * 64 else bpp
    header = len(ncg) - count * bpp * 8
    tiles = tiles_4(ncg[header:], bpp)
    if nsc is None:
        return sheet_tiles(tiles, pal)
    nsc = unlz(nsc)
    size = struct.unpack_from("<I", nsc, 4)[0]
    w, h = nsc[8] * 8 or 256, nsc[9] * 8 or 192
    return screen_image(tiles, pal, nsc[12:12 + size * 2], w, h, bpp)


def pack_image(data):
    """Render a decompressed pack: Nitro (RGCN+RLCN) or the game's NCG+NCL+NSC members."""
    if b"RAHC" in data:
        try:
            cells = cells_image(data, data, nitro_pal(data)) if b"KBEC" in data else None
        except struct.error:  # some packs carry a cell bank in another layout: show raw tiles
            cells = None
        return cells or nitro_image(data, nitro_pal(data))
    starts = sorted(i for m in (b"NCG\0", b"NCL\0", b"NSC\0") for i in [data.find(m)] if i >= 0)
    if not starts:
        return None
    parts = {data[s:s + 3]: data[s:e] for s, e in zip(starts, starts[1:] + [len(data)])}
    if b"NCG" in parts and b"NCL" in parts:
        return custom_triple(parts[b"NCG"], parts[b"NCL"], parts.get(b"NSC"))
    return None


def texture(name, ntft, ntfp):
    pal = rgb555(ntfp)
    n = len(ntft)
    # A5I3 / A3I5 / 8bpp all store one byte per pixel
    bits = 5 if len(pal) > 8 else 3
    w = 256 if n >= 4096 else 32
    im = Image.new("RGB", (w, max(1, n // w)))
    im.putdata([pal[(b & ((1 << bits) - 1)) % len(pal)] if b else (255, 0, 255) for b in ntft[: im.width * im.height]])
    return im


def collect(rom):
    files = {n: rom.files[i] for n, i in walk(rom.filenames)}
    skipped = []
    for name in sorted(files):
        base, ext = os.path.splitext(name)
        data = bytes(files[name])
        try:
            if name.endswith("_ncg.bin"):
                stem = name[: -len("_ncg.bin")]
                ncl = files.get(stem + "_ncl.bin")
                nsc = files.get(stem + "_nsc.bin")
                if ncl is None:
                    skipped.append((name, "no palette"))
                    continue
                yield name, custom_triple(data, bytes(ncl), None if nsc is None else bytes(nsc))
            elif ext.upper() in (".NCGR", ".NCBR"):
                pal = files.get(base + ".NCLR")
                colors = None if pal is None else nitro_pal(unlz(bytes(pal)))
                cells = files.get(base + ".NCER")
                im = None if cells is None else cells_image(unlz(data), unlz(bytes(cells)), colors)
                im = im or nitro_image(unlz(data), colors)
                if im is None:
                    skipped.append((name, "no char block"))
                else:
                    yield name, im
            elif ext.lower() in (".pk", ".npk"):
                if ".script." in name or ".txt." in name:
                    continue
                im = pack_image(unlz(data))
                if im is None:
                    skipped.append((name, "no image members"))
                else:
                    yield name, im
            elif ext == ".ntft":
                pal = files.get(base + ".ntfp")
                if pal is not None:
                    yield name, texture(name, unlz(data), unlz(bytes(pal)))
        except Exception as error:
            skipped.append((name, repr(error)))
    with open(os.path.join(OUT, "skipped.tsv"), "w", encoding="utf-8") as f:
        f.writelines(f"{n}\t{why}\n" for n, why in skipped)


def main():
    os.makedirs(OUT, exist_ok=True)
    rom = ndspy.rom.NintendoDSRom.fromFile(os.path.join(ROOT, "rom", "Front Mission 2089 - Border of Madness.nds"))
    only = sys.argv[1:]
    groups = {}
    for name, im in collect(rom):
        if only and not any(name.startswith(p) for p in only):
            continue
        groups.setdefault(os.path.dirname(name).replace("/", "_"), []).append((name, im))
    index = []
    for group, items in groups.items():
        page, x, y, row_h, n = 0, 0, 0, 0, 0
        sheet = Image.new("RGB", (1040, 1400), (40, 40, 40))
        draw = ImageDraw.Draw(sheet)

        def flush():
            path = os.path.join(OUT, f"{group}_{page:02d}.png")
            sheet.crop((0, 0, 1040, min(1400, y + row_h + 4))).save(path)

        for name, im in items:
            if im.width > 256 or im.height > 400:
                im = im.crop((0, 0, min(256, im.width), min(400, im.height)))
            cw, ch = 260, im.height + 14
            if x + cw > 1040:
                x, y, row_h = 0, y + row_h, 0
            if y + ch > 1400:
                flush()
                page, x, y, row_h = page + 1, 0, 0, 0
                sheet = Image.new("RGB", (1040, 1400), (40, 40, 40))
                draw = ImageDraw.Draw(sheet)
            draw.text((x + 2, y + 1), os.path.basename(name)[:42], fill=(255, 255, 0))
            sheet.paste(im, (x, y + 12))
            index.append(f"{group}_{page:02d}.png\t{name}\n")
            x, row_h = x + cw, max(row_h, ch)
        flush()
    with open(os.path.join(OUT, "index.tsv"), "w", encoding="utf-8") as f:
        f.writelines(index)
    print(len(index), "images in", len({line.split(chr(9))[0] for line in index}), "sheets")


if __name__ == "__main__":
    main()
