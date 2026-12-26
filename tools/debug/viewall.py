"""Show every dialogue and message-bar text of a build in the game's own 3-row text box, many per boot (viewall.lua).

    python -X utf8 tools/debug/viewall.py [ID_GLOB ...] [--rom build/fm2089bom_en.nds] [--out work/qa/view_all]

ID_GLOB matches script ids ("station_07:*"; default: all). Texts with the same bytes are shown once. Each page is one shot,
OUT/<block>/p001.png ..., and one row of OUT/<block>/pages.tsv: page, id, page of the text, text. Exit 1 when a page draws
other glyphs than the build's text holds, or never shows. OUT/<block>/log.txt gets a "TEXT <key>" line per proven text for
textcover.py. A block whose texts, font and viewer are unchanged since its last good run is skipped.
Not shown here: list rows and choices (docs/boxes.tsv rows that name their ids), which have boxes of their own,
and texts placed by [x] or [y] codes (terrain panel).
Message-bar texts get sample values for their variables (SAMPLE). Needs OUT/_state/base_00.ds0; makes it when it is old.
"""
import argparse
import fnmatch
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import build  # noqa: E402
import msg  # noqa: E402
from skill import SKILL  # noqa: E402
sys.path.append(f'{SKILL}/scripts')
import pool  # noqa: E402

DIALOGUE = ('station', 'tactics', 'common', 'dead')
BLOCK = 0xE00  # bytes of one joined message
NL, ROWS, HERO = '\ue8ff', 3, 'Storm'
VAR = '\ue801'
# stand-ins for [vN] outside dialogue: names, then parts and numbers (build.VARS says what each one holds)
SAMPLE = {0: HERO, 1: 'Sutherland', 2: '999', 3: '999', 4: '99', 5: 'Black', 6: 'ZENITH V Body', 7: '99', 8: 'Black',
          9: 'ZENITH V Body', 10: 'ZENITH V Body', 11: '99', 12: 'ZENITH V Body', 13: '99', 14: 'Duel', 15: 'ZENITH V Body'}


def strings(rom, globs, spell):
    """[(id, key, text to show)] of the texts that match, first of each text only."""
    out, files, seen = [], {}, set()
    for e in build.script():
        name, index = e['id'].split(':')
        if not e['en'] or e['id'] in build.claimed() or not index.isdigit() or build.group(e) not in build.shown() \
                or not any(fnmatch.fnmatch(e['id'], g) for g in globs):
            continue
        if name not in files:
            files[name] = msg.parse(bytes(rom.getFileByName(f'data/font/MsgLabels_{name}.msg')))
        text = '\0'.join(files[name][int(index)][:-1])
        key = build.text_key(text.encode('utf-8') + b'\0')
        if key in seen:
            continue
        seen.add(key)
        if any(c in text for c in '\ue805\ue806\ue807'):  # placed by pixel in a box of its own (terrain panel)
            continue
        if e['box'] not in DIALOGUE:
            for n, value in SAMPLE.items():
                text = text.replace(VAR + chr(n), spell(value))
        out.append((e['id'], key, text))
    return out


def pages(text):
    """A text's rows in whole pages of the box."""
    rows = text.split(NL)
    rows += [''] * (-len(rows) % ROWS)
    return [rows[i:i + ROWS] for i in range(0, len(rows), ROWS)]


def blocks(texts):
    """{block name: [(id, key, page number, rows)]}, one file per block, joined size up to BLOCK."""
    out, size, name = {}, 0, ''
    for id_, key, text in texts:
        file, new = id_.split(':')[0], pages(text)
        n = sum(len(NL.join(p).encode()) + 3 for p in new)
        old, _, part = name.rpartition('-')
        if old != file or size + n > BLOCK:
            name, size = f'{file}-{int(part) + 1 if old == file else 0}', 0
        out.setdefault(name, []).extend((id_, key, i + 1, p) for i, p in enumerate(new))
        size += n
    return out


def on_rows(log, glyphs):
    """{page: its rows joined by "|"} of the PAGE lines ("glyph:x"; a row starts where x goes back). A blank row the
    game adds shifts every later page of the block, so it shows as a difference there."""
    out = {}
    for ln in log.splitlines():
        if ln.startswith('PAGE') and len(ln.split()) == 4:
            text, last = '', -1
            for word in ln.split()[2].split(','):
                g, x = word.split(':')
                text, last = text + '|' * (int(x) <= last) + glyphs[int(g, 16)], int(x)
            out[int(ln.split()[1])] = text
    return out


def drawn(rows, glyphs):
    """The characters a page draws, spaces too, codes not."""
    out, chars = [], iter(''.join(rows))
    for c in chars:
        if c in msg.ARG_CODES:
            n = ord(next(chars))
            if msg.ARG_CODES[c] == 'v':
                assert n == 0, f'variable {n} without a sample'
                out += HERO
        elif ord(c) < len(glyphs):
            out.append(glyphs[ord(c)])
    return ''.join(out)


def main():
    import ndspy.rom
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ids', nargs='*', default=['*'])
    ap.add_argument('--rom', default='build/fm2089bom_en.nds')
    ap.add_argument('--out', default='work/qa/view_all')
    ap.add_argument('--jobs', type=int, default=6)
    a = ap.parse_args()
    out, state = ROOT / a.out, ROOT / a.out / '_state' / 'base_00.ds0'
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / a.rom))
    font_file, glyphs = bytes(rom.getFileByName(build.FONT)), msg.table()
    font = msg.Font(font_file)
    todo = blocks(strings(rom, a.ids, lambda s: msg.encode_en(s, msg.table(), font)))
    glyphs[msg.SPACE] = ' '
    assert todo, 'no text matches'
    stamp, sha = state.with_name('rom.sha1'), hashlib.sha1((ROOT / a.rom).read_bytes()).hexdigest()
    if not state.exists() or not stamp.exists() or stamp.read_text() != sha:
        subprocess.run([sys.executable, '-X', 'utf8', 'tools/debug/regen.py', 'base_00', '--rom', a.rom,
                        '--out', f'{a.out}/_state'], cwd=ROOT, check=True)
        stamp.write_text(sha)
    same = font_file + (ROOT / 'tools/debug/viewall.lua').read_bytes()

    def run(name):
        d, want = out / name, todo[name]
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True, exist_ok=True)
        data = NL.join(NL.join(rows) for *_, rows in want).encode('utf-8') + b'\0'
        texts = [drawn(rows, glyphs) for *_, rows in want]
        (d / 'job.txt').write_text(f'{data.hex()}\n{" ".join(str(len(t)) for t in texts)}\n')
        with open(d / 'pages.tsv', 'w', encoding='utf-8', newline='\n') as f:
            f.writelines(f'{n}\t{id_}\t{page}\t{t}\n' for n, ((id_, _, page, _), t) in enumerate(zip(want, texts), 1))
        rc = pool.run_cmd([sys.executable, '-X', 'utf8', f'{SKILL}/scripts/emu.py', a.rom, '--out', str(d),
                           '--state-in', str(state), '--frames', '60000', '--script', 'tools/debug/viewall.lua',
                           '--script', 'tools/debug/panic.lua', '--var', f"VIEW_JOB='{a.out}/{name}/job.txt'"],
                          out / f'{name}.emu.log', 5400)
        log = (d / 'log.txt').read_text(encoding='utf-8', errors='replace') if (d / 'log.txt').exists() else ''
        got = on_rows(log, glyphs)
        rows_of = ['|'.join(filter(None, (drawn([r], glyphs) for r in rows))) for *_, rows in want]
        wrong = {n: t for n, t in enumerate(rows_of, 1) if got.get(n) != t}
        failed = {want[n - 1][1] for n in wrong}
        with open(d / 'log.txt', 'a', encoding='utf-8', newline='\n') as f:
            f.writelines(f'TEXT {key:08X}\n' for key in dict.fromkeys(w[1] for w in want) if key not in failed)
        if wrong:
            print(f'{name}: exit {rc}, {len(wrong)}/{len(want)} pages differ', flush=True)
            for n, t in list(wrong.items())[:3]:
                print(f'  {want[n - 1][0]} page {want[n - 1][2]}: wanted {t!r}, drew {got.get(n)!r}', flush=True)
        return rc or bool(wrong)

    done = pool.run_pool(list(todo), run, workers=a.jobs, marker=lambda n: out / n / 'done',
                         key=lambda n: hashlib.sha1(repr(todo[n]).encode() + same).hexdigest())
    bad = [n for n, r in done.items() if r.startswith('FAIL')]
    print(f'{len(done) - len(bad)}/{len(done)} blocks, {sum(map(len, todo.values()))} pages')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
