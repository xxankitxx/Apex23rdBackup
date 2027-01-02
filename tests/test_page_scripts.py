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

# 2 Jan 2027: the latency and old-against-new drivers of docs/258 to 269. Each stops at once without its arguments (an earlier copy
# of the source, or the name of a run), so here they could only fail. They are run by hand, as those documents describe.
NEEDS_ARGUMENTS = set("""
    alternate267.cjs alternate268.cjs bench269.cjs clock268.cjs clock269.cjs cold259.cjs
    frame269.cjs isolate264.cjs isolate265.cjs isolate266.cjs isolate267.cjs isolate268.cjs
    journals267.cjs ladder258.cjs latency258.cjs levels269.cjs matched258.cjs offset269.cjs
    parity258.cjs pipe258.cjs pipe259.cjs pipe260.cjs pipe261.cjs pipe262.cjs pipe263.cjs
    pipe264.cjs pipe265.cjs pipe266.cjs pipe267.cjs pipe268.cjs pressure259.cjs pressure260.cjs
    pressure261.cjs pressure262.cjs pressure263.cjs pressure264.cjs pressure265.cjs pressure266.cjs
    pressure267.cjs pressure268.cjs startup260.cjs startup261.cjs startup262.cjs startup263.cjs
    startup264.cjs startup265.cjs startup266.cjs startup267.cjs startup268.cjs stocks267.cjs
    twins269.cjs zones266.cjs
""".split())
# The seven generated Doc 269 comparisons live in test_audit273.py. Its
# fixture supplies the verified prior code and checks control rejection.
NEEDS_ARGUMENTS.update({"books269.cjs","cache269.cjs","flow269.cjs","levels269.cjs",
                        "research269.cjs","stocks269.cjs","wire269.cjs"})


def _named_elsewhere():
    names = set()
    for f in os.listdir(HERE):
        if f.startswith("test_") and f.endswith(".py") and f != os.path.basename(__file__):
            with open(os.path.join(HERE, f), encoding="utf-8", errors="replace") as h:
                names.update(re.findall(r"([\w.-]+\.cjs)", h.read()))
    return names


SCRIPTS = sorted(f for f in os.listdir(HERE) if f.endswith(".cjs"))
# Discover Python-owned tests once. Every entry uses the same inventory.
PYTHON_OWNED = _named_elsewhere()
OWN = [f for f in SCRIPTS if f not in MEASURING | NEEDS_ARGUMENTS | PYTHON_OWNED]


@pytest.mark.parametrize("script", OWN)
def test_page_script(script):
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not on this machine")
    run = subprocess.run([node, os.path.join(HERE, script)], capture_output=True, text=True, encoding="utf-8", errors="replace",
                         timeout=600, cwd=os.path.dirname(HERE))
    if run.returncode and "Cannot find module 'playwright'" in run.stderr:
        pytest.skip("browser test: set NODE_PATH to a folder that holds playwright (docs/232)")
    assert run.returncode == 0, (run.stdout[-3000:] + "\n" + run.stderr[-3000:])


def test_the_list_is_not_empty():
    assert len(OWN) >= 30 and not (MEASURING | NEEDS_ARGUMENTS) - set(SCRIPTS)
    assert set(SCRIPTS) == set(OWN) | MEASURING | NEEDS_ARGUMENTS | (PYTHON_OWNED & set(SCRIPTS))
