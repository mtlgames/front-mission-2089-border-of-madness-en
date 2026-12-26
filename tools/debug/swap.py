"""Show texts in boxes that viewall.py doesn't cover (terrain panel, answer and command lists), in the box itself (swap.lua).

    python -X utf8 tools/debug/swap.py [SET ...] [--rom build/fm2089bom_en.nds] [--states work/qa/tour_en] [--out work/qa/swap]

The screens come from regen.py on the same build (--states). One short run per OUT/<set>/sNNN.png; OUT/<set>/log.txt gets a
"TEXT <key>" line per text shown, for textcover.py. Exit 1 when a text never came up.
"""
import argparse
import fnmatch
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import build  # noqa: E402
import msg  # noqa: E402
from skill import SKILL  # noqa: E402
sys.path.append(f'{SKILL}/scripts')
import pool  # noqa: E402

BATTLE = '300 -;'  # battle_menu's state stands just before the PLAYER PHASE banner, which swallows keys
# The first fetch after a state load escapes the hook, so the battle lists are opened twice.
UNIT = BATTLE + '6 a;90 -;6 b;90 -;6 b;120 -;6 a;90 -'
SYSTEM = BATTLE + '6 start;90 -;6 b;90 -;6 b;120 -;6 start;90 -'
# set: (scene, route that opens the box, texts to show, file and messages the box fetches there, texts per run)
SETS = {
    'terrain': ('battle_menu', BATTLE + '6 up;40 -;6 up;40 -;6 up;60 -', 'GeInfo:*', 'GeInfo', range(47), 1),
    'answers': ('merc_choice', '4 -;6 a;60 -', 'choice', 'common', range(10, 29), 3),
    'commands': ('battle_menu', UNIT, 'row_command', 'tactics_command', range(6, 7), 1),
    'system': ('battle_menu', SYSTEM, 'row_wide', 'tactics_command', range(30, 35, 2), 3),
    'notes': ('battle_menu', SYSTEM, 'tactics_command:052 tactics_command:061', 'tactics_command', range(31, 32), 1),
    'start': ('title', '4 -;6 start;300 -;6 start;300 -', 'row_start', 'game', range(6), 2),
    'sort': ('parts_collection', '4 -;6 t230,8;60 -', 'sort_name', 'hanger', range(80, 97), 1),
    'keys': ('setup', '4 -;6 a;400 -', 'hanger:018 hanger:019 hanger:02[0-3] hanger:02[5-9] hanger:030', 'hanger', range(18, 31), 1),
}


def main():
    import ndspy.rom
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*', choices=[[], *SETS])
    ap.add_argument('--rom', default='build/fm2089bom_en.nds')
    ap.add_argument('--states', default='work/qa/tour_en')
    ap.add_argument('--out', default='work/qa/swap')
    ap.add_argument('--jobs', type=int, default=6)
    a = ap.parse_args()
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / a.rom))
    files = {}

    def load(name):
        if name not in files:
            files[name] = msg.parse(bytes(rom.getFileByName(f'data/font/MsgLabels_{name}.msg')))
        return files[name]

    todo, want = {}, {}
    for name in a.names or SETS:
        texts = {}
        for e in build.script():  # ids by glob, or every text of one box (docs/boxes.tsv)
            if e['en'] and (build.group(e) == SETS[name][2] or any(fnmatch.fnmatch(e['id'], g) for g in SETS[name][2].split())):
                src, index = e['id'].split(':')
                texts.setdefault('\0'.join(load(src)[int(index)][:-1]).encode('utf-8') + b'\0', e['id'])
        want[name], items, per = texts, list(texts.items()), SETS[name][5]
        shutil.rmtree(ROOT / a.out / name, ignore_errors=True)
        for i in range(0, len(items), per):
            todo[f'{name}/s{i // per + 1:03}'] = items[i:i + per]

    def run(job):
        scene, route, _, file, box, _ = SETS[job.split('/')[0]]
        d = ROOT / a.out / job
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        (d / 'job.txt').write_text(''.join(f'{i} {t.hex()}\n' for t, i in todo[job]), encoding='utf-8', newline='\n')
        cmd = [sys.executable, '-X', 'utf8', f'{SKILL}/scripts/emu.py', a.rom, '--out', str(d), '--route-str', route,
               '--state-in', f'{a.states}/{scene}.ds0', '--script', 'tools/debug/swap.lua', '--script', 'tools/debug/panic.lua']
        for k, v in {'SWAP_JOB': f"'{a.out}/{job}/job.txt'", 'SWAP_COUNT': len(load(file)),
                     'SWAP_FROM': box.start, 'SWAP_TO': box[-1], 'SWAP_STEP': box.step}.items():
            cmd += ['--var', f'{k}={v}']
        rc = pool.run_cmd(cmd, d / 'emu.log', 600)
        log = (d / 'log.txt').read_text(encoding='utf-8', errors='replace') if (d / 'log.txt').exists() else ''
        if rc or 'PANIC' in log or len(re.findall(r'^SWAP', log, re.M)) < len(todo[job]):
            return rc or 1
        shutil.copy(d / 'final.png', d.with_suffix('.png'))
        return 0

    bad = [n for n, r in pool.run_pool(list(todo), run, workers=a.jobs).items() if r.startswith('FAIL')]
    for name, texts in want.items():
        lost = {i for n in bad if n.startswith(f'{name}/') for _, i in todo[n]}
        (ROOT / a.out / name / 'log.txt').write_text(
            ''.join(f'TEXT {build.text_key(t):08X}\n' for t, i in texts.items() if i not in lost), encoding='utf-8')
        print(f'{name}: {len(texts) - len(lost)}/{len(texts)} texts shown', *sorted(lost)[:12])
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
