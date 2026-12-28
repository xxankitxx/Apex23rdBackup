"""Proposed tests/test_book_names.py. Every running book and account has a complete, unique, short enough name."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, "D:/ApexOptions"]
os.environ.setdefault("APEX_SUMMIT_LIVE", "entry_plan_pressure")      # the live launcher's books, trial accounts included
import book_names_table as B
from apex import config
from apex.engine import conductor


def test_every_running_book_has_a_name():
    assert set(config.VARIANTS) | {"RAW"} == set(B.BOOKS)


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


def test_kind_agrees_with_the_engine():
    for c, r in B.BOOKS.items():
        assert (r["kind"] == "account") == bool((config.VARIANTS.get(c) or {}).get("conductor")), c


def test_live_books_and_panel_accounts_are_named():
    for c in tuple(conductor.summit_books("2026-12-23")) + tuple(config.PAIR_BOOKS) + tuple(config.PAIR_PANEL):
        assert B.name(c) != c


def test_json_is_the_table():
    assert json.load(open(os.path.join(HERE, "book_names.json"), encoding="utf8")) == B.BOOKS
