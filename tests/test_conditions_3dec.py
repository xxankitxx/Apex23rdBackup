"""3 Dec: market conditions for the held trade (apex/engine/conditions.py). Display only."""
import json
from types import SimpleNamespace

import numpy as np

from apex.engine import conditions as CN

N = 3000


def _day(nifty=0.0, hw=0.0, bank=0.0):
    """a flat day whose last 5 minutes move by the given Nifty points (forward, heavyweights, Bank Nifty)"""
    ramp = np.zeros(N); ramp[N - 301:] = np.linspace(0.0, 1.0, 301)
    fwd = 25000.0 + nifty * ramp
    hwl = np.log(np.full((N, 3), 1000.0)) + (hw / 25000.0) * ramp[:, None]
    bnf = 59000.0 * np.exp((bank / 25000.0) * ramp)
    return SimpleNamespace(fwd=fwd, hwl=hwl.astype(np.float64), hww=np.array([0.5, 0.3, 0.2]), bnf=bnf)


def test_everything_falling_is_against_a_call_and_for_a_put():
    L = _day(nifty=-30.0, hw=-20.0, bank=-20.0)
    c, p = CN.read(N - 1, L, "CE"), CN.read(N - 1, L, "PE")
    assert c["state"] == "AGAINST" and c["score"] == -5
    assert p["state"] == "FAVOUR" and p["score"] == 5
    assert [r["key"] for r in c["readings"]] == ["hw", "breadth", "bank", "nifty", "avg"]


def test_a_quiet_market_is_mixed():
    r = CN.read(N - 1, _day(), "CE")
    assert r["state"] == "MIXED" and r["score"] == 0


def test_two_readings_are_not_enough():
    r = CN.read(N - 1, _day(bank=-20.0), "CE")           # Bank Nifty alone
    assert r["state"] == "MIXED" and r["score"] == -1


def test_missing_peers_never_raise_and_read_neither():
    L = SimpleNamespace(fwd=_day(nifty=-30.0).fwd, hwl=None, hww=None, bnf=None)
    r = CN.read(N - 1, L, "CE")
    assert {x["key"]: x["dir"] for x in r["readings"]}["hw"] == 0 and r["state"] == "MIXED"
    assert CN.read(N - 1, L, "XX") is None
    assert CN.read(5, SimpleNamespace(fwd=np.full(10, np.nan)), "CE") is None


def test_reads_only_rows_up_to_i():
    L = _day(nifty=-30.0, hw=-20.0, bank=-20.0)
    a = CN.read(N - 400, L, "CE")
    L.fwd[N - 399:] = 99999.0; L.bnf[N - 399:] = 1.0; L.hwl[N - 399:] = 0.0
    assert CN.read(N - 400, L, "CE") == a


def test_record_needs_twenty_trades(tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({"n_days": 31, "to": "2026-12-03", "all_lost_pct": 53,
                             "states": {"AGAINST": {"n": 71, "lost": 39, "after": 447.3, "fell": 38},
                                        "FAVOUR": {"n": 12, "lost": 5, "after": 10.0, "fell": 6}}}))
    rec = CN.load(str(p))
    r = CN.record("AGAINST", rec)
    assert r == {"n": 71, "lost_pct": 55, "after": 6.3, "fell_pct": 54, "all_lost_pct": 53, "days": 31, "to": "2026-12-03"}
    assert CN.record("FAVOUR", rec) is None and CN.record("MIXED", rec) is None
