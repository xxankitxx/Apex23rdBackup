"""helpers shared by the a13_fade scripts (read-only use of lab)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import lab  # noqa: E402

D1 = {"2026-10-26", "2026-11-06", "2026-11-16"}          # exactly one trading session left before expiry
_BASE = {}


def daytype(day):
    return "expiry" if day in lab.EXPIRY else ("d1" if day in D1 else "far")


def base():
    if "b" not in _BASE:
        _BASE["b"] = lab.account()
    return _BASE["b"]


def open_ts(trig):
    """epoch seconds of 09:15 IST on the day of `trig` (IST = UTC + 5:30, no daylight saving)."""
    day0 = ((trig + 19800.0) // 86400.0) * 86400.0 - 19800.0
    return day0 + 9 * 3600 + 15 * 60


def idle_min(w, trig, taken):
    """minutes the ACCOUNT has been flat at this trigger (since its last exit, or since 09:15 with no trade yet)."""
    if taken:
        return (trig - float(taken[-1]["t_out"])) / 60.0
    return (trig - open_ts(trig)) / 60.0


def mins_open(trig):
    return (trig - open_ts(trig)) / 60.0


def mk_admit(cond_by_book):
    """cond_by_book: {book: f(w, t, trig, taken) -> True to TAKE}. Books not named are always taken (the c20 pool).
    A missing photograph item refuses the trade."""
    def admit(trig, m, t, taken, books):
        f = cond_by_book.get(m["book"])
        if f is None:
            return None
        w = t.get("weather_trig") or {}
        try:
            ok = f(w, t, trig, taken)
        except (KeyError, TypeError):
            return "photograph item missing"
        return None if ok else "refused by the scenario"
    return admit


def fast_compare(new, old):
    """lab.compare without the 20,000 random draws: the EXACT two-sided sign-flip p-value of the mean day difference
    (every one of the 2^k sign patterns of the k days that differ). Same statistic as lab.compare."""
    import itertools
    d = sorted(set(new) & set(old))
    diff = [new[x]["ret_day_pct"] - old[x]["ret_day_pct"] for x in d]
    nz = [v for v in diff if abs(v) > 1e-9]
    obs = abs(sum(nz))
    if not nz:
        p = 1.0
    else:
        hits = tot = 0
        for signs in itertools.product((1, -1), repeat=len(nz)):
            tot += 1
            hits += abs(sum(s * v for s, v in zip(signs, nz))) >= obs - 1e-9
        p = hits / tot
    return {"days": len(d), "sum_diff": round(sum(diff), 1), "better": sum(v > 1e-9 for v in diff), "worse": sum(v < -1e-9 for v in diff),
            "p_signflip": round(p, 4), "by_day": {x: round(v, 1) for x, v in zip(d, diff)}}


def acct(label, extra_books, cond=None, show_days=True, front=False, quiet=False, extra=None, members=None):
    """the live pool plus extra_books (behind it unless front), each extra book under `cond` (one f for all, or a dict).
    extra = {day: {book: [simulator trades]}} for books that are not in the dataset (fastlab ideas)."""
    extra_books = list(extra_books)
    if members is None:
        members = (extra_books + lab.LIVE_POOL) if front else (lab.LIVE_POOL + extra_books)
    cb = None
    if cond is not None:
        cb = cond if isinstance(cond, dict) else {b: cond for b in extra_books}
    res = lab.account(members=members, admit=mk_admit(cb) if cb else None, extra=extra)
    s = lab.summary(res)
    c = fast_compare(res, base())
    ex = {k: v for k, v in s["owners"].items() if k not in lab.LIVE_POOL}
    exw = {}
    exd = {}
    exsum = {}
    for d, r in res.items():
        for t in r["trades"]:
            if t["src"] not in lab.LIVE_POOL:
                exw[t["src"]] = exw.get(t["src"], 0) + (t["pnl_rs"] > 0)
                exd.setdefault(t["src"], set()).add(d)
                exsum[t["src"]] = exsum.get(t["src"], 0.0) + float(t["ret_pct"])
    n_c20 = sum(v for k, v in s["owners"].items() if k in lab.LIVE_POOL)
    best_gain_day = max(c["by_day"].values()) if c["by_day"] else 0.0
    out = {"label": label, "sum": s["sum_pct"], "diff": c["sum_diff"], "diff_wo_best": round(c["sum_diff"] - max(best_gain_day, 0.0), 1),
           "better": c["better"], "worse": c["worse"], "p": c["p_signflip"], "trades": s["trades"], "W": s["winners"], "L": s["losers"],
           "c20": n_c20, "extra_n": sum(ex.values()), "extra_w": sum(exw.values()), "extra_days": len(set().union(*exd.values())) if exd else 0,
           "extra_sum_ret": round(sum(exsum.values()), 1), "days_up": s["days_up"], "worst": s["worst_day"], "by_day": c["by_day"], "res": res}
    if not quiet:
        print(f"{label:46s} sum {out['sum']:+8.1f} diff {out['diff']:+7.1f} (w/o best day {out['diff_wo_best']:+7.1f}) better {out['better']} worse {out['worse']} "
              f"p {out['p']:.2f} | acct trades {out['trades']} W{out['W']} L{out['L']} c20 {n_c20} | extra {out['extra_n']} (W {out['extra_w']}, "
              f"{out['extra_days']} days, own sum {out['extra_sum_ret']:+.0f})")
        if show_days:
            print("        diff by day: " + "  ".join(f"{x[5:]} {v:+.0f}" for x, v in c["by_day"].items() if abs(v) > 0.05))
    return out
