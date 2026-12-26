import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools' / 'debug'))
import save  # noqa: E402


def fake_save():
    sav = bytearray(0x10000)
    data = bytes(range(16))
    for bank in save.BANKS:
        at = save.SLOT1 + bank
        struct.pack_into('<HHB', sav, at, save.crc(data), len(data), 0)
        sav[at + 5:at + 5 + len(data)] = data
    return bytes(sav)


def test_patch_edits_both_banks_and_keeps_the_crc_valid():
    out = save.patch(fake_save(), {4: 0x83})
    for bank in save.BANKS:
        data = save.read_slot(out, save.SLOT1 + bank)  # asserts the CRC
        assert data[4] == 0x83 and data[5] == 5


def test_hero_writes_only_the_name_bits():
    data = bytearray(b'\x55' * 0x6F0)
    sav = bytearray(0x10000)
    struct.pack_into('<HHB', sav, save.SLOT1, save.crc(bytes(data)), len(data), 0)
    sav[save.SLOT1 + 5:save.SLOT1 + 5 + len(data)] = data
    for i, b in save.hero(bytes(sav), (565, 592)).items():
        data[i] = b
    bits = int.from_bytes(data, 'little')
    assert [bits >> 1151 + 16 * i & 0xFFFF for i in range(6)] == [565, 592] + [0xFFFF] * 4
    assert bits & (1 << 1151) - 1 == int.from_bytes(b'\x55' * 0x6F0, 'little') & (1 << 1151) - 1
    assert bits >> 1151 + 96 == int.from_bytes(b'\x55' * 0x6F0, 'little') >> 1151 + 96


def test_viewer_pads_texts_to_pages_and_sees_a_wrong_row():
    import viewall
    nl = viewall.NL
    assert [r for _, _, _, r in viewall.blocks([('a:0', 1, f'x{nl}y'), ('a:1', 2, nl.join('pqrs'))])['a-0']] == [
        ['x', 'y', ''], ['p', 'q', 'r'], ['s', '', '']]
    log = 'PAGE 1 0:2,1:9,2:2 40\nPAGE 2 0:2,1:9,2:16 80\nVIEW\n'
    assert viewall.on_rows(log, 'abc') == {1: 'ab|c', 2: 'abc'}


def test_scene_list_parses():
    import regen
    rows = {r[0]: r for r in regen.read_scenes((Path(regen.__file__).parent / 'scenes.tsv').read_text(encoding='utf-8'))}
    assert rows['base_07'][1:] == (7, '', True, [], {})
    assert rows['name_47'][1:] == (47, '', False, [], {})
    assert regen.read_scenes('x\t0\ta\tf.lua ITEM=0x30\tb0=11')[0][4:] == (['f.lua', 'ITEM=0x30'], {0xb0: 0x11})
    assert rows['title'][1] is None
    assert regen.expand('a;2*(b;c);d') == 'a\nb\nc\nb\nc\nd\n'
