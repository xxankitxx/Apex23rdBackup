"""A two-tier account with take-over (main session). One position at a time, all-in, whole lots, as the engine's account.

tier 1 = the main family (the c20 pool, or whatever leads it); tier 2 = fillers that trade while tier 1 is silent.
With takeover=True a tier-1 trigger that fires while the account holds a tier-2 trade closes that trade at the option's
BID one second after the trigger (per-second quotes from fastlab's session arrays) and takes the tier-1 trade. Without
it the tier-1 trigger is lost ("occupied"), as in the engine today.

    res = run(B, tier1=[...], tier2=[...], admit2=fn, takeover=True)
admit(trig, m, t, taken, books) -> None to take, or a text. The owner's delta rule is applied to every member.
"""
import sys
import warnings
from datetime import datetime

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402
from apex import config  # noqa: E402
from apex.engine import conductor as cond  # noqa: E402

LOT = config.LOT_SIZE
_Q = {}


def quotes(day):
    """fastlab's per-second arrays for the day (None when the session is not in the fast set)."""
    if day not in _Q:
        from apex import fastlab as FL
        try:
            D = FL.load_day(day)
        except Exception:
            D = None
        _Q[day] = D
    return _Q[day]


def bid_at(day, t, when):
    """the contract's bid at epoch second `when` (None if unknown): the price a take-over sells at."""
    D = quotes(day)
    if D is None:
        return None
    import numpy as np
    i = int(when - float(D["t_open"]))
    if i < 0 or i >= D["opt"].shape[0]:
        return None
    K = [int(k) for k in D["K"]]
    try:
        j = K.index(int(t["strike"]))
    except ValueError:
        return None
    c = 0 if t["rr"] == "CE" else 1
    for back in range(0, 4):                              # the last live bid within 3 s
        b = D["opt"][max(i - back, 0), j, c, 0]
        if np.isfinite(b) and b > 0:
            return float(b)
    return None


def run_day(day, books, tier1, tier2, admit1=None, admit2=None, takeover=True):
    ev = []
    for tier, names in ((1, tier1), (2, tier2)):
        for pr, name in enumerate(names):
            for t in (books.get(name) or {}).get("trades") or []:
                if t.get("entry") is None or t.get("exit") is None or t.get("t_in") is None:
                    continue
                trig = t.get("trigger_t") if t.get("trigger_t") is not None else t["t_in"]
                ev.append((float(trig), tier, pr, name, t))
    ev.sort(key=lambda x: (x[0], x[1], x[2]))
    cap = float(config.START_CAPITAL)
    held = None                                            # dict(trig, t_out, book, tier, t, qty, entry)
    taken = []
    cnt = {"occupied": 0, "rule_block": 0, "unaffordable": 0, "takeover": 0, "takeover_failed": 0, "lost_priority": 0}

    def close(h, px, t_out, reason):
        nonlocal cap
        pnl = round((px - h["entry"]) * h["qty"], 2)
        cap = round(cap + pnl, 2)
        taken.append({"src": h["book"], "tier": h["tier"], "key": h["t"].get("key"), "rr": h["t"].get("rr"), "strike": h["t"].get("strike"),
                      "t_in": h["t"]["t_in"], "t_out": t_out, "entry": h["entry"], "exit": px, "qty": h["qty"], "pnl_rs": pnl,
                      "ret_pct": round(100.0 * (px / h["entry"] - 1.0), 3), "reason": reason, "capital_after": cap})

    for trig, tier, pr, name, t in ev:
        if held is not None and trig >= held["t_out"]:
            close(held, float(held["t"]["exit"]), held["t"]["t_out"], held["t"].get("reason"))
            held = None
        m = {"book": name, "tier": tier}
        if held is not None:
            if trig <= held["trig"]:
                cnt["lost_priority"] += 1
                continue
            if not (takeover and held["tier"] == 2 and tier == 1):
                cnt["occupied"] += 1
                continue
            msg = cond.delta_block(t.get("weather_trig"), t) or (admit1(trig, m, t, taken, books) if admit1 else None)
            if msg:
                cnt["rule_block"] += 1
                continue
            px = bid_at(day, held["t"], trig + 1.0)
            if px is None:
                cnt["takeover_failed"] += 1
                cnt["occupied"] += 1
                continue
            close(held, px, trig + 1.0, "TAKEOVER by " + name)
            held = None
            cnt["takeover"] += 1
        else:
            adm = admit1 if tier == 1 else admit2
            msg = cond.delta_block(t.get("weather_trig"), t) or (adm(trig, m, t, taken, books) if adm else None)
            if msg:
                cnt["rule_block"] += 1
                continue
        px = float(t["entry"])
        lots = int(cap // (px * LOT))
        if lots < 1:
            cnt["unaffordable"] += 1
            continue
        held = {"trig": trig, "t_out": float(t["t_out"]), "book": name, "tier": tier, "t": t, "qty": lots * LOT, "entry": px}
    if held is not None:
        close(held, float(held["t"]["exit"]), held["t"]["t_out"], held["t"].get("reason"))
    return {"day": day, "trades": taken, "n": len(taken), "wins": sum(1 for x in taken if x["pnl_rs"] > 0),
            "losses": sum(1 for x in taken if x["pnl_rs"] < 0), "pnl_rs": round(cap - float(config.START_CAPITAL), 2),
            "capital_end": cap, "ret_day_pct": round(100.0 * (cap / float(config.START_CAPITAL) - 1.0), 3), "counts": cnt}


def run(B=None, tier1=None, tier2=(), admit1=None, admit2=None, takeover=True, days=None, extra=None):
    B = lab.books_by_day() if B is None else B
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for day in (days or sorted(B)):
            books = dict(B[day])
            for n, tr in ((extra or {}).get(day) or {}).items():
                books[n] = {"trades": tr}
            out[day] = run_day(day, books, list(tier1 or lab.LIVE_POOL), list(tier2), admit1, admit2, takeover)
    return out


def summary(res, show=True):
    s = lab.summary(res, show=show)
    s["takeovers"] = sum(r["counts"].get("takeover", 0) for r in res.values())
    s["takeover_failed"] = sum(r["counts"].get("takeover_failed", 0) for r in res.values())
    tk = [t for r in res.values() for t in r["trades"] if str(t.get("reason", "")).startswith("TAKEOVER")]
    s["takeover_exits_mean_ret"] = round(sum(t["ret_pct"] for t in tk) / len(tk), 2) if tk else None
    if show:
        print(f"  take-overs {s['takeovers']} (could not price {s['takeover_failed']}), mean result of the trades cut short {s['takeover_exits_mean_ret']}")
    return s


if __name__ == "__main__":
    base = lab.account()
    print("baseline (engine twin):"); lab.summary(base, show=True)
    chk = run(tier2=[])
    print("\nsim2 with no fillers (must equal the baseline):"); summary(chk); lab.compare(chk, base)
    for fill in (["t28_dur20"], ["t28_fill"], ["t28_dur20", "t28_fill"], ["spot_dc12_t12_1130"], ["spot_ft_prem10"],
                 ["t28_dur20", "t28_fill", "lvl_trail_rx_be", "spot_dc12_t12_1130", "p02_top1", "edge_bracket_only", "orbfade", "n02_relax"],
                 ["t28_dur20", "t28_fill", "lvl_trail_rx_be", "spot_dc12_t12_1130", "spot_ft_prem10", "p02_top1", "edge_bracket_only", "orbfade",
                  "fade20", "fade60", "n02_relax", "spot_dual", "t28_ts", "t28_st20"]):
        for tk in (False, True):
            r = run(tier2=fill, takeover=tk)
            print(f"\nfillers {fill if len(fill) < 4 else str(len(fill)) + ' books'}  take-over {'ON' if tk else 'off'}:")
            summary(r); lab.compare(r, base)
