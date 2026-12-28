"""docs/187 (23 Dec): the LIVE panel's page side, run under pytest. The cases live in tests/live187_panel.cjs
(constructed publications, no gateway, no engine, no market data):
    APEX_PORT=8983 py -3.13 -B -m pytest tests/test_live187_panel.py -q -p no:cacheprovider"""
import os
import shutil
import subprocess

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))


def test_live_panel_cases_pass_in_node():
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    run = subprocess.run([node, os.path.join(HERE, "live187_panel.cjs")], capture_output=True, text=True,
                         encoding="utf-8", timeout=120, stdin=subprocess.DEVNULL)
    assert run.returncode == 0, run.stdout[-3000:] + run.stderr[-4000:]
    assert "PASS 25 LIVE-panel cases" in run.stdout, run.stdout[-500:]


def test_position_tiles_template_has_no_stray_brace():
    """23 Dec: a spare "}" after the Cash-left tile printed under the position tiles while a trade was open."""
    import pathlib
    src = pathlib.Path(__file__).resolve().parents[1].joinpath("apex", "static", "app.js").read_text(encoding="utf-8")
    assert "affordable</small></div>`}}" not in src and "affordable</small></div>`}" in src


def test_the_call_a_trade_was_taken_under_is_never_rewritten():
    """23 Dec review: a tab opened after the fill reads the observer's thinner call; it must not replace the first one."""
    import pathlib
    src = pathlib.Path(__file__).resolve().parents[1].joinpath("apex", "static", "insights.js").read_text(encoding="utf-8")
    body = src[src.index("function recordUpdate"):src.index("function recordLine")]
    assert "old.b!==r.b" not in body and "if(!old){ rows[r.id]={d:day,b:r.b,w,v:callVersion}" in body and "else if(old.w!==w){ old.w=w;" in body
