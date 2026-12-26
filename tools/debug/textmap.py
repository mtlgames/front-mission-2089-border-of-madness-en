"""Read emulator logs made with drawlog.lua + textlog.lua: which text each screen drew, where, and how wide its surface is.

    python -X utf8 tools/debug/textmap.py LOG.txt [...]

One line per drawn run: frame, caller, surface width, x0-x1, y, text, and the ids of the messages holding that text.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))  # before tools/debug: build, msg
import build  # noqa: E402
import msg  # noqa: E402


def runs(log):
    """[(frame, surface, "WxH", x0, y, x1, caller, text)] of a log's DRAW lines."""
    glyphs = msg.table()
    glyphs[msg.SPACE] = ' '
    out = []
    for m in re.finditer(r'DRAW (\d+) (\w{8}) (\d+x\d+) (\d+) (\d+) (\d+) (\w{8}) (\S+)', log):
        f, surf, size, x0, y, x1, lr, hexes = m.groups()
        out.append((int(f), surf, size, int(x0), int(y), int(x1), lr,
                    ''.join(glyphs[int(h, 16)] for h in hexes.split(','))))
    return out


def lines():
    """drawn line -> ids of the messages with that line."""
    out = {}
    for e in build.script():
        for line in re.split(r'\[[^]]*\]', e['jp']):
            line = re.sub('[\ufe00-\ufe0f]', '', line).strip('\u3000')
            if line:
                out.setdefault(line, []).append(e['id'])
    return out


def main():
    known, all_ids = lines(), [e['id'] for e in build.script()]
    for path in sys.argv[1:]:
        print('==', path)
        for f, _, size, x0, y, x1, lr, text in runs(Path(path).read_text(encoding='utf-8', errors='replace')):
            ids = known.get(text.strip('\u3000'), [])
            if m := re.match('#([\uff10-\uff19\\d]+)', text):  # build.py --marker: the entry's number in script()
                ids = [all_ids[int(m[1])]] if int(m[1]) < len(all_ids) else []
            print(f, lr, size, f'x{x0}-{x1}', f'y{y}', text, ' '.join(ids[:3]) + (f' +{len(ids) - 3}' if ids[3:] else ''))


if __name__ == '__main__':
    main()
