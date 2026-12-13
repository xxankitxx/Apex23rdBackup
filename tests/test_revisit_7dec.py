"""7 Dec 2026: the "premium held up" detector (apex/engine/revisit.py) and its panel wiring."""
import os
import re

import numpy as np

from apex import config, greeks
from apex.engine import revisit as RV

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = np.array([25650.0, 25700.0, 25750.0, 25800.0, 25850.0])
T0 = 1.2 / 365.0


def _day(iv_end=0.115, basis_end=22.0, nb=60):
    """index at 25741, dips 20 points, comes back; implied volatility and the forward's premium may change on the way."""
    S = np.full(nb, 25741.0)
    S[12:24] = 25721.0
    iv = np.full(nb, 0.115)
    basis = np.full(nb, 22.0)
    iv[24:], basis[24:] = iv_end, basis_end
    F = S + basis
    T = T0 - np.arange(nb) / (365.0 * 1440.0)
    ce = np.array([[float(greeks.b76_price(F[m], k, T[m], iv[m], True)) for k in K] for m in range(nb)])
    pe = np.array([[float(greeks.b76_price(F[m], k, T[m], iv[m], False)) for k in K] for m in range(nb)])
    return S, F, T, ce, pe


def _first(fs, side, strike):
    return next(f for f in fs if f["side"] == side and f["strike"] == strike)


def test_only_decay_is_not_an_event():
    S, F, T, ce, pe = _day()
    fs = RV.scan(30, S, F, T, K, ce, pe)
    f = _first(fs, "CE", 25750.0)
    assert f["refs"] >= 1 and abs(f["extra"]) < 0.05 and f["raw"] < 0 and not f["held"]      # cheaper, by decay only
    assert not any(x["held"] for x in fs)


def test_call_dearer_on_the_return_is_found_and_split():
    S, F, T, ce, pe = _day(iv_end=0.125, basis_end=27.0)                # volatility up one point, forward up 5 over the index
    f = _first(RV.scan(30, S, F, T, K, ce, pe), "CE", 25750.0)
    assert f["held"] and f["raw"] > 0 and f["extra"] > RV.MIN_EXTRA and f["exc"] < 0          # it dipped and came back
    assert f["basis"] > 1.5 and f["vol"] > 1.0 and abs(f["basis"] + f["vol"] - f["extra"]) < 1e-9
    assert 3 <= f["beats"] == f["refs"] <= RV.MAX_REFS and f["gap"] >= RV.GAP_MIN


def test_kind_reads_the_other_side():
    S, F, T, ce, pe = _day(basis_end=28.0)                                # forward only: the put gets cheaper
    f = _first(RV.scan(30, S, F, T, K, ce, pe), "CE", 25750.0)
    assert f["held"] and f["kind"] == "lean" and f["other"] < 0
    S, F, T, ce, pe = _day(iv_end=0.14)                                   # volatility only: both dearer
    f = _first(RV.scan(30, S, F, T, K, ce, pe), "CE", 25750.0)
    assert f["held"] and f["kind"] == "both" and f["other"] > 0
    p = _first(RV.scan(30, S, F, T, K, ce, pe), "PE", 25700.0)
    assert p["held"] and p["kind"] == "both"


def test_no_visit_no_finding():
    S, F, T, ce, pe = _day()
    assert RV.scan(8, S, F, T, K, ce, pe) == []                           # nothing 5+ minutes back yet
    S2 = S.copy(); S2[12:24] = 25735.0                                    # never 12 points away in between
    assert RV.scan(30, S2, F, T, K, ce, pe) == []


def test_nothing_looks_ahead():
    rng = np.random.default_rng(7)
    nb = 120
    S = 25741.0 + np.cumsum(rng.normal(0, 4, nb))
    F = S + 20 + rng.normal(0, 1.5, nb)
    T = T0 - np.arange(nb) / (365.0 * 1440.0)
    iv = 0.115 + rng.normal(0, 0.004, nb)
    Ks = np.arange(25500.0, 26001.0, 50.0)
    ce = np.array([[float(greeks.b76_price(F[m], k, T[m], iv[m], True)) for k in Ks] for m in range(nb)])
    pe = np.array([[float(greeks.b76_price(F[m], k, T[m], iv[m], False)) for k in Ks] for m in range(nb)])
    for m in (40, 77, 110):
        a = RV.scan(m, S, F, T, Ks, ce, pe)
        S2, F2, ce2, pe2 = S.copy(), F.copy(), ce.copy(), pe.copy()
        S2[m + 1:], F2[m + 1:], ce2[m + 1:], pe2[m + 1:] = np.nan, np.nan, np.nan, np.nan
        assert a == RV.scan(m, S2, F2, T, Ks, ce2, pe2)


class _L:
    """the few fields of the council's LiveDay that revisit.Live reads"""

    def __init__(self, S, F, ce, pe):
        n = len(S) * 60
        from datetime import datetime
        self.t_open = datetime(2026, 12, 7, 9, 15, tzinfo=config.IST).timestamp()
        self.spot, self.fwd = np.repeat(S, 60), np.repeat(F, 60)
        self.col, c = {}, 0
        self.bid, self.ask = np.zeros((n, 2 * len(K)), np.float32), np.zeros((n, 2 * len(K)), np.float32)
        for j, k in enumerate(K):
            for rr, p in (("CE", ce), ("PE", pe)):
                self.col[(int(k), rr)] = c
                self.bid[:, c], self.ask[:, c] = np.repeat(p[:, j], 60) - 0.1, np.repeat(p[:, j], 60) + 0.1
                c += 1
        self.i = -1


def test_live_feed_makes_one_event_and_follows_it():
    S, F, T, ce, pe = _day(iv_end=0.125, basis_end=27.0)
    L = _L(S, F, ce, pe)
    rv = RV.Live("2026-12-07", "2026-12-08", {"days": 33})
    for m in range(40):
        L.i = m * 60 + 59
        rv.minute(m, L)
    assert rv.err is None
    v = rv.view()
    ev = [e for e in v["events"] if e["side"] == "CE"]
    assert len(ev) == 1 and ev[0]["mins"] >= 10 and ev[0]["active"] and ev[0]["cur"]["extra"] > RV.MIN_EXTRA
    assert ev[0]["start"] == RV.hhmm(24) and ev[0]["why"] and v["record"]["days"] == 33 and v["n_active"] >= 1
    assert rv.minute(39, L) == []                                         # a minute is read once


def test_panel_is_wired_at_the_top():
    from apex import gateway
    assert gateway._LIVE_RE.match("premium_hold.json") and gateway._LIVE_RE.match("premium_hold_8790.json")
    html = open(os.path.join(ROOT, "apex", "static", "index.html"), encoding="utf-8").read()
    assert 0 < html.index('id="phold"') < html.index('id="posband"')      # the first panel in main
    css = open(os.path.join(ROOT, "apex", "static", "style.css"), encoding="utf-8").read()
    for block in re.findall(r"grid-template-areas:\s*((?:\"[^\"]*\"\s*)+)", css):
        if '"pos' in block:
            rows = re.findall(r'"([^"]*)"', block)
            # 10 Dec (owner): "the premium dear panel should go below WHO AGREES WITH THE TRADE": third row now
            # 13 Dec (owner: "Yes, move it up"): the trade card sits directly under the band, the rest keep their order
            assert [r.split()[0] for r in rows[:4]] == ["pos", "tcard", "agree", "phold"], rows[:4]
    js = open(os.path.join(ROOT, "apex", "static", "panels.js"), encoding="utf-8").read()
    assert 'get("premium_hold"' in js and "renderHold" in js
    eng = open(os.path.join(ROOT, "apex", "engine_main.py"), encoding="utf-8").read()
    assert "self._revisit_feed(now_s, L, ip.live)" in eng and "def _revisit_feed" in eng


def test_put_call_ratio_beside_the_event():
    """owner, 7 Dec: puts' open interest rising AND calls' falling supports a call and is against a put"""
    S, F, T, ce, pe = _day(iv_end=0.125, basis_end=27.0, nb=70)
    L = _L(S, F, ce, pe)
    L.oi = np.zeros_like(L.bid)
    for (k, rr), c in L.col.items():
        base = 1_000_000.0
        L.oi[:, c] = base * (1.0 + (0.004 if rr == "PE" else -0.002) * np.arange(len(L.oi)) / 60.0)     # puts grow, calls shrink
    rv = RV.Live("2026-12-07", "2026-12-08")
    for m in range(29):
        L.i = m * 60 + 59
        rv.minute(m, L)
    assert rv.pcr(28) is None                                             # 30 minutes of open interest not held yet
    for m in range(29, 60):
        L.i = m * 60 + 59
        rv.minute(m, L)
    p = rv.pcr(59)
    assert p and p["pcr"] > 1.0 and p["d30"] > 0 and p["d15"] > 0
    ev = {e["side"]: e for e in rv.view()["events"]}
    assert ev["CE"]["cur"]["oi"] == "supports" and ev["CE"]["cur"]["pcr"] > 1.0
    assert ev["CE"]["cur"]["pe15"] > 0 > ev["CE"]["cur"]["ce15"]
    L.oi[:] = 1_000_000.0                                                 # puts growing alone is not support: mixed
    for (k, rr), c in L.col.items():
        if rr == "PE":
            L.oi[:, c] = 1_000_000.0 * (1.0 + 0.004 * np.arange(len(L.oi)) / 60.0)
    r2 = RV.Live("2026-12-07", "2026-12-08")
    for m in range(60):
        L.i = m * 60 + 59
        r2.minute(m, L)
    e2 = {e["side"]: e for e in r2.view()["events"]}
    assert e2["CE"]["cur"]["oi"] == "mixed"
    if "PE" in ev and ev["PE"]["cur"].get("oi"):
        assert ev["PE"]["cur"]["oi"] == "against"


def test_sat_still_is_found_as_its_own_kind():
    """owner, 7 Dec: a market that just sat there counts too. Index flat, call premium growing: a "sat" event, never a
    came-back one; inside 6 points it is marked tight; nothing looks ahead (sit() uses minutes <= m only)."""
    nb = 40
    S = np.full(nb, 25741.0) + np.where(np.arange(nb) % 2, 1.5, -1.5)          # never 12 points from anywhere
    assert RV.sit(S, 20) is not None and RV.visits(S, 20) == []
    m0, rng = RV.sit(S, 30)
    assert 30 - m0 >= RV.GAP_MIN and rng < RV.TIGHT
    S2 = S.copy(); S2[22] += 20.0                                              # a 20-point move in between: no longer a sit across it
    r = RV.sit(S2, 30)
    assert r is None or r[0] > 22
    assert RV.sit(S, 20) == RV.sit(np.concatenate([S[:21], np.full(5, 99999.0)]), 20)     # later minutes change nothing
    T = np.array([(1.0 * 86400 - 60 * m) / RV.YEAR_S for m in range(nb)])
    F = S + 20.0 + 0.4 * np.arange(nb)                                         # the forward creeps up over a still index
    K = np.zeros(8); K[:4] = [25700, 25750, 25800, 25650]
    ce, pe = np.full((nb, 8), np.nan), np.full((nb, 8), np.nan)
    from apex import greeks
    for m in range(nb):
        for j in range(4):
            ce[m, j] = greeks.b76_price(F[m], K[j], T[m], 0.11 + 0.0006 * m, True)
            pe[m, j] = greeks.b76_price(F[m], K[j], T[m], 0.11 + 0.0006 * m, False)
    fs = RV.scan_sat(30, S, F, T, K, ce, pe, np.full((nb, 8), 0.1), np.full((nb, 8), 0.1))
    c = [f for f in fs if f["side"] == "CE" and f["held"]]
    assert c and all(f["mode"] == "sat" and f["tight"] and f["extra"] > 1.5 for f in c)
    assert RV.scan(30, S, F, T, K, ce, pe) == []                               # the came-back rule does not see it


def test_event_carries_checked_chances_only_when_a_model_exists(tmp_path):
    """7 Dec: each event shows the chance of +5 % / +10 % first (apex/engine/revprob.py); with no model file, nothing."""
    import json
    from apex.engine import revprob as RP
    S, F, T, ce, pe = _day(iv_end=0.125, basis_end=27.0, nb=70)
    z = [0.0] * len(RP.FEATS); coef = [0.0] + [1.0 if k == "l_rv" else 0.0 for k in RP.FEATS]
    t = dict(mean=z, sd=[1.0] * len(RP.FEATS), coef=coef, boot=[coef, coef], p_min=0.05, p_max=0.95,
             reliability=[dict(lo=0.0, hi=1.0, n=900, said=0.4, happened=0.4, ev_n=90, ev_happened=0.41)])
    p = str(tmp_path / "m.json")
    json.dump({"ok": True, "feats": list(RP.FEATS), "days": 33, "from": "a", "to": "b", "targets": {k: t for k in RP.TARGETS}}, open(p, "w"))
    for model in (None, RP.Model.load(p)):
        L = _L(S, F, ce, pe)
        rv = RV.Live("2026-12-07", "2026-12-08", prob=model)
        for m in range(60):
            L.i = m * 60 + 59
            rv.minute(m, L)
        v = rv.view()
        assert v["events"] and rv.err is None
        e = v["events"][0]
        if model is None:
            assert "prob" not in e["cur"] and e["prob_start"] is None and v["prob_model"] is None
        else:
            pr = e["cur"]["prob"]
            assert set(pr) == set(RP.TARGETS) and v["prob_model"]["days"] == 33 and e["prob_start"]
            for k in RP.TARGETS:
                assert 0 < pr[k]["lo"] <= pr[k]["p"] <= pr[k]["hi"] < 100 and pr[k]["rel"]["n"] == 900
            assert pr["win10"]["p"] + pr["lose10"]["p"] <= 100.0 + 1e-6
            json.dumps(v)                                                        # the dashboard file can be written
