"""23 Dec: the page stops unseen work and describes the pair account in its own words (tests/page188_cost.cjs)."""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.skipif(not shutil.which("node"), reason="node is not installed")
def test_page_cost_and_pair_words():
    r = subprocess.run(["node", str(ROOT / "tests" / "page188_cost.cjs")], cwd=ROOT, stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "PASS 18 page cost and pair wording cases" in r.stdout
