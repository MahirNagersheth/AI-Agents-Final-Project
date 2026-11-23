"""Run generated code against a task's tests, in an isolated subprocess.

Returns True iff the code defines the entry point and all asserts pass within
the timeout. The subprocess uses `-I` (isolated) so a planted module next to
the temp file cannot be imported, and runs in a temp dir.

NOTE: this executes model-generated code. For untrusted large runs, put this
behind a container/Modal sandbox. For the course scope, subprocess + timeout
is the usual compromise; keep it on throwaway tasks.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import os

from core.types import Task
from core import config

# Prepended to every candidate program so plotting/benchmark code cannot open a
# GUI window and block the run. Forces a headless matplotlib backend BEFORE the
# candidate imports matplotlib, and makes plt.show() a no-op. Many BigCodeBench
# tasks draw charts; without this they freeze on plt.show() waiting for a click.
_HEADLESS_PREAMBLE = (
    "import os as _os\n"
    "_os.environ.setdefault('MPLBACKEND', 'Agg')\n"
    "try:\n"
    "    import matplotlib as _mpl\n"
    "    _mpl.use('Agg', force=True)\n"
    "    import matplotlib.pyplot as _plt\n"
    "    _plt.show = lambda *a, **k: None\n"
    "except Exception:\n"
    "    pass\n"
)


def run_tests(code: str, task: Task, timeout_s: int | None = None) -> bool:
    timeout_s = timeout_s or config.FROZEN["exec_timeout_s"]
    if not code or task.entry_point not in code:
        return False
    program = _HEADLESS_PREAMBLE + "\n" + code + "\n\n" + task.test_code + "\nprint('OK_ALL_PASS')\n"
    # headless env as a second guard (read by matplotlib even under `python -I`)
    env = dict(os.environ, MPLBACKEND="Agg")
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "candidate.py")
        with open(path, "w") as f:
            f.write(program)
        try:
            proc = subprocess.run(
                [sys.executable, "-I", path],
                cwd=d, capture_output=True, text=True, timeout=timeout_s, env=env,
            )
        except subprocess.TimeoutExpired:
            return False
        return proc.returncode == 0 and "OK_ALL_PASS" in proc.stdout
