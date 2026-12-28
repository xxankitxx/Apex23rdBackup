"""25 Dec: the live card and the line of its total, run under pytest (no gateway, no engine, no market data):
    APEX_PORT=8844 py -3.13 -B -m pytest tests/test_live_card_25dec.py -q -p no:cacheprovider"""
import os
import re
import shutil
import subprocess

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(os.path.dirname(HERE), "apex", "static")


def test_live_card_cases_pass_in_node():
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    run = subprocess.run([node, os.path.join(HERE, "live_card_25dec.cjs")], capture_output=True, text=True,
                         encoding="utf-8", timeout=120, stdin=subprocess.DEVNULL)
    assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-3000:]
    assert re.search(r"PASS \d+ live-card cases", run.stdout), run.stdout[-500:]


def test_nothing_is_hidden_faded_or_too_small():
    for name in ("live-card.css", "score-trail.css"):
        css = open(os.path.join(STATIC, name), encoding="utf-8").read()
        assert not re.search(r"grayscale|saturate|opacity", css), name
        sizes = [float(x) for x in re.findall(r"font(?:-size)?:[^;{}]*?(\d+(?:\.\d+)?)px", css)]
        assert sizes and min(sizes) >= 12, name
