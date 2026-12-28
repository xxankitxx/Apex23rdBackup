"""Every running book and account has a complete, unique, short enough name."""
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

os.environ.setdefault("APEX_PORT", "8842")
from apex import book_names as B
from apex import config
from apex.engine import conductor


@pytest.fixture(scope="module")
def live_books():
    """The books of the live launcher: some accounts exist only under its switch, so its own settings are read afresh."""
    code = ("import json; from apex import config; "
            "print(json.dumps({c: bool((v or {}).get('conductor')) for c, v in config.VARIANTS.items()}))")
    env = dict(os.environ, APEX_SUMMIT_LIVE="entry_plan_pressure")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r = subprocess.run([sys.executable, "-c", code], cwd=root, env=env, capture_output=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout.splitlines()[-1])


def test_every_running_book_has_a_name(live_books):
    assert set(live_books) | {"RAW"} == set(B.BOOKS)
    assert set(config.VARIANTS) <= set(B.BOOKS)


def test_names_are_unique_and_fit():
    for form, top in (("name", 45), ("short", 16)):
        seen = {}
        for c, r in B.BOOKS.items():
            assert 0 < len(r[form]) <= top, (c, form, len(r[form]), r[form])
            assert r[form].lower() not in seen, (c, seen.get(r[form].lower()))
            seen[r[form].lower()] = c


def test_no_code_words_in_names():
    for c, r in B.BOOKS.items():
        for form in ("name", "short", "what"):
            assert not re.search(r"_|c20|t28|dc12|pb45|\borb|IV\b|OI\b|VWAP|DTE", r[form]), (c, r[form])


def test_kind_agrees_with_the_engine(live_books):
    for c, is_account in live_books.items():
        assert (B.BOOKS[c]["kind"] == "account") == is_account, c


def test_live_books_and_panel_accounts_are_named():
    for c in tuple(conductor.summit_books("2026-12-23")) + tuple(config.PAIR_BOOKS) + tuple(config.PAIR_PANEL):
        assert B.name(c) != c


def test_unknown_missing_and_sentences():
    assert B.name("not_a_book") == "not_a_book" and B.what("not_a_book") == ""
    assert B.name(None) == B.name("") == B.short(None) == "book not recorded"
    assert B.text("sold by apex_edge.") == "sold by Pullback after a strong Nifty move."
    assert B.text("m2.0_s0.5, then x") == B.name("m2.0_s0.5") + ", then x"
    assert B.text(None) == ""


def test_page_file_is_the_table():
    with open(B.JS_FILE, encoding="utf-8", newline="") as f:
        assert f.read() == B.js(), "run: py -3.13 -m apex.book_names"


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_page_answers_as_python_does():
    asks = ["apex_edge", "m2.0_s0.5", "nobody", "", None]
    lines = ["bought by spot_orb45.", "m2.0_s0.5 and t28_fill, not x_y", None]
    js = ("require(process.argv[1]);const [a,l]=JSON.parse(process.argv[2]);const B=globalThis.ApexBooks;"
          "console.log(JSON.stringify([a.map(B.name),a.map(B.short),a.map(B.what),l.map(B.text),B.table]))")
    r = subprocess.run(["node", "-e", js, B.JS_FILE, json.dumps([asks, lines])], capture_output=True, encoding="utf-8", timeout=30)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == [[B.name(c) for c in asks], [B.short(c) for c in asks], [B.what(c) for c in asks],
                                    [B.text(s) for s in lines], B.BOOKS]
