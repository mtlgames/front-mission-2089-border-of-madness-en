"""Runs -> review sheets and text logs for the visual-QA gate (qa_gate.py, vqa.py, textcover.py).

    python -X utf8 tools/debug/sheets.py [--view work/qa/view_all] [--tour work/qa/tour_en] [--jp work/states] [--out work/qa]

OUT/tour/<block>/text.png       every page of a viewall.py block (the text box, 2x)
OUT/tour/<scene>/screen.png     the last frame of a regen.py scene, and OUT/tour_jp/<scene>/screen.png the original's
OUT/tour/<scene>/play.png       the frames a scene shot on its way (regen.py --shot-every), repeats left out
OUT/tour/<set>/box.png          every step of a swap.py set
OUT/cover/<name>/log.txt        its text log
Only finished runs count; a sheet newer than its run is kept.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from skill import SKILL  # noqa: E402

BOX = '0,142,256,50'  # the 3-row text box of the command post, on the two stacked screens


def sheet(out, srcs, *args):
    """One PNG at `out`; False when it is newer than every source."""
    srcs = [Path(s) for s in srcs]
    if out.exists() and out.stat().st_mtime > max(s.stat().st_mtime for s in srcs):
        return False
    out.parent.mkdir(parents=True, exist_ok=True)
    for old in out.parent.glob(f'{out.stem}*.png'):  # sheet.py adds _2, _3 for more pages
        old.unlink()
    subprocess.run([sys.executable, '-X', 'utf8', f'{SKILL}/scripts/sheet.py', *map(str, srcs), '--out', str(out), *args],
                   cwd=ROOT, check=True, capture_output=True)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--view', default='work/qa/view_all')
    ap.add_argument('--tour', default='work/qa/tour_en')
    ap.add_argument('--swap', default='work/qa/swap')
    ap.add_argument('--jp', default='work/states')
    ap.add_argument('--out', default='work/qa')
    a = ap.parse_args()
    out, made = ROOT / a.out, 0
    logs = {}
    for done in sorted((ROOT / a.view).glob('*/done')):
        d = done.parent
        made += sheet(out / 'tour' / d.name / 'text.png', sorted(d.glob('p*.png')), '--crop', BOX, '--zoom', '2', '--cols', '3',
                      '--max', '45')
        logs[d.name] = d / 'log.txt'
    for shot in sorted((ROOT / a.tour).glob('*.png')):
        run = ROOT / a.tour / '_run' / shot.stem
        made += sheet(out / 'tour' / shot.stem / 'screen.png', [shot], '--zoom', '2')
        twin = ROOT / a.jp / shot.name
        if twin.exists():
            sheet(out / 'tour_jp' / shot.stem / 'screen.png', [twin], '--zoom', '2')
        frames = sorted(run.glob('f*.png'))
        if frames:  # 1800: the load route's frames, the same in every scene
            made += sheet(out / 'tour' / shot.stem / 'play.png', frames, '--from', '4200', '--changed', '0.03', '--div', '1',
                          '--cols', '5', '--max', '15')
        logs[shot.stem] = run / 'log.txt'
    for d in sorted((ROOT / a.swap).glob('*/')):
        if shots := sorted(d.glob('s[0-9]*.png')):
            made += sheet(out / 'tour' / d.name / 'box.png', shots, '--div', '1', '--cols', '5', '--max', '15')
            logs[d.name] = d / 'log.txt'
    for name, log in logs.items():
        if log.exists():
            to = out / 'cover' / name / 'log.txt'
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(log, to)
    print(f'{made} sheets made, {len(logs)} runs')


if __name__ == '__main__':
    sys.exit(main())
