"""Runs -> review sheets and text logs for the visual-QA gate (qa_gate.py, vqa.py, textcover.py).

    python -X utf8 tools/debug/sheets.py [--view work/qa/view_all] [--tour work/qa/tour_en] [--jp work/states] [--out work/qa]

OUT/tour/<block>/text.png       every page of a viewall.py block (the text box, 2x)
OUT/tour/<scene>/screen.png     the last frame of a regen.py scene, and OUT/tour_jp/<scene>/screen.png the original's
OUT/tour/<scene>/play.png       the frames a scene shot on its way (regen.py --shot-every), repeats left out
OUT/tour/<set>/box.png          every step of a swap.py set
OUT/tour/pic_<set>/pics.png     the pictures of a pics.py set
OUT/cover/<name>/log.txt        its text log
Only finished runs count; a sheet newer than its run is kept. Exit 1 while a redrawn picture was never opened by the game.
"""
import argparse
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from skill import SKILL  # noqa: E402

BOX = '0,142,256,50'  # the 3-row text box of the command post, on the two stacked screens


POOL = ThreadPoolExecutor(6)
JOBS = []


def make(out, srcs, args):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name('part_' + out.name)  # renamed when whole: a killed run leaves no sheet that looks finished
    for old in [*out.parent.glob(f'{out.stem}*.png'), *out.parent.glob(f'{tmp.stem}*.png')]:  # sheet.py adds _2, _3
        old.unlink()
    # names relative to the run's folder: a scene's 300 full paths are over Windows' 32k limit for one command
    subprocess.run([sys.executable, '-X', 'utf8', f'{SKILL}/scripts/sheet.py', *(s.name for s in srcs), '--out', str(tmp),
                    *args], cwd=srcs[0].parent, check=True, capture_output=True)
    for page in sorted(out.parent.glob(f'{tmp.stem}*.png'), reverse=True):  # the first page last: its time is the check
        page.rename(page.with_name(page.name.removeprefix('part_')))


def sheet(out, srcs, *args):
    """Queue one PNG at `out`; False when it is newer than every source."""
    srcs = [Path(s) for s in srcs]
    if out.exists() and out.stat().st_mtime > max(s.stat().st_mtime for s in srcs):
        return False
    JOBS.append(POOL.submit(make, out, srcs, args))
    return True


def redrawn(built):
    """Paths of the picture files the build changes."""
    import ndspy.rom
    jp, en = (ndspy.rom.NintendoDSRom.fromFile(str(p)) for p in (next((ROOT / 'rom').glob('*.nds')), built))
    paths = [jp.filenames.filenameOf(i) for i, (x, y) in enumerate(zip(jp.files, en.files)) if x != y]
    # no code names these two (for the first, the game shows mtittle_bg_01)
    return [p for p in paths if p and not p.endswith(('.msg', '.fnt')) and not re.search('Mission01_Logo|GoOut/sally', p)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--view', default='work/qa/view_all')
    ap.add_argument('--tour', default='work/qa/tour_en')
    ap.add_argument('--swap', default='work/qa/swap')
    ap.add_argument('--pics', default='work/qa/pics', help='pics.py runs; the original ROM\'s in PICS_jp')
    ap.add_argument('--rom', default='build/fm2089bom_en.nds')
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
        frames = sorted(run.glob('f0*.png'))
        if frames:  # 1800: the load route's frames, the same in every scene
            made += sheet(out / 'tour' / shot.stem / 'play.png', frames, '--from', '4200', '--changed', '0.03', '--div', '1',
                          '--cols', '5', '--max', '15')
        logs[shot.stem] = run / 'log.txt'
    for d in sorted((ROOT / a.swap).glob('*/')):
        if shots := sorted(d.glob('s[0-9]*.png')):
            made += sheet(out / 'tour' / d.name / 'box.png', shots, '--div', '1', '--cols', '5', '--max', '15')
            logs[d.name] = d / 'log.txt'
    loaded = set()  # pictures some run has opened
    for src, to in ((a.pics, 'tour'), (a.pics + '_jp', 'tour_jp')):
        for d in sorted((ROOT / src).glob('[!_]*/')):
            crop = ['--crop', '0,0,256,192', '--max', '12'] if d.name in ('cards', 'helps', 'faces') else ['--max', '6']
            n = sheet(out / to / f'pic_{d.name}' / 'pics.png', sorted(d.glob('*.png')), *crop, '--zoom', '2', '--cols', '3')
            made += n and to == 'tour'
    for log in [*(ROOT / a.pics).glob('_run/*/*/log.txt'), *logs.values()]:
        if log.exists():
            found = re.findall(r'^FILE /?(\S+) \d+(?: -> (\S+))?$', log.read_text('utf-8', 'replace'), re.M)
            loaded.update((swapped or path).lower() for path, swapped in found)
    missing = [f for f in redrawn(ROOT / a.rom) if f.lower() not in loaded]
    for name, log in logs.items():
        if log.exists():
            to = out / 'cover' / name / 'log.txt'
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(log, to)
    for job in JOBS:
        job.result()  # raises what the sheet raised
    print(f'{made} sheets made,{len(logs)} runs', *(f'\n  redrawn picture no run has opened: {f}' for f in missing))
    return bool(missing)


if __name__ == '__main__':
    sys.exit(main())
