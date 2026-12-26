"""Save editor: patch bytes of slot 1's data block and fix its CRC, in both 32 KB banks.

    python -X utf8 tools/debug/save.py BASE.dsv OUT.dsv OFF=VAL [OFF=VAL ...]   (hex; OFF into the slot data)
    python -X utf8 tools/debug/save.py BASE.dsv                                  (print the data block)

Layout (docs/re/save.md): block = u16 CRC-16/CCITT-FALSE of data, u16 size, u8 0, data.
"""
import binascii
import struct
import sys

SLOT1 = 0x3100
BANKS = (0, 0x7F80)  # slot 1's two copies: 0x3100 and 0xB080


def crc(data):
    return binascii.crc_hqx(data, 0xFFFF)


def read_slot(sav, at=SLOT1):
    want, size = struct.unpack_from('<HH', sav, at)
    data = bytes(sav[at + 5:at + 5 + size])
    assert crc(data) == want, f'bad CRC at {at:#x}'
    return data


def patch(sav, edits):
    out = bytearray(sav)
    for bank in BANKS:
        at = SLOT1 + bank
        data = bytearray(read_slot(out, at))
        for off, val in edits.items():
            data[off] = val
        out[at + 5:at + 5 + len(data)] = data
        struct.pack_into('<H', out, at, crc(bytes(data)))
    return bytes(out)


def hero(sav, codes):
    """patch() edits that store the hero's name: up to 6 codes (386 + place in the `font` group), end mark FFFF."""
    data = read_slot(sav)
    bits = int.from_bytes(data, 'little')
    for i, code in enumerate((list(codes) + [0xFFFF] * 6)[:6]):
        at = 1151 + 16 * i
        bits = bits & ~(0xFFFF << at) | code << at
    new = bits.to_bytes(len(data), 'little')
    return {i: b for i, b in enumerate(new) if b != data[i]}


if __name__ == '__main__':
    base, *rest = sys.argv[1:]
    sav = open(base, 'rb').read()
    if not rest:
        print(read_slot(sav).hex(' '))
    else:
        out, *edits = rest
        e = {int(k, 16): int(v, 16) for k, v in (x.split('=') for x in edits)}
        open(out, 'wb').write(patch(sav, e))
