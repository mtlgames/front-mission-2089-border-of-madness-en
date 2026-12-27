"""Show any message in the game's own dialogue box.

    python -X utf8 tools/debug/view.py FILE:INDEX [...] [--rom ROM] [--out DIR]
    e.g. view.py station_07:3 parts_help_01:0     (FILE = data/font/MsgLabels_<FILE>.msg)

Needs work/states/base_00.ds0 (tools/debug/regen.py base_00). Shots: DIR/<file>_<index>.png.
ponytail: one box only (command post). Phase 5 adds boxes per text group if this one is not enough.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.append(str(ROOT / 'tools'))
import msg  # noqa: E402
from skill import SKILL  # noqa: E402

ROM = 'rom/Front Mission 2089 - Border of Madness.nds'


def payload(rom, spec):
    name, index = spec.split(':')
    data = bytes(rom.files[rom.filenames.idOf(f'data/font/MsgLabels_{name}.msg')])
    parts = msg.parse(data)[int(index)]
    return b'\0'.join(p.encode('utf-8') for p in parts[:-1]) + b'\0'


def main():
    import ndspy.rom
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ids', nargs='+')
    ap.add_argument('--rom', default=ROM)
    ap.add_argument('--out', default='work/qa/view')
    ap.add_argument('--state', default='work/states/base_00.ds0', help='one made on --rom: an older build shows black')
    a = ap.parse_args()
    rom = ndspy.rom.NintendoDSRom.fromFile(str(ROOT / a.rom))
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    bad = 0
    for spec in a.ids:
        run = out / '_run' / spec.replace(':', '_')
        rc = subprocess.run(
            [sys.executable, '-X', 'utf8', f'{SKILL}/scripts/emu.py', a.rom, '--out', str(run),
             '--state-in', a.state,'--route-str', '6 a;600 -',
             '--script', 'tools/debug/view.lua', '--var', f"VIEW_HEX='{payload(rom, spec).hex()}'"],
            cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace').returncode
        log = run / 'log.txt'
        if rc or not log.exists() or 'VIEW shown' not in log.read_text(encoding='utf-8', errors='replace'):
            print(f'{spec}: not shown (emu exit {rc}, {run})')
            bad = 1
            continue
        shutil.copy(run / 'final.png', out / (spec.replace(':', '_') + '.png'))
        print(out / (spec.replace(':', '_') + '.png'))
    return bad


if __name__ == '__main__':
    sys.exit(main())
