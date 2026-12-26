"""check.py: the repo's one-command check (the pre-commit hook runs it): every test, the width lint, plus the text lint once it exists.

    python -X utf8 tools/check.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CMDS = [["-m", "pytest", "-q", "tests"], ["tools/fit.py", "--lint"]]
if (ROOT / "tools" / "batches.py").exists():
    CMDS += [["tools/batches.py", "lint"], ["tools/batches.py", "unreviewed"]]

# every command runs even when an earlier one fails; any failure fails the check
sys.exit(int(any([subprocess.run([sys.executable, "-X", "utf8", *c], cwd=ROOT).returncode for c in CMDS])))
