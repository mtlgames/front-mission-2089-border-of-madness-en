"""Show every redrawn picture in the game: open a screen of the same kind and swap the file it loads (files.lua).

    python -X utf8 tools/debug/pics.py [SET ...] [--rom build/fm2089bom_en.nds] [--states work/qa/tour_en] [--out work/qa/pics]

SETS names the screen, the file it loads there and the pictures to show instead. OUT/<set>/<picture>.png = one shot each.
The screens come from regen.py on the same build (--states). Exit 1 when a run fails or never opens the swapped file.
Only the files the game really opens count: sheets.py lists redrawn pictures that no run has loaded.
"""
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from skill import SKILL  # noqa: E402
sys.path.append(f'{SKILL}/scripts')
import pool  # noqa: E402

LEAVE = '6 t215,118;200 -;6 a;200 -;6 up;60 -;6 a'  # base screen -> Sortie -> yes
CARDS = [f'bg/mtittle_bg_{n:02}' for n in range(1, 62)]
HELPS = [f'bg/image{n:04}' for n in range(1, 16)] + [f'bg/tutorial_bg_{n:02}' for n in (4, 6, 7)]
SETUP = [f'BackGround/{n}' for n in ('atr-select_bg', 'buyitem_bg', 'buysetup_bg', 'col-select_bg', 'collection_bg_top',
                                     'hanger_bg', 'sellitem_bg', 'sellparts_bg_top', 'sellsetup_bg', 'setup_bg', 'setup_select',
                                     'stocksetup_bg', 'tradeitem_bg')]
# set: (scene of --states, route to just before the file loads, route to the shot, file it loads, pictures to load instead)
SETS = {
    'cards': ('base_00', LEAVE + ';250 -', '400 -', 'bg/mtittle_bg_01', CARDS + ['result/ResultBG']),
    'helps': ('base_00', LEAVE + ';250 -', '400 -', 'bg/mtittle_bg_01', HELPS),
    'posts': ('base_00', LEAVE + ';250 -', '400 -', 'bg/mtittle_bg_01', ['Base/CommandPostLowerBG', 'Base/MercenaryPostLowerBG']),
    'faces': ('base_00', LEAVE + ';600 -;6 a;90 -;6 a;8 -', '160 -', 'Rain_l_01', ['Attacker', 'Commander', 'Missiler']),
    'setup': ('hangar', '4 -', '6 a;500 -', 'BackGround/setup_select', SETUP),
    'title': ('title', '4 -', '6 start;300 -;6 start;600 -;6 down;40 -;6 a;200 -', 'title/config',
              ['title/newgame', 'title/nextnewgame', 'title/loadgame', 'Ending/ed_text']),
    'icons': ('save_menu', '4 -', '6 b;60 -;6 b;120 -;6 up;60 -;6 a;600 -', 'Entrance/office_icon',  # Back, leave, yes
              [f'Entrance/{n}_icon' for n in ('arena', 'exit', 'hanger', 'hanger2', 'office', 'save-load', 'station')]
              + ['Arena/noimage']),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('sets', nargs='*', choices=[[], *SETS])
    ap.add_argument('--rom', default='build/fm2089bom_en.nds')
    ap.add_argument('--states', default='work/qa/tour_en')
    ap.add_argument('--out', default='work/qa/pics')
    ap.add_argument('--jobs', type=int, default=6)
    a = ap.parse_args()
    out = ROOT / a.out
    emu = [sys.executable, '-X', 'utf8', f'{SKILL}/scripts/emu.py', a.rom]

    def ready(name):
        scene, route, *_ = SETS[name]
        d = out / '_run' / f'{name}_start'
        d.mkdir(parents=True, exist_ok=True)
        return pool.run_cmd([*emu, '--out', str(d), '--state-in', f'{a.states}/{scene}.ds0', '--route-str', route,
                             '--state-out', str(d / 'start.ds0')], d / 'emu.log', 600)

    def run(job):
        name, pic = job.split(' ')
        _, _, route, loads, _ = SETS[name]
        d, shot = out / '_run' / name / Path(pic).name, out / name / f'{Path(pic).name}.png'
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        shot.unlink(missing_ok=True)
        rc = pool.run_cmd([*emu, '--out', str(d), '--state-in', str(out / '_run' / f'{name}_start' / 'start.ds0'),
                           '--route-str', route, '--script', 'tools/debug/files.lua', '--script', 'tools/debug/panic.lua',
                           '--var', f"FILE_SWAP='{loads}={pic}'"], d / 'emu.log', 600)
        log = (d / 'log.txt').read_text(encoding='utf-8', errors='replace') if (d / 'log.txt').exists() else ''
        if rc or 'PANIC' in log or pic != loads and f'{pic}' not in log:
            return rc or 1
        shot.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(d / 'final.png', shot)
        return 0

    names = a.sets or list(SETS)
    bad = [n for n, r in pool.run_pool(names, ready, workers=a.jobs).items() if r.startswith('FAIL')]
    jobs = [f'{n} {p}' for n in names if n not in bad for p in SETS[n][4]]
    bad += [n for n, r in pool.run_pool(jobs, run, workers=a.jobs).items() if r.startswith('FAIL')]
    print(f'{len(jobs)} pictures, {len(bad)} failed', *(f'\n  failed: {b}' for b in bad))
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
