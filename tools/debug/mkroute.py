"""Write a route: a base route file, then press `key` every 40 frames for N frames, then extra steps.

    python -X utf8 tools/debug/mkroute.py OUT BASE MASH_FRAMES [STEP ...]    (STEP = "FRAMES BUTTONS")
"""
import sys


def build(base_text, mash_frames, steps, key='a'):
    mash = f'6 {key}\n34 -\n' * (mash_frames // 40)
    return base_text.rstrip('\n') + '\n' + mash + ''.join(s + '\n' for s in steps)


if __name__ == '__main__':
    out, base, n, *steps = sys.argv[1:]
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(build(open(base, encoding='utf-8').read(), int(n), steps))
