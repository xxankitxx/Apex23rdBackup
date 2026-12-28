"""Dashboard layout and the Forecast Lab panel's contract (12 Nov, trade-first page).

Static checks on apex/static: while a trade is open the commentary sits directly under the position band, then the
held card and the glance row, then the Forecast Lab, in every width's grid; the Lab no longer uses the trigger's amber;
the containers the Lab code draws into exist. Then the page's Lab code is run under node over payloads built from real
Lab output (tests/js/lab_payload_contract_test.js). Reads only apex/static and tests/fixtures; writes to tmp_path.
"""
import os
import re
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "apex", "static")


def _read(name):
    with open(os.path.join(STATIC, name), encoding="utf-8") as f:
        s = f.read()
    return re.sub(r"/\*.*?\*/", "", s, flags=re.S) if name.endswith(".css") else s


def _order(html, *ids):
    at = [html.index(f'id="{i}"') for i in ids]
    assert at == sorted(at), ids


def test_the_card_comes_first_then_the_same_order_in_every_state():
    """25 Dec (docs/188): replaces the grid templates of 12 Nov to 23 Dec. The live card leads; the commentary, the
    held card, the forecast and every other panel sit in closed folds, so a purchase or a sale moves nothing."""
    html, css = _read("index.html"), _read("style.css")
    _order(html, "liveCard", "liveTiles", "liveSmall", "sessionTrades", "lights", "oneRemark", "liveAccounts", "folds",
           "posband", "voicecard", "tcard", "agree", "heldcard", "marketEvidence", "swatch", "phold", "cmt", "futline", "labglance", "fcsec")
    assert "cmt-on" not in css and "pos pos" not in css


def test_glance_and_held_rows_keep_their_heights_and_never_cut_text():
    """23 Dec (docs/187 item 1, owner: "some panels do not show their full text"): the two rows keep their usual
    64 and 96 px, as a floor. A line that does not fit makes the row taller; it is no longer cut off."""
    css = _read("style.css")
    wide = re.split(r"@media \(max-width: 820px\) \{\s*\.lab-glance", css)[0]     # the phone rule scrolls sideways by design
    glance = " ".join(re.findall(r"(?:^|\})\s*\.lab-glance\s*\{([^}]*)\}", wide))
    held = re.search(r"body\.holding \.heldcard:not\(\[hidden\]\)\s*\{([^}]*)\}", css).group(1)
    assert re.search(r"min-height:\s*64px", glance) and "overflow" not in glance
    assert re.search(r"min-height:\s*96px", held)
    assert not re.search(r"(?<!-)height:", glance) and not re.search(r"(?<!-)height:", held)
    assert "overflow" not in " ".join(re.findall(r"(?:^|\})\s*\.heldcard\s*\{([^}]*)\}", css))
    assert re.search(r"\.lab-whatif\s*\{[^}]*min-height:", css)


def test_text_only_panels_sit_low():
    """23 Dec (docs/187 item 3), kept on 25 Dec: the wall of text (indicator breaches) comes after the forecast and the chart."""
    html = _read("index.html")
    _order(html, "sessionTrades", "futline", "fcsec", "indc", "indb", "shadow")


def test_lab_does_not_use_the_trigger_amber():
    css = _read("style.css")
    for m in re.finditer(r"([^{}]*)\{([^{}]*)\}", css):
        sel, body = m.group(1), m.group(2)
        if (".lab-" in sel or ".forecast" in sel or "#lab" in sel or "#fcsec" in sel) and "beacon" in body:
            pytest.fail(f"the Lab still uses the beacon amber: {sel.strip()} {{{body.strip()}}}")


def test_stale_lab_is_not_greyed():
    """25 Dec (owner: "many panels still remain greyed out"): a stopped forecaster says so in words; no figure is faded."""
    css = _read("style.css")
    assert "lab-stale" not in css and "grayscale(" not in css


def test_index_has_the_lab_containers():
    html = _read("index.html")
    for i in ("heldcard", "labglance", "labdetail", "labfut", "labopt", "labnext", "labwhatif", "labdecay", "labscore",
              "labsay", "labstrip", "labhint", "fcsec", "cmt", "posband"):
        assert f'id="{i}"' in html, i
    det = html[html.index('id="labdetail"'):html.index("</details>", html.index('id="labdetail"'))]
    for i in ("labfut", "labopt", "labnext", "labwhatif", "labdecay", "labscore"):
        assert f'id="{i}"' in det, f"{i} should be inside the collapsible detail"
    assert 'id="labsay"' not in det
    # 22 Dec: held.js and twins.css are required files (run_apex.DASHBOARD_ASSETS); a failed load is no longer hidden
    assert 'src="/static/held.js"' in html and 'onerror="this.remove()"' not in html
    assert 'href="/static/twins.css"' in html


def test_static_files_keep_crlf():
    for name in ("app.js", "index.html"):
        with open(os.path.join(STATIC, name), "rb") as f:
            b = f.read()
        assert b.count(b"\n") == b.count(b"\r\n"), name


def test_fmt_caches_its_formatter():
    js = _read("app.js")
    line = next(x for x in js.splitlines() if x.startswith("const fmt = "))
    assert "toLocaleString" not in line and "NF(d)" in line
    assert "setInterval(labPoll" not in js


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_lab_payload_contract(tmp_path):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tests", "fixtures", "forecast_lab", "make_payloads.py"),
                        str(tmp_path)], cwd=ROOT, env=env, capture_output=True, text=True, timeout=110)
    assert r.returncode == 0, r.stdout + r.stderr
    r = subprocess.run(["node", os.path.join(ROOT, "tests", "js", "lab_payload_contract_test.js"),
                        os.path.join(STATIC, "app.js"), str(tmp_path)], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", timeout=110)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "lab payload contract checks passed" in r.stdout


# ── 23 Dec, second round ─────────────────────────────────────────────────────────────────────────────────────────
def test_side_watch_does_not_restyle_the_straddle_chart():
    """Both panels have a `.sw-top`. The side watch's grid must name its own panel, or it squeezes the straddle chart."""
    css = _read("style.css")
    rules = [m.group(1).strip().split("\n")[-1] for m in re.finditer(r"([^{}]*)\{([^{}]*)\}", css)
             if "auto-fit, minmax(200px, 1fr)" in m.group(2) and "sw-top" in m.group(1)]
    assert rules == [".swatch .sw-top"], rules


def test_no_page_wide_has_rule():
    """`body:has(...)` is checked again on every change anywhere on the page (measured at 60 to 80 ms a second)."""
    css = _read("style.css")
    assert not re.search(r"(?:body|html|main)[^\s,{>+~]*:has\(", css)
    assert re.search(r"\.jumps a\[hidden\]\s*\{\s*display:\s*none", css) and '.jumps a[aria-current="location"]' in css


def test_titles_and_books_are_not_cut_off():
    css = _read("style.css")
    assert re.search(r"\.id-card \.id-t span:first-child\s*\{\s*white-space:\s*normal", css)
    for sel in (r"\.ic-cat \.nm", r"\.ib-row \.nm"):
        assert "ellipsis" not in re.search(sel + r"\s*\{([^}]*)\}", css).group(1)
    books = re.search(r"#books\s*\{([^}]*)\}", css).group(1)
    assert "max-height" in books and re.search(r"overflow-y:\s*auto", books)     # 170 books: it scrolls, nothing is hidden
    assert re.search(r"#books \.book\.champ\s*\{\s*order:\s*-1", css)


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_glance_first_panels():
    r = subprocess.run(["node", os.path.join(ROOT, "tests", "ui188_glance.cjs")], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", timeout=110, stdin=subprocess.DEVNULL)
    assert r.returncode == 0, r.stdout + r.stderr

def test_entry_label_and_forecast_headings():
    """23 Dec, seen on a held simulated trade: ENTRY printed over STOP, and the forecast record's last column was cut."""
    from pathlib import Path
    css = (Path(__file__).resolve().parents[1] / "apex" / "static" / "style.css").read_text(encoding="utf-8")
    assert ".rail-lab .m { left: 33.33%;" in css
    assert ".lab-scroll .lab-t th { white-space: normal; }" in css
