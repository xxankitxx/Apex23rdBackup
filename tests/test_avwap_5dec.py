"""5 Dec: the five-day AVWAP reading (apex/engine/avwap.py), its live minute bars and the shadow account's rule."""
import json
import math

import numpy as np

from apex.engine import avwap as AV, conductor as cond


def _flat(day, px, vol=1000.0, n=AV.NBAR):
    c = np.full(n, float(px))
    return (day, c + 1.0, c - 1.0, c.copy(), np.full(n, vol))


def _prior():
    return [_flat(f"2026-11-{d:02d}", 25000.0 + 10 * k) for k, d in enumerate((23, 25, 26, 27, 30))]


def test_levels_read_only_bars_before_the_minute_and_anchor_at_the_extremes():
    pr = _prior()
    pr[1] = (pr[1][0], pr[1][1].copy(), pr[1][2].copy(), pr[1][3], pr[1][4])
    pr[1][1][100] = 25500.0                                    # the same-contract high: 25 Nov, minute 100
    pr[3][2][50] = 24700.0                                     # the five-day low: 27 Nov, minute 50
    td = _flat("2026-12-01", 25100.0)
    td[1][200] = 99999.0                                       # a later bar of today must not be read at minute 150
    lv = AV.levels(pr, td, 150)
    assert lv["hi_at"] == ("2026-11-25", 100) and lv["lo_at"] == ("2026-11-27", 50)
    assert lv["px"] == 25100.0 and lv["n_prior"] == 4 and lv["last_prior"] == "2026-11-30"
    assert 25010.0 < lv["hi"] < 25100.0 and 25030.0 < lv["lo"] < 25100.0
    assert AV.levels(pr, td, 250)["hi_at"] == ("2026-12-01", 200)
    assert AV.levels(pr, td, 1) is None


def test_gap_band_and_the_shadow_rule():
    lv = {"px": 25100.0, "hi": 25130.0, "lo": 25080.0, "n_prior": 5, "last_prior": "2026-11-30"}
    assert AV.gap(lv, "CE") == 20.0 and AV.gap(lv, "PE") == 30.0
    assert AV.band(20.0) == "near" and AV.band(40.0) == "near" and AV.band(40.1) == "far" and AV.band(-0.1) == "wrong" and AV.band(None) is None
    assert AV.refusal(lv, "CE", "2026-12-01") is None
    assert "beyond" in AV.refusal(dict(lv, px=25200.0), "CE", "2026-12-01")
    assert "wrong side" in AV.refusal(dict(lv, px=25200.0), "PE", "2026-12-01")
    assert "no five-day reading" in AV.refusal(None, "CE", "2026-12-01")
    assert "missing or old" in AV.refusal(dict(lv, n_prior=3), "CE", "2026-12-01")       # fewer than five earlier sessions
    assert "missing or old" in AV.refusal(lv, "CE", "2026-12-09")                         # the newest is nine days back


def test_live_bars_volume_restart_and_minute_memo(tmp_path):
    p = str(tmp_path / "avwap_2026-12-01.jsonl")
    L = AV.Live("2026-12-01", t_open=0.0, prior=_prior(), path=p)
    for s in range(0, 180):
        L.update(s, 25100.0 + (s % 60) * 0.5, 1000.0 + 10.0 * s)
    assert L.read(120.0) is not None and L._b == 2            # minutes 0 and 1 are finished, minute 2 is building
    assert L.h[0] == 25129.5 and L.l[0] == 25100.0 and L.c[0] == 25129.5
    assert L.v[0] == 590.0 and L.v[1] == 600.0                 # first minute from its first second, then end to end
    a = L.read(179.0)
    assert a is L.read(170.0)                                  # one computation a minute
    assert a["px"] == 25129.5
    rows = [json.loads(x) for x in open(p, encoding="utf-8")]
    assert [r["b"] for r in rows] == [0, 1]
    R = AV.Live("2026-12-01", t_open=0.0, prior=_prior(), path=p)        # the engine restarts in minute 3
    assert R.h[1] == 25129.5 and R.v[1] == 600.0
    R.update(185.0, 25140.0, 2900.0)
    R.update(240.0, 25141.0, 3500.0)
    assert R.v[3] == 2900.0 - 2190.0                           # to its last second, since the last minute on file
    assert math.isnan(R.h[2])                                  # the minute lost to the restart stays empty
    L.update(-5.0, 25000.0, 1.0); L.update(10.0, float("nan"), 1.0)      # before the open, a bad price: ignored


def test_card_and_record(tmp_path):
    rec = {"real": {"label": "two years of real option prices", "n_days": 343, "bands": {"near": {"n": 283, "lost": 178, "sum": 671.0}}},
           "tape": {"label": "the recorded days", "n_days": 32, "bands": {"near": {"n": 39, "lost": 22, "sum": 178.3}}}}
    r = AV.record("near", rec)
    assert [x["set"] for x in r] == ["real", "tape"] and r[0]["lost_pct"] == 63 and r[0]["per_trade"] == 2.4 and r[1]["n"] == 39
    assert AV.record("far", rec) == []
    L = AV.Live("2026-12-02", t_open=0.0, prior=_prior()[1:] + [_flat("2026-12-01", 25050.)], persist=False)
    for s in range(0, 600):
        L.update(s, 25060.0, 1000.0 + s)
    c = AV.card(L, 599.0, "CE", 300.0)
    assert c["side"] == "CE" and c["anchor"] == "low" and c["band"] in ("near", "far", "wrong") and c["stale"] is False
    assert c["hi_at"] == "2 Dec 09:15" and c["lo_at"] == "25 Nov 09:15" and c["gap_in"] is not None
    flat = AV.card(L, 599.0)
    assert "band" not in flat and flat["hi"] is not None
    assert AV.card(AV.Live("2026-12-01", t_open=0.0, prior=[], persist=False), 30.0) is None


def test_shadow_account_policy_is_registered_with_its_offline_twin(tmp_path):
    from apex import config
    assert config.VARIANTS["conductor_av"]["shadow_policy"] == "avwap"
    assert cond.AVWAP_LEADER == cond.REGIME_V4_LEAD
    assert callable(cond.offline_admit("avwap"))
    bars = {"days": {}}
    for s in _prior() + [_flat("2026-12-01", 25100.0)]:
        bars["days"][s[0]] = {k: [float(x) for x in a] for k, a in zip("hlcv", s[1:])}
    p = str(tmp_path / "bars.json")
    json.dump(bars, open(p, "w"))
    lv = AV.offline("2026-12-01", AV.t_open_of("2026-12-01") + 150 * 60 + 5, bars_path=p)
    assert lv["px"] == 25100.0 and lv["n_prior"] == 4
    assert AV.offline("2026-12-02", 0.0, bars_path=p) is None


def test_shadow_account_takes_the_leader_only_beside_the_average_and_other_books_as_live():
    from types import SimpleNamespace
    from apex import config
    day = "2026-12-07"
    acc = cond.AdaptiveConductor(day, list(config.VARIANTS), "avwap", "conductor_av", log_dir="")
    cb = SimpleNamespace(trades=[])
    pr = [_flat(d, 25000.0) for d in ("2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04")]
    t0 = AV.t_open_of(day)

    def live(px):
        L = AV.Live(day, prior=pr, persist=False)
        for s in range(0, 600, 5):
            L.update(t0 + s, px(s) if callable(px) else px, 1000.0 + s)
        return L
    dip = lambda s: 24800.0 if s < 60 else 25300.0 if s < 480 else 25000.0          # a low, a rally, then back under its average
    lead, other = {"book": cond.AVWAP_LEADER, "tier": 1}, {"book": "spot_orb45", "tier": 1}
    pe = lambda sd: {"key": f"NIFTY|OPT|{day}|25000|{sd}"}
    ctx = lambda px: {"now_s": t0 + 599.0, "avwap": live(px)}
    assert acc.admit(lead, pe("CE"), cb, {}, ctx(25020.0)) is None                       # a call just over the average from the low
    assert "beyond" in acc.admit(lead, pe("CE"), cb, {}, ctx(25200.0))                   # stretched: refused
    assert "wrong side" in acc.admit(lead, pe("CE"), cb, {}, ctx(dip))
    assert acc.admit(lead, pe("PE"), cb, {}, ctx(24990.0)) is None                       # a put just under the average from the high
    assert acc.admit(other, pe("CE"), cb, {}, ctx(25200.0)) is None                      # the rule reads the leader only
    assert "no five-day reading" in acc.admit(lead, pe("CE"), cb, {}, {"now_s": t0 + 599.0})
    live_acc = cond.Conductor(day, list(config.VARIANTS), log_dir="")
    assert [m["book"] for m in acc.members] == [m["book"] for m in live_acc.members]      # the live pool, nothing added
