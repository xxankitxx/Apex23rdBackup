"""helpers shared by the a12_t28 scripts (no look-ahead: gates read only the trigger time, the photograph and the
account's own earlier trades)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

C20 = set(lab.LIVE_POOL)
IST = 19800


def sod(ts):
    """seconds of the day (IST) of an epoch time."""
    return (float(ts) + IST) % 86400


def is_expiry(t):
    w = t.get("weather_trig") or {}
    if w.get("expiry_day") is not None:
        return bool(w.get("expiry_day"))
    return (t.get("dte_in") == 0)


def gate_for(books, cond):
    """admit function: the c20 books are always taken; a trade of one of `books` only if cond(trig, t, w, taken) is True.
    A missing photograph item (KeyError / TypeError) refuses the trade."""
    books = set(books)

    def admit(trig, m, t, taken, _books):
        if m["book"] not in books:
            return None
        w = t.get("weather_trig") or {}
        try:
            ok = cond(trig, t, w, taken)
        except (KeyError, TypeError):
            return "photograph item missing"
        return None if ok else "scenario gate"
    return admit


def idle_s(trig, taken):
    """seconds since the account last closed a trade (since 09:15 if none yet today)."""
    if taken:
        return float(trig) - float(taken[-1]["t_out"])
    return sod(trig) - (9 * 3600 + 15 * 60)


def decomp(new, old, xbooks):
    """what changed between two accounts: the x-book trades taken, the old trades displaced, the other trades gained."""
    xbooks = set(xbooks)
    out = {"x_n": 0, "x_win": 0, "x_ret": 0.0, "x_days": set(), "disp_n": 0, "disp_ret": 0.0, "gain_n": 0, "gain_ret": 0.0}
    for d in sorted(new):
        nk = {(t["src"], round(t["t_in"])): t for t in new[d]["trades"]}
        ok = {(t["src"], round(t["t_in"])): t for t in old[d]["trades"]}
        for k, t in nk.items():
            if k[0] in xbooks:
                out["x_n"] += 1; out["x_win"] += t["pnl_rs"] > 0; out["x_ret"] += t["ret_pct"]; out["x_days"].add(d)
            elif k not in ok:
                out["gain_n"] += 1; out["gain_ret"] += t["ret_pct"]
        for k, t in ok.items():
            if k not in nk:
                out["disp_n"] += 1; out["disp_ret"] += t["ret_pct"]
    out["x_days"] = len(out["x_days"])
    for k in ("x_ret", "disp_ret", "gain_ret"):
        out[k] = round(out[k], 1)
    return out


def row(name, res, base, xbooks, n_perm=4000):
    s = lab.summary(res)
    c = lab.compare(res, base, show=False, n_perm=n_perm)
    dc = decomp(res, base, xbooks)
    days = sorted(base)
    r = {"variant": name, "sum": s["sum_pct"], "diff": c["sum_diff"], "diff_xbest": round(c["sum_diff"] - max(c["by_day"].values()), 1),
         "better": c["better"], "worse": c["worse"], "p": c["p_signflip"], "worst": s["worst_day"], "trades": s["trades"], "W": s["winners"], "L": s["losers"],
         "x_n": dc["x_n"], "x_days": dc["x_days"], "x_win": dc["x_win"], "x_ret": dc["x_ret"], "disp_n": dc["disp_n"], "disp_ret": dc["disp_ret"],
         "gain_n": dc["gain_n"], "gain_ret": dc["gain_ret"],
         "d_last5": round(sum(c["by_day"][d] for d in days[-5:]), 1), "d_exp": round(sum(v for d, v in c["by_day"].items() if d in lab.EXPIRY), 1),
         "d_norm": round(sum(v for d, v in c["by_day"].items() if d not in lab.EXPIRY), 1)}
    return r, c
