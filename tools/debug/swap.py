"""Show texts in boxes that viewall.py doesn't cover (terrain panel, answer lists), in the box itself (swap.lua).

    python -X utf8 tools/debug/swap.py NAME [...] [--rom build/fm2089bom_en.nds] [--states work/qa/tour_en] [--out work/qa/swap]

NAME is a row of SETS. The state comes from regen.py on the same build (--states). Shots: OUT/NAME/s001.png ...;
OUT/NAME/log.txt gets a "TEXT <key>" line per text shown, for textcover.py. Exit 1 when a text never came up.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import build  # noqa: E402
import msg  # noqa: E402
from skill import SKILL  # noqa: E402

# name: (state, ids to show, file and first-last message the box fetches there, keys per step, texts per step, frames)
SETS = {
    'terrain': ('battle_terrain', 'GeInfo:*', 'GeInfo', 0, 46, 'left;right', 1, 60),
}


def main():
    import fnmatch
    import ndspy.rom
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='+', choices=SETS)
    ap.add_argument('--rom', default='build/fm2089bom_en.nds')
    ap.add_argument('--states', default='work/qa/tour_en')
    ap.add_argument('--out', default='work/qa/swap')
    a = ap.parse_args()
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / a.rom))
    load = lambda name: msg.parse(bytes(rom.getFileByName(f'data/font/MsgLabels_{name}.msg')))  # noqa: E731
    bad = 0
    for name in a.names:
        state, ids, file, first, last, keys, per, gap = SETS[name]
        jobs = {}
        for e in build.script():
            if e['en'] and any(fnmatch.fnmatch(e['id'], g) for g in ids.split()):
                src, index = e['id'].split(':')
                data = '\0'.join(load(src)[int(index)][:-1]).encode('utf-8') + b'\0'
                jobs.setdefault(data, e['id'])
        out = ROOT / a.out / name
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        (out / 'job.txt').write_text(''.join(f'{i} {d.hex()}\n' for d, i in jobs.items()), encoding='utf-8', newline='\n')
        cmd = [sys.executable, '-X', 'utf8', f'{SKILL}/scripts/emu.py', a.rom, '--out', str(out), '--frames', '60000',
               '--state-in', f'{a.states}/{state}.ds0', '--script', 'tools/debug/swap.lua', '--script', 'tools/debug/panic.lua']
        for k, v in {'SWAP_JOB': f"'{a.out}/{name}/job.txt'", 'SWAP_COUNT': len(load(file)), 'SWAP_FROM': first,
                     'SWAP_TO': last, 'SWAP_KEYS': f"'{keys}'", 'SWAP_PER': per, 'SWAP_GAP': gap}.items():
            cmd += ['--var', f'{k}={v}']
        rc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace').returncode
        log = (out / 'log.txt').read_text(encoding='utf-8', errors='replace')
        got = set(re.findall(r'^SWAP \d+ (\S+)', log, re.M))
        with open(out / 'log.txt', 'a', encoding='utf-8', newline='\n') as f:
            f.writelines(f'TEXT {build.text_key(d):08X}\n' for d, i in jobs.items() if i in got)
        lost = [i for i in jobs.values() if i not in got]
        print(f'{name}: exit {rc}, {len(jobs) - len(lost)}/{len(jobs)} texts shown', *lost[:10])
        bad |= bool(rc or lost)
    return bad


if __name__ == '__main__':
    sys.exit(main())
