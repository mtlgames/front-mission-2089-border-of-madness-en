"""skillrun.py: run one of the skill's scripts from any shell (cmd.exe has no "$(...)"); passes its exit code on.

    python -X utf8 tools/skillrun.py emu.py <args>
"""
import os
import subprocess
import sys

from skill import SCRIPTS

sys.exit(subprocess.run([sys.executable, "-X", "utf8", os.path.join(SCRIPTS, sys.argv[1]), *sys.argv[2:]]).returncode)
