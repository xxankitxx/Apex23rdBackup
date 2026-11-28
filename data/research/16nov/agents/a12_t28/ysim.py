"""ysim: the live account with GUEST books that truly sit BEHIND the c20 pool.

In lab.account a guest book that fires first HOLDS the account, and a c20 trigger that arrives meanwhile is lost
("occupied"). Here a guest YIELDS: it may enter only when the account is flat, and when a c20 trigger arrives while a
guest trade is open, the guest is sold at that second (at the BID one second later, from fastlab's 1-second quotes)
and the c20 trade is taken exactly as the live account takes it today. So every c20 trade of today's account is kept,
with its own entry and exit; guest trades only fill the idle time.

No look-ahead: a guest's admission uses its trigger time, its photograph and the account's own closed trades; the
sale at a c20 trigger uses the quote of that second. 16 Nov is not in fastlab: a guest sold on that day is priced from
the c20 trade's own recorded bid when it is the same contract (otherwise the trade is flagged "unpriced").
"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab, sod  # noqa: E402
import numpy as np  # noqa: E402

_Q = {}
GUEST = "guest_y"


def quotes():
    if not _Q:
        from apex import fastlab as FL
        for day in lab.fast_days():
            assert day in lab.DISCOVERY and day not in lab.SEALED
            D = FL.load_day(day)
            _Q[day] = ([int(k) for k in D["K"]], D["opt"], int(D["t_open"]))
    return _Q


def bid_at(day, t, ts):
    """the bid of trade t's contract one second after ts: (price, how). None when it cannot be priced."""
    q = quotes().get(day)
    if q is None:
        return None, "no quotes"
    K, opt, t_open = q
    try:
        j = K.index(int(t["strike"]))
    except ValueError:
        return None, "strike not in fastlab"
    s = 0 if t["rr"] == "CE" else 1
    i = int(round(ts - t_open)) + 1
    for k in range(0, 11):                       # the first live bid within 10 s, as the engine's committed exit
        if 0 <= i + k < opt.shape[0] and np.isfinite(opt[i + k, j, s, 0]) and opt[i + k, j, s, 0] > 0:
            return float(opt[i + k, j, s, 0]), ("bid+%ds" % (1 + k))
    for k in range(1, 31):                       # else the last bid seen (a stale exit)
        if 0 <= i - k < opt.shape[0] and np.isfinite(opt[i - k, j, s, 0]) and opt[i - k, j, s, 0] > 0:
            return float(opt[i - k, j, s, 0]), "stale"
    return None, "no bid"


def _hm(ts):
    s = int(sod(ts)); return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def run(guests, cond=None, base=None, days=None, hold=False, haircut_pct=0.0, lag_s=0):
    """guests: book names in priority order. cond(trig, t, w, taken, book) -> True to take the guest trade (None = all).
    Returns (res, info): res as lab.account, info = per-guest-trade rows (taken ones) and counters.
    hold=True: the guest does NOT yield (it keeps the account, as lab.account does) but the same gate applies.
    haircut_pct / lag_s: sensitivity of the early sale (a price worse by that %, the bid that many seconds later)."""
    if hold:
        raise ValueError("a HOLDING guest changes which c20 trades are taken: use lab.account with common.gate_for")
    B = lab.books_by_day()
    base = base or lab.account()
    extra, rows = {}, []
    cnt = {"cand": 0, "c20_holds": 0, "guest_holds": 0, "gate": 0, "taken": 0, "cut": 0, "unpriced": 0}
    for day in (days or lab.DISCOVERY):
        c20 = sorted(((float(t["trigger_t"]), float(t["t_out"]), t) for t in base[day]["trades"]), key=lambda x: x[0])
        cand = []
        for gi, g in enumerate(guests):
            for t in (B[day].get(g) or {}).get("trades") or []:
                trig = t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"]
                cand.append((float(trig), gi, g, t))
        cand.sort(key=lambda x: (x[0], x[1]))
        held_until, out, mine = -1.0, [], []
        for trig, gi, g, t in cand:
            cnt["cand"] += 1
            if trig < held_until:
                cnt["guest_holds"] += 1
                continue
            if any(ct <= trig < co for ct, co, _ in c20) or any(trig < ct <= float(t["t_in"]) for ct, co, _ in c20):
                cnt["c20_holds"] += 1
                continue
            w = t.get("weather_trig") or {}
            taken = sorted([{"src": x["src"], "t_out": x["t_out"], "t_in": x["t_in"], "ret_pct": x["ret_pct"], "rr": x.get("rr")} for ct, co, x in c20 if co <= trig]
                           + mine, key=lambda x: x["t_out"])
            if cond is not None:
                try:
                    ok = cond(trig, t, w, taken, g)
                except (KeyError, TypeError):
                    ok = False
                if not ok:
                    cnt["gate"] += 1
                    continue
            tt = dict(t)
            tt["guest_book"] = g
            full = float(t["ret_pct"])
            nxt = [ct for ct, co, _ in c20 if float(t["t_in"]) < ct < float(t["t_out"])]
            cut = False
            if nxt and not hold:
                tc = min(nxt)
                px, how = bid_at(day, t, tc + lag_s)
                if px is None:                                  # 16 Nov: the c20 trade's own bid if it is the same contract
                    ctr = [x for ct, co, x in c20 if ct == tc][0]
                    src = [y for y in B[day][ctr["src"]]["trades"] if abs(float(y["t_in"]) - float(ctr["t_in"])) < 1e-6]
                    if ctr.get("key") == t.get("key") and src and src[0].get("entry_bid"):
                        px, how = float(src[0]["entry_bid"]), "c20 entry bid"
                    else:
                        cnt["unpriced"] += 1
                        px, how = float(t["entry"]), "UNPRICED (flat)"
                px = px * (1.0 - haircut_pct / 100.0)            # sensitivity: a worse sale than the recorded bid
                tt.update(t_out=tc, exit=px, ret_pct=round(100.0 * (px / float(t["entry"]) - 1.0), 3), reason="YIELD to a c20 trigger (" + how + ")",
                          time_out=_hm(tc))
                cut = True
                cnt["cut"] += 1
            out.append(tt)
            mine.append({"src": g, "t_out": tt["t_out"], "t_in": tt["t_in"], "ret_pct": tt["ret_pct"], "rr": tt.get("rr")})
            held_until = float(tt["t_out"])
            cnt["taken"] += 1
            rows.append({"day": day, "book": g, "trig": _hm(trig), "sod": sod(trig), "rr": t["rr"], "strike": t["strike"], "ep_type": t.get("ep_type"),
                         "ret": float(tt["ret_pct"]), "full_ret": full, "cut": cut, "out": tt.get("time_out"), "reason": str(tt["reason"])[:40],
                         "hold_min": round((float(tt["t_out"]) - float(tt["t_in"])) / 60.0, 1), "w": w,
                         "idle_min": round((trig - taken[-1]["t_out"]) / 60.0, 1) if taken else round((sod(trig) - 33300) / 60.0, 1)})
        extra[day] = {GUEST: out}
    res = lab.account(members=lab.LIVE_POOL + [GUEST], extra=extra, days=days)
    if not hold:                                                # every c20 trade of today's account must still be there
        for day in res:
            have = {(t["src"], round(t["t_in"])) for t in res[day]["trades"]}
            lost = [t for t in base[day]["trades"] if (t["src"], round(t["t_in"])) not in have]
            assert not lost, (day, [(t["src"], t["time_in"]) for t in lost])
    return res, {"rows": rows, "counts": cnt}


def line(name, res, base, info, n_perm=4000):
    """one summary row for a yielding-guest account against the live account."""
    import pandas as pd
    s = lab.summary(res)
    c = lab.compare(res, base, show=False, n_perm=n_perm)
    r = pd.DataFrame(info["rows"])
    days = sorted(base)
    n = len(r)
    byday = r.groupby("day").ret.sum() if n else pd.Series(dtype=float)
    diffs = c["by_day"]
    return {"variant": name, "sum": s["sum_pct"], "diff": c["sum_diff"], "diff_xbest": round(c["sum_diff"] - max(diffs.values()), 1),
            "better": c["better"], "worse": c["worse"], "p": c["p_signflip"], "worst": s["worst_day"], "trades": s["trades"], "W": s["winners"], "L": s["losers"],
            "g_n": n, "g_days": int(r.day.nunique()) if n else 0, "g_win": int((r.ret > 0).sum()) if n else 0, "g_sum": round(float(r.ret.sum()), 1) if n else 0.0,
            "g_mean": round(float(r.ret.mean()), 2) if n else 0.0, "g_cut": int(r.cut.sum()) if n else 0,
            "g_days+": int((byday > 0).sum()), "g_days-": int((byday < 0).sum()),
            "d_last5": round(sum(diffs[d] for d in days[-5:]), 1), "d_exp": round(sum(v for d, v in diffs.items() if d in lab.EXPIRY), 1),
            "d_norm": round(sum(v for d, v in diffs.items() if d not in lab.EXPIRY), 1), "unpriced": info["counts"]["unpriced"]}, c
