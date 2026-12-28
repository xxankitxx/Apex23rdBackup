"""23 Dec: the exit clock's 30-minute limit and the opening-range stop that never trails (tests/exit_rail_24dec.cjs)."""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.skipif(not shutil.which("node"), reason="node is not installed")
def test_exit_clock_and_fixed_stop():
    r = subprocess.run(["node", str(ROOT / "tests" / "exit_rail_24dec.cjs")], cwd=ROOT, stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr


@pytest.mark.skipif(not shutil.which("node"), reason="node is not installed")
def test_reasons_are_in_plain_words():
    r = subprocess.run(["node", str(ROOT / "tests" / "plain_reasons_24dec.cjs")], cwd=ROOT, stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
