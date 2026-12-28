"""Agent 03, 25 Dec. Tests of the two patches on COPIES of the page's in-trade count (nothing in apex/ is imported from the copies).
Run from the project folder:  APEX_PORT=8903 py -3.13 -m pytest -q -p no:cacheprovider research/ui30/doc195/03_work/patch/test_pair_count.py
a = the file as it was, b = pair_count_from_30s.patch, c = too_few_to_count.patch (use one of the two, never both)."""
import copy, importlib.util, itertools, subprocess, sys
from pathlib import Path
import pytest
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[4]))
import apex.engine                                                      # the package, for the relative import of config

DAY = "2026-12-28"
BOOKS = ("apex_edge", "spot_orb45")


def module(x):
    spec = importlib.util.spec_from_file_location(f"apex.engine.summit_odds_{x}", HERE / x / "apex/engine/summit_odds.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


A, B, C = (module(x) for x in "abc")


def ask(m, src, held, bid, *, day=DAY, quote=True, age=0.0, blackout=False, expiry="2026-12-29", **k):
    pos = {"src": src, "t_in": 1000.0, "key": "K", "entry_ask": 100.0, "expiry": expiry}
    return m.chance(day, pos, {"key": "K", "bid": bid, "ask": bid + .1, "age": age} if quote else None, 1000.0 + held, blackout=blackout, **k)


HELD = (0, 5, 15, 29, 29.9, 30, 31, 45, 59, 59.9, 60, 61, 90, 120, 300, 900, 1799, 1800, 1801, 4000)
BIDS = (85, 90, 95, 97, 99, 99.6, 100, 101, 103, 106, 110, 116, 125)


def test_guard_alone_changes_nothing_on_the_page_today():
    n = 0
    for src, h, b, e in itertools.product(BOOKS, HELD, BIDS, ("2026-12-29", DAY)):
        assert ask(A, src, h, b, expiry=e) == ask(C, src, h, b, expiry=e); n += 1
    assert n == 1040


def test_start_at_30_changes_only_seconds_30_to_59_of_the_live_pair():
    changed = 0
    for src, h, b, e in itertools.product(BOOKS, HELD, BIDS, ("2026-12-29", DAY)):
        old, new = ask(A, src, h, b, expiry=e), ask(B, src, h, b, expiry=e)
        if 30 <= h < 60:
            assert old["source"] == "entry reference" and new["source"] == "held estimate"
            assert new["p"] == new["band"]["happened"] and new["band"]["n"] >= 25
            assert {k: new[k] for k in ("p", "band", "model_p")} == {k: ask(A, src, 60, b, expiry=e)[k] for k in ("p", "band", "model_p")}
            changed += 1
        else:
            assert old == new
    assert changed == 2 * 5 * len(BIDS) * 2


def test_the_old_account_and_the_day_before_the_pair_are_untouched():
    for m in (B, C):
        for src, h, b in itertools.product(BOOKS + ("ts_c20_9y", "noise_brk"), HELD, BIDS):
            assert ask(A, src, h, b, day="2026-12-23") == ask(m, src, h, b, day="2026-12-23")
            assert ask(A, src, h, b, pair=False) == ask(m, src, h, b, pair=False)


def test_no_fresh_quote_a_pause_or_another_book_gives_no_number():
    for m in (B, C):
        assert ask(m, "apex_edge", 45 if m is B else 75, 97, quote=False)["p"] is None
        assert ask(m, "apex_edge", 45 if m is B else 75, 97, age=6)["p"] is None
        assert ask(m, "apex_edge", 45, 97, blackout=True)["p"] is None
        assert ask(m, "noise_brk", 45, 97)["p"] is None


@pytest.mark.parametrize("n,days,shown", [(24, 28, False), (25, 14, False), (25, 15, True), (6, 6, False)])
def test_a_thin_count_is_not_shown(monkeypatch, n, days, shown):
    own = copy.deepcopy(A.load_pair())
    for b in own["bands"]:
        b.update(n=n, days=days)
    for m in (B, C):
        monkeypatch.setattr(m, "load_pair", lambda: own)
        r = ask(m, "apex_edge", 75, 97)
        assert (r["p"] is not None) is shown
        if not shown:
            assert r["source"] == "unavailable" and r["p_show"] is None and r["reason"] == f"Only {n} past trades like this, too few to count"
            assert r["band"] is None and r["book_n"] == own["books"]["apex_edge"]["n"]          # the dial can still show the book's own record


def test_every_count_shown_today_passes_the_rule():
    own = A.load_pair()
    assert min(b["n"] for b in own["bands"]) >= 25 and min(b["days"] for b in own["bands"]) >= 15
    assert min(b["n"] for b in own["books"].values()) >= 25


def test_patches_apply_to_the_file_they_were_cut_from(tmp_path):
    import shutil
    for x, name in (("b", "pair_count_from_30s.patch"), ("c", "too_few_to_count.patch")):
        to = tmp_path / x; shutil.copytree(HERE / "a", to)
        r = subprocess.run(["patch", "--binary", "-p1", "-i", str(HERE.parent / name)], cwd=to, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
        for f in ("apex/engine/summit_odds.py", "apex/static/app.js"):
            assert (to / f).read_bytes() == (HERE / x / f).read_bytes()
