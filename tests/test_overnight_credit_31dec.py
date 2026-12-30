"""31 Dec 2026: the overnight rule of docs/248, followed on paper (research/conductor/overnight_credit.py)."""
import json, math, os, sys
import numpy as np, pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "research", "conductor"))
import overnight_credit as O

K = np.arange(25000, 26001, 50.)
E = "2027-01-05"


def tape(folder, day, path, expiry=E, w=.012, drop=(), dead_from=None):
    """a recording: the index goes through `path` {minute: level}; options priced from it"""
    m = np.interp(np.arange(376), list(path), list(path.values())); n = 22501; mid = np.full((376, len(K), 2), np.nan)
    N = lambda x: .5 * (1 + math.erf(x / math.sqrt(2)))
    for i, F in enumerate(m):
        for j, k in enumerate(K):
            d = math.log(F / k) / w + w / 2; c = F * N(d) - k * N(d - w); mid[i, j] = c, c - F + k
    s = np.minimum(np.arange(n) // 60, 375); p = np.maximum(mid[s], .1).astype("f4")
    for k in drop: p[:, K == k] = np.nan
    if dead_from is not None: p[dead_from * 60:] = np.nan
    np.savez(folder / f"opt_{day}.npz", K=K, expiry=expiry, t_open=0., bid=p - .05, ask=p + .05, ltp=p)


@pytest.fixture
def box(tmp_path):
    src = tmp_path / "src"; src.mkdir()
    return src, str(tmp_path / "out" / "overnight_credit.json")


def test_sells_behind_the_move_and_holds_to_expiry(box):
    src, out = box
    tape(src, "2026-12-31", {0: 25500, 45: 25580, 375: 25600}); d = O.run(None, out, str(src))
    t = d["open"]
    assert t["side"] == "up" and t["legs"] == [[-1, 25550., "PE"], [1, 25450., "PE"]] and d["trades"] == 0
    assert t["premium"] == pytest.approx((t["paid"][0] - t["paid"][1]) * 130)
    tape(src, "2027-01-01", {0: 25600, 375: 25650}); tape(src, "2027-01-04", {0: 25650, 375: 25700}); tape(src, E, {0: 25700, 375: 25700}, w=.0005)
    d = O.run(None, out, str(src)); t = d["settled"][0]
    assert (d["trades"], d["lost"], d["won"], d["open"]) == (1, 0, 1, None) and (t["exit_day"], t["exit_time"], t["why"]) == (E, "15:20", "held to expiry")
    assert 0 < t["result"] < t["premium"] and t["opposite"]["result"] < 0 and not d["no_trade"]
    assert "0 lost, 1 won" in open(out[:-5] + ".md", encoding="utf-8").read()


def test_a_falling_day_sells_calls(box):
    src, out = box; tape(src, "2026-12-31", {0: 25500, 45: 25420, 375: 25400})
    assert O.run(None, out, str(src))["open"]["legs"] == [[-1, 25450., "CE"], [1, 25550., "CE"]]


def test_the_stop_is_not_watched_on_the_first_day_and_is_carried_out_at_the_next_mark(box):
    src, out = box
    tape(src, "2026-12-31", {0: 25500, 45: 25580, 200: 25100, 375: 25100}, w=.004)
    d = O.run(None, out, str(src)); assert d["open"] and d["open"]["marks"][-1][2] < -d["open"]["premium"]
    tape(src, "2027-01-01", {0: 25100, 375: 25100}, w=.004); d = O.run(None, out, str(src)); t = d["closed_waiting"][0]
    assert (t["exit_day"], t["exit_time"], t["why"]) == ("2027-01-01", "09:25", "loss reached the premium") and d["lost"] == 1
    assert d["verdict"] == "counting: 0 of 40 trades" and not d["settled"]                  # the opposite side still runs
    tape(src, "2027-01-04", {0: 25100, 375: 25100}, w=.004); tape(src, E, {0: 25100, 375: 25100}, w=.0005)
    d = O.run(None, out, str(src)); assert d["settled"][0]["result"] == t["result"] and not d["closed_waiting"]


def test_a_settled_trade_is_never_worked_out_again_and_a_second_run_changes_nothing(box):
    src, out = box
    for x, p in (("2026-12-31", {0: 25500, 45: 25580, 375: 25600}), ("2027-01-01", {0: 25600}), ("2027-01-04", {0: 25600}), (E, {0: 25700})): tape(src, x, p)
    a = O.run(None, out, str(src)); assert O.run(None, out, str(src)) == a
    tape(src, E, {0: 25000}); (src / "opt_2026-12-31.npz").unlink(); assert O.run(None, out, str(src))["settled"] == a["settled"]


def test_a_missing_expiry_day_is_listed_not_invented(box):
    src, out = box; tape(src, "2026-12-31", {0: 25500, 45: 25580, 375: 25600}); tape(src, "2027-01-06", {0: 25600, 45: 25650, 375: 25600}, expiry="2027-01-12")
    d = O.run(None, out, str(src)); assert d["trades"] == 0 and len(d["not_settled"]) == 1 and d["open"]["day"] == "2027-01-06"
    assert d["sessions_without_recording"] == ["2027-01-01", "2027-01-04", "2027-01-05"]


def test_no_trade_on_dead_prices_and_a_strike_no_longer_recorded_is_rebuilt(box):
    src, out = box; tape(src, "2026-12-31", {0: 25500, 45: 25580}, dead_from=20); d = O.run(None, out, str(src))
    assert d["open"] is None and d["no_trade"] == {"2026-12-31": "no live price for a leg at 10:00"}
    tape(src, "2026-12-31", {0: 25500, 45: 25580, 375: 25600}); a = O.run(None, out, str(src))["open"]
    tape(src, "2027-01-01", {0: 25600}); full = O.run(None, out, str(src))["open"]["marks"][-1][2]
    tape(src, "2027-01-01", {0: 25600}, drop=(25450.,)); assert O.run(None, out, str(src))["open"]["marks"][-1][2] == pytest.approx(full, abs=250) and a


def test_the_pass_mark(box):
    T = lambda r, o=0.: [dict(result=x, opposite=dict(result=o)) for x in r]
    assert O.verdict(T([1000.] * 39))[0] == "counting: 39 of 40 trades"
    assert O.verdict(T([1000.] * 25 + [-1000.] * 15))[0] == "PASS"
    assert O.verdict(T([1000.] * 25 + [-1000.] * 15, 500.))[0].startswith("FAIL")            # the opposite side made more
    assert O.verdict(T([-100.] * 19 + [10.] * 20 + [9000.]))[0].startswith("FAIL")           # one trade carries it
    assert O.verdict(T([5000.] * 20 + [-1000.] * 20))[0].startswith("FAIL")                  # half lost
    assert O.verdict(T([-5000.] * 10))[0].startswith("DROP")


def test_a_damaged_record_is_left_alone(box):
    src, out = box; tape(src, "2026-12-31", {0: 25500, 45: 25580}); os.makedirs(os.path.dirname(out)); open(out, "w").write("{broken")
    with pytest.raises(ValueError): O.run(None, out, str(src))
    assert open(out).read() == "{broken"


def test_it_runs_after_the_option_extract_and_the_page_line_reads_it(box):
    sys.path.insert(0, os.path.join(ROOT, "research")); import nightly_all as NA
    n = [s[0] for s in NA.STEPS]; assert n.index("opt_extract") < n.index("overnight_credit")
    from apex import gateway
    src, out = box; assert gateway.overnight_summary(out) is None
    tape(src, "2026-12-31", {0: 25500, 45: 25580}); O.run(None, out, str(src)); x = gateway.overnight_summary(out)
    assert x["trades"] == 0 and x["need"] == 40 and x["open"]["expiry"] == E and isinstance(x["open"]["worth_rs"], float)


def test_the_tested_trades_come_out_the_same(tmp_path):
    """docs/248: the 11 trades on recorded bid and ask"""
    if not all(os.path.exists(os.path.join(O.SRC, f"opt_{d}.npz")) for d in ("2026-10-21", "2026-12-29")): pytest.skip("recordings not on this machine")
    d = O.run("2026-12-29", str(tmp_path / "x.json"), start="2026-10-21")
    assert [round(t["result"]) for t in d["settled"]] == [4768, 5012, 5474, 3613, -5329, 5388, -6312, -5614, -494, 5067, -5572]
