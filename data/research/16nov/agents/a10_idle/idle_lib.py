"""idle_lib: shared helpers for the idle-filler study (agent a10_idle).

  base()                       the live account (lab.account()) cached
  effect(new, base, fillers)   bookkeeping of a filler pool against the baseline
  filler_admit(cond)           admit function: c20 books always pass; a filler passes when cond(w, t, m, trig, taken) is True
  sim_preempt(fillers, ...)    my own account walk for the ARBITRATION change "a c20 trigger always takes the account":
                               the c20 path is the baseline path untouched; a filler is taken only when the account is
                               flat and is SOLD at the bid one second after the next c20 trigger if it is still held.
  stress_books(...)            filler trades re-priced to buy at the ask / sell at the bid (when the quotes were recorded)

Prices for the preempt sale come from the fastlab day cache (data/research/fastlab/<day>.npz), opened read-only and for
DISCOVERY days only. 16 Nov is not in that cache: a filler still held at a c20 trigger on that day keeps its own exit and
the c20 trade is dropped (counted as "no_price").
"""
import os
import sys

import numpy as np

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(lab.ROOT, "data", "research", "fastlab")
LOT = None
CAP0 = None
_C = {}


def _cfg():
    global LOT, CAP0
    if LOT is None:
        from apex import config
        LOT, CAP0 = int(config.LOT_SIZE), float(config.START_CAPITAL)
    return LOT, CAP0


def sod(t):
    return (t + 19800) % 86400


def hhmm(t):
    s = int(sod(t))
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}"


def base():
    if "base" not in _C:
        _C["base"] = lab.account()
    return _C["base"]


def prices(day):
    """(t_open, K, opt[N, K, CE/PE, bid/ask]) of a discovery day from the fastlab cache, or None."""
    if day not in lab.DISCOVERY or day in lab.SEALED:
        raise ValueError(f"{day} is not a discovery session")
    if day not in _C:
        p = os.path.join(CACHE, day + ".npz")
        if not os.path.exists(p):
            _C[day] = None
        else:
            with np.load(p, allow_pickle=False) as z:
                _C[day] = (int(z["t_open"]), z["K"].astype(int), z["opt"])
    return _C[day]


def bid_at(day, strike, rr, t, wait=10):
    """the first live bid from one second after epoch time t (looks up to `wait` s ahead), or None."""
    P = prices(day)
    if P is None:
        return None
    t_open, K, opt = P
    j = np.where(K == int(round(float(strike))))[0]
    if not len(j):
        return None
    i = int(round(t - t_open)) + 1
    c = 0 if rr == "CE" else 1
    for k in range(i, min(i + wait + 1, opt.shape[0])):
        if k < 0:
            continue
        b = float(opt[k, j[0], c, 0])
        if np.isfinite(b) and b > 0:
            return b
    return None


def filler_admit(cond, live=None):
    live = set(live or lab.LIVE_POOL)

    def admit(trig, m, t, taken, books):
        if m["book"] in live:
            return None
        w = t.get("weather_trig") or {}
        try:
            ok = cond(w, t, m, trig, taken)
        except (KeyError, TypeError):
            return "photograph item missing"
        return None if ok else "refused"
    return admit


def effect(new, old, fillers, n_perm=4000):
    fs = set(fillers)
    c = lab.compare(new, old, n_perm=n_perm, show=False)
    s = lab.summary(new)
    ft = [(d, t) for d in new for t in new[d]["trades"] if t["src"] in fs]
    new_trigs = {d: {round(t["trigger_t"]) for t in new[d]["trades"] if t["src"] not in fs} for d in new}
    disp = [(d, t) for d in old for t in old[d]["trades"] if round(t["trigger_t"]) not in new_trigs[d]]
    diffs = sorted(c["by_day"].values())
    fday = {}
    for d, t in ft:
        fday[d] = fday.get(d, 0.0) + t["ret_pct"]
    return {"sum": s["sum_pct"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"], "same": c["same"], "p": c["p_signflip"],
            "diff_wo_best": round(c["sum_diff"] - max(diffs), 1), "trades": s["trades"], "winners": s["winners"], "losers": s["losers"],
            "days_up": s["days_up"], "worst_day": s["worst_day"], "sum_wo_best_day": s["sum_without_best_day"],
            "f_n": len(ft), "f_days": len(fday), "f_win": sum(1 for _, t in ft if t["pnl_rs"] > 0),
            "f_sum_ret": round(sum(t["ret_pct"] for _, t in ft), 1), "f_days_pos": sum(1 for v in fday.values() if v > 0),
            "disp_n": len(disp), "disp_sum_ret": round(sum(t["ret_pct"] for _, t in disp), 1),
            "add_net": round(sum(t["ret_pct"] for _, t in ft) - sum(t["ret_pct"] for _, t in disp), 1),
            "last5_diff": round(sum(v for d, v in c["by_day"].items() if d >= "2026-11-09"), 1),
            "by_day": c["by_day"]}


def sim_preempt(fillers, admit=None, days=None, extra=None, cut=True):
    """{day: record} (lab.summary / lab.compare can read it). The c20 path = the baseline account's trades, untouched.
    fillers: book names in priority order. admit(trig, m, t, taken, books) as in lab.account (called for fillers only).
    cut=True: a filler still held at a c20 trigger is sold at the bid one second later (the preempt)."""
    lot, cap0 = _cfg()
    B = lab.books_by_day()
    b0 = base()
    out = {}
    for day in (days or lab.DISCOVERY):
        c20 = sorted(b0[day]["trades"], key=lambda t: t["trigger_t"])
        cands = []
        for pr, f in enumerate(fillers):
            src = ((extra or {}).get(day) or {}).get(f)
            trs = src if src is not None else (B[day].get(f) or {}).get("trades") or []
            for t in trs:
                if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None:
                    continue
                trig = t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"]
                cands.append((float(trig), pr, f, t))
        cands.sort(key=lambda x: (x[0], x[1]))
        seq = []                                   # (start, end, kind, src, entry, exit, trade, cut)
        counts = {"occupied": 0, "rule_block": 0, "cut": 0, "no_price": 0, "lost_priority": 0, "unaffordable": 0, "pending": 0}
        free_at = 0.0
        taken_f = []
        dropped = set()
        for trig, pr, f, t in cands:
            if trig < free_at or any(c["trigger_t"] <= trig < c["t_out"] for c in c20 if id(c) not in dropped):
                counts["occupied"] += 1
                continue
            if admit is not None:
                so_far = sorted([c for c in c20 if c["trigger_t"] < trig and id(c) not in dropped] + taken_f, key=lambda x: x["trigger_t"])
                msg = admit(trig, {"book": f}, t, so_far, None)
                if msg:
                    counts["rule_block"] += 1
                    continue
            end, px_out, was_cut = float(t["t_out"]), float(t["exit"]), False
            nxt = [c for c in c20 if trig < c["trigger_t"] < end and id(c) not in dropped]
            if nxt and cut:
                # cut=True: the first c20 trigger sells the filler. cut="same": only a c20 trigger on the filler's own
                # side (CE/CE, PE/PE) does; an opposite-side c20 trigger is skipped and the filler keeps its own exit.
                for c in nxt:
                    if cut == "same" and c.get("rr") != t.get("rr"):
                        dropped.add(id(c))
                        counts["kept_vs_opposite"] = counts.get("kept_vs_opposite", 0) + 1
                        continue
                    b = bid_at(day, t.get("strike"), t.get("rr"), c["trigger_t"])
                    if b is None:                  # no price: the filler keeps its own exit and this c20 trade is lost
                        counts["no_price"] += 1
                        dropped.add(id(c))
                        continue
                    end, px_out, was_cut = float(c["trigger_t"]), b, True
                    counts["cut"] += 1
                    break
            elif nxt:
                for c2 in nxt:
                    dropped.add(id(c2))
            free_at = end
            r = {"src": f, "trigger_t": trig, "t_in": t["t_in"], "t_out": end, "entry": float(t["entry"]), "exit": px_out, "rr": t.get("rr"),
                 "strike": t.get("strike"), "key": t.get("key"), "cut": was_cut, "own_ret_pct": t.get("ret_pct"),
                 "ret_pct": round(100.0 * (px_out / float(t["entry"]) - 1.0), 3)}
            taken_f.append(r)
        allt = [dict(c, cut=False) for c in c20 if id(c) not in dropped] + taken_f
        allt.sort(key=lambda x: x["trigger_t"])
        cap, taken = cap0, []
        for x in allt:
            lots = int(cap // (x["entry"] * lot))
            if lots < 1:
                counts["unaffordable"] += 1
                continue
            pnl = round((x["exit"] - x["entry"]) * lots * lot, 2)
            cap = round(cap + pnl, 2)
            taken.append(dict(x, pnl_rs=pnl, lots=lots, capital_after=cap))
        out[day] = {"day": day, "trades": taken, "n": len(taken), "ret_day_pct": round(100.0 * (cap / cap0 - 1.0), 3), "counts": counts}
    return out


def stress_extra(books, days=None):
    """extra={day: {book+'_x': trades}}: each book's trades re-priced at executable quotes where they were recorded:
    buy at max(entry, entry_ask), sell at min(exit, exit_bid). Returns (extra, coverage dict)."""
    B = lab.books_by_day()
    extra, cov = {}, {"n": 0, "ask": 0, "bid": 0}
    for day in (days or lab.DISCOVERY):
        extra[day] = {}
        for b in books:
            out = []
            for t in (B[day].get(b) or {}).get("trades") or []:
                if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None:
                    continue
                u = dict(t)
                cov["n"] += 1
                ea, xb = t.get("entry_ask"), t.get("exit_bid")
                if ea and ea > 0:
                    u["entry"] = max(float(t["entry"]), float(ea))
                    cov["ask"] += 1
                if xb and xb > 0:
                    u["exit"] = min(float(t["exit"]), float(xb))
                    cov["bid"] += 1
                u["ret_pct"] = round(100.0 * (u["exit"] / u["entry"] - 1.0), 3)
                out.append(u)
            extra[day][b + "_x"] = out
    return extra, cov


def fast_compare(new, old, show=False, label=""):
    """lab.compare's numbers with an EXACT two-sided sign-flip p (all 2^n sign patterns; n = 13 days -> 8,192)."""
    d = sorted(set(new) & set(old))
    diff = np.array([new[x]["ret_day_pct"] - old[x]["ret_day_pct"] for x in d], float)
    n = len(diff)
    signs = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1) * 2.0 - 1.0
    means = np.abs(signs @ diff) / n
    p = float((means >= abs(diff.mean()) - 1e-12).mean())
    out = {"days": n, "sum_diff": round(float(diff.sum()), 1), "mean_diff": round(float(diff.mean()), 2), "better": int((diff > 1e-9).sum()),
           "worse": int((diff < -1e-9).sum()), "same": int((np.abs(diff) <= 1e-9).sum()), "p_signflip": round(p, 4),
           "wo_best": round(float(diff.sum() - diff.max()), 1), "wo_worst": round(float(diff.sum() - diff.min()), 1),
           "last5": round(float(diff[-5:].sum()), 1), "last6": round(float(diff[-6:].sum()), 1), "first7": round(float(diff[:7].sum()), 1),
           "expiry": round(float(sum(v for x, v in zip(d, diff) if x in lab.EXPIRY)), 1),
           "normal": round(float(sum(v for x, v in zip(d, diff) if x not in lab.EXPIRY)), 1),
           "by_day": {x: round(float(v), 1) for x, v in zip(d, diff)}}
    if show:
        print(f"{label}new - old: sum {out['sum_diff']:+.1f}, better {out['better']}, worse {out['worse']}, same {out['same']}; exact sign-flip p {p:.3f}; "
              f"without best day {out['wo_best']:+.1f}; last 5 sessions {out['last5']:+.1f}; first 7 / last 6 sessions {out['first7']:+.1f} / {out['last6']:+.1f}; "
              f"expiry / normal days {out['expiry']:+.1f} / {out['normal']:+.1f}")
        print("    " + "  ".join(f"{x[5:]} {v:+.0f}" for x, v in out["by_day"].items()))
    return out
