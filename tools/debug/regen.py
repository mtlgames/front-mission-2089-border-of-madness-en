"""Debug tool: boot every scene in tools/debug/scenes.tsv cold, leave a state and a proof shot in work/states/.

    python -X utf8 tools/debug/regen.py [NAME_GLOB ...] [--rom ROM --out DIR] [--jobs N] [--log] [--shot-every N]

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
sys.path.append(f'{SKILL}/scripts')
import sheet  # noqa: E402

ROM = 'rom/Front Mission 2089 - Border of Madness.nds'
BASE = ROOT / 'work' / 'saves' / 'base.dsv'
OUT = ROOT / 'work' / 'states'
LOG, HERO = [], []
MISSION_RAM = 0x02126812


def read_scenes(text, english=False):
    """name<TAB>mission index or "-" (blank save)<TAB>extra route steps, ";"-separated, "NxSTEP;STEP" repeats
    [<TAB>cheat: "script.lua [VAR=VAL ...]" from tools/debug/[<TAB>slot edits "OFF=VAL ..." in hex]]."""
    rows = []
    for line in text.splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        name, mission, steps, cheat, edits = (line.split('\t') + ['', '', ''])[:5]
        # "47?" = load mission 47 but skip the RAM proof (a scene that rewrites the index)
        proof = not mission.endswith('?')
        # "@file.txt" as a step = the steps in tools/routes/file.txt (recorded battle inputs)
        # an English build takes file_en.txt where there is one: longer text shifts a battle's timing
        steps = ';'.join(route(s[1:], english) if s.startswith('@') else s for s in steps.split(';'))
        rows.append((name, None if mission == '-' else int(mission.rstrip('?')), expand(steps), proof, cheat.split(),
                     {int(k, 16): int(v, 16) for k, v in (e.split('=') for e in edits.split())}))
    assert len({r[0] for r in rows}) == len(rows), 'duplicate scene name'
    return rows


def route(name, english):
    path = ROOT / 'tools' / 'routes' / name
    en = path.with_name(f'{path.stem}_en{path.suffix}')
    return (en if english and en.exists() else path).read_text(encoding='utf-8').strip()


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
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    head, tail = (ROOT / 'tools' / 'routes' / 'save.txt').read_text(encoding='utf-8').rsplit('\n900 -\n', 1)
    # the English runs longer: taps on the Mission Log icon page it, and only highlight the icon once the base is up
    more = '\n6 t125,116\n34 -' * 80 if rom != ROM else ''
    (out / 'route.txt').write_text(f'{head}{more}\n900 -\n{tail}', encoding='utf-8', newline='\n')
    rc = emu(rom, out, '--route', str(out / 'route.txt'))
    made = next(out.glob('*.dsv'), None)
    assert rc == 0 and made, f'base save run failed: exit {rc}, {out}'
    sav = made.read_bytes()
    save.read_slot(sav)  # raises unless slot 1 was written
    BASE.parent.mkdir(parents=True, exist_ok=True)
    # the route's presses type kana after the default name: store "Storm" alone in the English save
    BASE.write_bytes(save.patch(sav, save.hero(sav, (565, 592, 587, 590, 585))) if rom != ROM else sav)


def game_over_shown(png):
    """Battle rolls differ per run (the clock seeds them), so go_over's recorded inputs can miss: the bright
    "GAME OVER" lettering must be on the lower screen (y 192+) of the last frame."""
    _, _, bpp, rows = sheet.read_png(png)
    hits = 0
    for y in range(251, 284, 2):
        for x in range(60, 197, 2):
            r, g, b = rows[y][x * bpp:x * bpp + 3]
            hits += r > 230 and 190 < g < 240 and 190 < b < 240
    return hits > 150


def scene(rom, row):
    name, mission, steps, proof, cheat, edits = row
    run = OUT / '_run' / name
    shutil.rmtree(run, ignore_errors=True)
    run.mkdir(parents=True)
    route = (ROOT / 'tools' / 'routes' / ('boot.txt' if mission is None else 'load.txt')).read_text(encoding='utf-8')
    (run / 'route.txt').write_text(route.rstrip('\n') + '\n' + steps, encoding='utf-8', newline='\n')
    args = ['--route', str(run / 'route.txt'), '--state-out', str(run / f'{name}.ds0'), '--smoke']
    if mission is not None:
        edited = save.patch(save.patch(BASE.read_bytes(), save.hero(BASE.read_bytes(), HERO)) if HERO else BASE.read_bytes(), {4: mission | (mission & 1) << 7, 5: mission >> 1, **edits})
        (run / 'edit.dsv').write_bytes(edited)
        args += ['--sav', str(run / 'edit.dsv'), '--script', 'tools/debug/warp.lua',
                 '--var', f'SCENE_FLAG={MISSION_RAM:#x}', '--var', f'SCENE_VAL={mission}']
    for word in cheat:  # "a.lua VAR=VAL b.lua"
        args += ['--script', f'tools/debug/{word}'] if word.endswith('.lua') else ['--var', word]
    rc = emu(rom, run, *args, *LOG)
    if rc:
        return f'{name}: {"blank final frame" if rc == 3 else f"emu.py exit {rc}"} ({run})'
    log = (run / 'log.txt').read_text(encoding='utf-8', errors='replace').splitlines()
    if any(ln.startswith('PANIC') for ln in log):
        return f'{name}: the game halted itself, see PANIC in {run / "log.txt"}'
    if mission is not None and proof:
        if [ln.split()[0] for ln in log if ln.startswith('SCENE_')][-1:] != ['SCENE_OK']:
            return f'{name}: mission index is not {mission} at the end ({run})'
    if name == 'go_over' and not game_over_shown(run / 'final.png'):
        return f'{name}: GAME OVER is not on screen at the end ({run})'
    if not (run / f'{name}.ds0').exists():
        return f'{name}: no state written ({run})'
    shutil.move(run / f'{name}.ds0', OUT / f'{name}.ds0')
    shutil.copy(run / 'final.png', OUT / f'{name}.png')


def main():
    global OUT, LOG, BASE, HERO
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*')
    ap.add_argument('--rom', default=ROM)
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--out', type=Path, default=OUT, help='states and shots of another ROM: never over work/states')
    ap.add_argument('--log', action='store_true', help='text logs for textmap.py in OUT/_run/<scene>/log.txt')
    ap.add_argument('--shot-every', type=int, metavar='N', help='also a shot every N frames in OUT/_run/<scene>/')
    ap.add_argument('--resume', action='store_true', help='skip scenes whose shot in OUT is newer than the ROM')
    ap.add_argument('--hero', default='', help='hero name, up to 6 capitals (stress save: WWWWWW, the widest)')
    a = ap.parse_args()
    HERO = [386 + 161 + ord(c) - ord('A') for c in a.hero]  # font:161 = A
    assert a.rom == ROM or a.out.resolve() != OUT, 'a --rom other than the original needs its own --out'
    OUT, LOG = a.out.resolve(), ['--script', 'tools/debug/textlog.lua', '--script', 'tools/debug/drawlog.lua',
                                       '--script', 'tools/debug/files.lua', '--script', 'tools/debug/panic.lua'] * a.log
    LOG += ['--shot-every', str(a.shot_every)] if a.shot_every else []
    rows = read_scenes((ROOT / 'tools' / 'debug' / 'scenes.tsv').read_text(encoding='utf-8'), a.rom != ROM)
    if a.names:
        rows = [r for r in rows if any(fnmatch.fnmatch(r[0], p) for p in a.names)]
    assert rows, 'no scene matches'
    if a.resume:
        made = (ROOT / a.rom).stat().st_mtime
        rows = [r for r in rows if not (p := OUT / f'{r[0]}.png').exists() or p.stat().st_mtime < made]
    OUT.mkdir(parents=True, exist_ok=True)
    if a.rom != ROM:  # a save keeps the hero's name of the ROM that made it
        BASE = BASE.with_name('base_en.dsv')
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
