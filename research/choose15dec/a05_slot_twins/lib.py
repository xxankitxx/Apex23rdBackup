"""15 Dec 2026, agent a05: keep the conductor's SHAPE (Leader, Opening range, Pullback, Breakout slot, same priority)
and choose which twin book fills each slot. Shared helpers for run1.py / run2.py / run3.py. Writes only in this folder."""
import sys, os, json, math, itertools, datetime
sys.path.insert(0, r"D:\ApexOptions\research\choose15dec")
import kit as K
from apex.engine import conductor as cond
from apex import config

HERE = os.path.dirname(os.path.abspath(__file__))
B = K.BOOKS
SL = {"L": [b for b in B if "c20_9" in b], "O": [b for b in B if b.startswith("spot_orb")],
      "P": [b for b in B if b == "apex_edge" or b.startswith("edge_")], "N": ["noise_brk"]}
DEF = {"L": "ts_c20_9y", "O": "spot_orb45", "P": "apex_edge", "N": "noise_brk"}
SLOT = {b: s for s, g in SL.items() for b in g}
LSET = set(SL["L"])
DAYS, H1, H2, LIVE = K.DAYS, K.H1, K.H2, K.LIVE
EXPIRY = {d for d in DAYS if any(cond._expiry_of(t) == d for t in K.trades(d))}
WD = {d: datetime.date.fromisoformat(d).strftime("%a") for d in DAYS}

_ST = {}


def static_day(d, L, O, P):
    """one book per slot for the whole day, the engine's account under the live rules"""
    k = (d, L, O, P)
    if k not in _ST:
        lead = None if L == DEF["L"] else L
        extra = tuple(b for b, s in ((O, "O"), (P, "P")) if b != DEF[s])
        _ST[k] = K.account(d, [L, O, P, DEF["N"]], admit=lambda trig, m, t, closed, books: K.live_rule(d, m, t, closed, trig, lead=lead, extra=extra))
    return _ST[k]


def static(L, O, P):
    return {d: static_day(d, L, O, P) for d in DAYS}


def tod(trig):
    x = datetime.datetime.fromtimestamp(trig, config.IST)
    return x.hour * 60 + x.minute + x.second / 60.0


def dyn_day(d, pools, holder):
    """pools = {slot: [candidate books]}; holder(slot, trig, closed) -> the book that owns the slot at this second.
    Only the slot's holder may take the money. The Leader slot keeps its same-side-after-a-loss rule ACROSS twins."""
    names = [b for s in "LOPN" for b in pools[s]]

    def admit(trig, m, t, closed, books):
        b = m["book"]; s = SLOT[b]
        if holder(s, trig, closed) != b:
            return "slot belongs to another twin now"
        lead = b if (s == "L" and b != DEF["L"]) else None
        extra = (b,) if (s in "OP" and b != DEF[s]) else ()
        msg = K.live_rule(d, m, t, closed, trig, lead=lead, extra=extra)
        if msg is None and s == "L" and closed:
            mine = [x for x in closed if x.get("src") in LSET]
            if mine and (mine[-1].get("pnl_rs") or 0) <= 0 and cond._side_of(mine[-1]) == cond._side_of(t):
                return "same side after the Leader slot's losing trade"
        return msg
    return K.account(d, names, admit=admit)


def mult(ts):
    v = 1.0
    for t in ts:
        v *= 1.0 + float(t["ret_pct"]) / 100.0
    return v


def slim(sc):
    return {k: v for k, v in sc.items() if k not in ("day_by_day", "ledger")}


SUM = {}


def record(name, family, by, how, pick=None):
    sc = K.evaluate(by); s = slim(sc); s["family"] = family; s["how"] = how
    if pick is not None:
        s["books_by_day"] = pick
    SUM[name] = s
    return sc


def dump(part):
    json.dump(SUM, open(os.path.join(HERE, f"summary_{part}.json"), "w", encoding="utf-8"), indent=1, default=str)


def row(name, s=None):
    s = s or SUM[name]
    a, l, h, f, r, n = s["all36"], s["live10"], s["last18"], s["first18"], s["real_costs"], s["no_big_days"]
    I = K.C.inr
    return (f"{name[:52]:52s} L{a['lost']:3d}/{a['trades']:3d} all {I(a['end_rs']):>18s} | live L{l['lost']:2d}/{l['trades']:2d} {I(l['end_rs']):>11s} | first18 {I(f['end_rs']):>13s} | "
            f"last18 {I(h['end_rs']):>15s} | costs {I(r['end_rs']):>15s} | nobig {I(n['end_rs']):>13s} | +{s['days_better_than_four']} -{s['days_worse_than_four']}")
