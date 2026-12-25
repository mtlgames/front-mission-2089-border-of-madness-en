"""Debug tool: boot every scene in tools/debug/scenes.tsv cold, leave a state and a proof shot in work/states/.

    python -X utf8 tools/debug/regen.py [NAME_GLOB ...] [--rom ROM] [--jobs N]

A scene is: an edited copy of the base save (mission N, save.py), the load route, then the row's own steps.
Proof: the final frame is not blank and, for save scenes, RAM 0x02126812 (mission index) equals N.
The base save is made by the game itself (tools/routes/save.txt) into work/saves/base.dsv when missing.
(The skill's scene_states.py cannot give each scene its own save, hence this runner.)
"""
import argparse
import fnmatch
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'debug'))
sys.path.append(str(ROOT / 'tools'))
import save  # noqa: E402
from skill import SKILL  # noqa: E402

ROM = 'rom/Front Mission 2089 - Border of Madness.nds'
BASE = ROOT / 'work' / 'saves' / 'base.dsv'
OUT = ROOT / 'work' / 'states'
MISSION_RAM = 0x02126812


def read_scenes(text):
    """name<TAB>mission index or "-" (blank save)<TAB>extra route steps, ";"-separated, "NxSTEP;STEP" repeats
    [<TAB>cheat: "script.lua [VAR=VAL ...]" from tools/debug/[<TAB>slot edits "OFF=VAL ..." in hex]]."""
    rows = []
    for line in text.splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        name, mission, steps, cheat, edits = (line.split('\t') + ['', '', ''])[:5]
        # "47?" = load mission 47 but skip the RAM proof (a scene that rewrites the index)
        proof = not mission.endswith('?')
        rows.append((name, None if mission == '-' else int(mission.rstrip('?')), expand(steps), proof, cheat.split(),
                     {int(k, 16): int(v, 16) for k, v in (e.split('=') for e in edits.split())}))
    assert len({r[0] for r in rows}) == len(rows), 'duplicate scene name'
    return rows


def expand(steps):
    """"a;3*(6 a;60 -);b" -> route lines."""
    out, rest = [], steps
    while '*(' in rest:
        head, tail = rest.split('*(', 1)
        head, count = (head.rsplit(';', 1) if ';' in head else ('', head))
        body, rest = tail.split(')', 1)
        out += head.split(';') + body.split(';') * int(count)
        rest = rest.lstrip(';')
    out += rest.split(';')
    return ''.join(s + '\n' for s in out if s)


def emu(rom, out, *args):
    r = subprocess.run([sys.executable, '-X', 'utf8', f'{SKILL}/scripts/emu.py', rom, '--out', str(out), *args],
                       cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode


def make_base(rom):
    out = OUT / '_base'
    rc = emu(rom, out, '--route', 'tools/routes/save.txt')
    made = next(out.glob('*.dsv'), None)
    assert rc == 0 and made, f'base save run failed: exit {rc}, {out}'
    save.read_slot(made.read_bytes())  # raises unless slot 1 was written
    BASE.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(made, BASE)


def scene(rom, row):
    name, mission, steps, proof, cheat, edits = row
    run = OUT / '_run' / name
    shutil.rmtree(run, ignore_errors=True)
    run.mkdir(parents=True)
    route = (ROOT / 'tools' / 'routes' / ('boot.txt' if mission is None else 'load.txt')).read_text(encoding='utf-8')
    (run / 'route.txt').write_text(route.rstrip('\n') + '\n' + steps, encoding='utf-8', newline='\n')
    args = ['--route', str(run / 'route.txt'), '--state-out', str(run / f'{name}.ds0'), '--smoke']
    if mission is not None:
        edited = save.patch(BASE.read_bytes(), {4: mission | (mission & 1) << 7, 5: mission >> 1, **edits})
        (run / 'edit.dsv').write_bytes(edited)
        args += ['--sav', str(run / 'edit.dsv'), '--script', 'tools/debug/warp.lua',
                 '--var', f'SCENE_FLAG={MISSION_RAM:#x}', '--var', f'SCENE_VAL={mission}']
    if cheat:
        for var in cheat[1:]:
            args += ['--var', var]
        args += ['--script', f'tools/debug/{cheat[0]}']
    rc = emu(rom, run, *args)
    if rc:
        return f'{name}: {"blank final frame" if rc == 3 else f"emu.py exit {rc}"} ({run})'
    if mission is not None and proof:
        marks = [ln.split()[0] for ln in (run / 'log.txt').read_text(encoding='utf-8', errors='replace').splitlines()
                 if ln.startswith('SCENE_')]
        if marks[-1:] != ['SCENE_OK']:
            return f'{name}: mission index is not {mission} at the end ({run})'
    if not (run / f'{name}.ds0').exists():
        return f'{name}: no state written ({run})'
    shutil.move(run / f'{name}.ds0', OUT / f'{name}.ds0')
    shutil.copy(run / 'final.png', OUT / f'{name}.png')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*')
    ap.add_argument('--rom', default=ROM)
    ap.add_argument('--jobs', type=int, default=8)
    a = ap.parse_args()
    rows = read_scenes((ROOT / 'tools' / 'debug' / 'scenes.tsv').read_text(encoding='utf-8'))
    if a.names:
        rows = [r for r in rows if any(fnmatch.fnmatch(r[0], p) for p in a.names)]
    assert rows, 'no scene matches'
    OUT.mkdir(parents=True, exist_ok=True)
    if not BASE.exists() and any(r[1] is not None for r in rows):
        make_base(a.rom)
    with ThreadPoolExecutor(a.jobs) as pool:
        missed = [r for r, m in zip(rows, pool.map(lambda r: scene(a.rom, r), rows)) if m]
        # one retry: an overloaded machine can hang a single emulator
        misses = [m for m in pool.map(lambda r: scene(a.rom, r), missed) if m]
    for m in misses:
        print(m)
    print(f'{len(rows) - len(misses)}/{len(rows)} scenes reached')
    return 1 if misses else 0


if __name__ == '__main__':
    sys.exit(main())
