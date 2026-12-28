"""Every page test in tests/*.cjs is run by pytest.

25 Dec 2026: most of them were only ever started by hand, so a change to the page could break one without anybody seeing it. A script that has
a Python test of its own is left to that test. The two tools that measure instead of testing are named here and nowhere else.
"""
import os
import re
import shutil
import subprocess

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
MEASURING = {"live187_flicker_measure.cjs"}          # draw or measure something in a browser; they pass or fail nothing


def _named_elsewhere():
    names = set()
    for f in os.listdir(HERE):
        if f.startswith("test_") and f.endswith(".py") and f != os.path.basename(__file__):
            with open(os.path.join(HERE, f), encoding="utf-8", errors="replace") as h:
                names.update(re.findall(r"([\w.-]+\.cjs)", h.read()))
    return names


SCRIPTS = sorted(f for f in os.listdir(HERE) if f.endswith(".cjs"))
OWN = [f for f in SCRIPTS if f not in MEASURING and f not in _named_elsewhere()]


@pytest.mark.parametrize("script", OWN)
def test_page_script(script):
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not on this machine")
    run = subprocess.run([node, os.path.join(HERE, script)], capture_output=True, text=True, encoding="utf-8", errors="replace",
                         timeout=600, cwd=os.path.dirname(HERE))
    assert run.returncode == 0, (run.stdout[-3000:] + "\n" + run.stderr[-3000:])


def test_the_list_is_not_empty():
    assert len(OWN) >= 30 and not MEASURING - set(SCRIPTS)
