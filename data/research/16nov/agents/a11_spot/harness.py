"""harness: account tests for 'admit a spot book in one scenario'. Used by s06.. scripts."""
import sys; sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); import lab
import statistics

SPOT = ["spot_dc12_t12", "spot_dc12_t12_nolock", "spot_dc12_t12_1130", "spot_dc12_t12_r002", "spot_dc12_t12_first", "spot_dc12_t12_first_r003",
        "spot_ft_prem10", "spot_pb45", "spot_pb45_r002", "spot_dual", "spot_dual_rg", "spot_dual_lvl", "spot_orb45", "spot_orb45_r002",
        "spot_orb45_r003", "spot_orb45_r005"]
POOL = set(lab.LIVE_POOL)
OPEN_SOD = 9 * 3600 + 15 * 60


def sod(t):
    return (t + 19800) % 86400


def idle_min(trig, taken):
    """minutes since the account's last exit (or since 09:15 when it has not traded today)."""
    if taken:
        return (trig - max(x["t_out"] for x in taken)) / 60.0
    return (sod(trig) - OPEN_SOD) / 60.0


# scenario conditions: f(w, trig, taken) -> True to take.  Only the photograph, the clock and the account's own past trades.
CONDS = {
    "all": lambda w, trig, taken: True,
    "expiry": lambda w, trig, taken: w["dte"] == 0,
    "not_expiry": lambda w, trig, taken: w["dte"] != 0,
    "day_before": lambda w, trig, taken: bool(w["day_before_expiry"]),
    "near_expiry": lambda w, trig, taken: w["dte"] == 0 or bool(w["day_before_expiry"]),
    "ordinary": lambda w, trig, taken: not (w["dte"] == 0 or bool(w["day_before_expiry"])),
    "morning": lambda w, trig, taken: sod(trig) < 11.5 * 3600,
    "midday": lambda w, trig, taken: 11.5 * 3600 <= sod(trig) < 13.5 * 3600,
    "afternoon": lambda w, trig, taken: sod(trig) >= 13.5 * 3600,
    "after1130": lambda w, trig, taken: sod(trig) >= 11.5 * 3600,
    "er_day>=.10": lambda w, trig, taken: w["er_day"] >= 0.10,
    "er_day<.10": lambda w, trig, taken: w["er_day"] < 0.10,
    "reg_DIR/BRK": lambda w, trig, taken: w["regime"] in ("DIRECTIONAL", "BREAKOUT"),
    "reg_RNG/COMP": lambda w, trig, taken: w["regime"] in ("RANGE", "COMPRESSION"),
    "regime_with": lambda w, trig, taken: w["regime_with"] is True,
    "regime_against": lambda w, trig, taken: w["regime_with"] is False,
    "vix>=16.5": lambda w, trig, taken: w["vix"] >= 16.5,
    "vix<16.5": lambda w, trig, taken: w["vix"] < 16.5,
    "rv_ratio<1": lambda w, trig, taken: w["rv_ratio"] < 1.0,
    "rv_ratio>=1": lambda w, trig, taken: w["rv_ratio"] >= 1.0,
    "idle>=30": lambda w, trig, taken: idle_min(trig, taken) >= 30,
    "idle>=60": lambda w, trig, taken: idle_min(trig, taken) >= 60,
}


def make_admit(conds_by_book):
    """conds_by_book: {book: f(w, trig, taken)}; books not named (the c20 pool) are always taken."""
    def admit(trig, m, t, taken, books):
        f = conds_by_book.get(m["book"])
        if f is None:
            return None
        w = t.get("weather_trig") or {}
        try:
            ok = f(w, trig, taken)
        except (KeyError, TypeError):
            return "photograph item missing"
        return None if ok else "not this book's scenario"
    return admit


_BASE = {}


def base():
    if "r" not in _BASE:
        _BASE["r"] = lab.account()
        _BASE["s"] = lab.summary(_BASE["r"])
    return _BASE["r"]


def run(books, conds_by_book, members=None, n_perm=5000):
    """account = live pool + books (behind), each book admitted only under its condition. Returns one row of numbers."""
    b = base()
    mem = members or (lab.LIVE_POOL + list(books))
    r = lab.account(members=mem, admit=make_admit(conds_by_book))
    s = lab.summary(r)
    c = lab.compare(r, b, show=False, n_perm=n_perm)
    add = [(d, t) for d in r for t in r[d]["trades"] if t["src"] not in POOL]
    add_by_day = {}
    for d, t in add:
        add_by_day.setdefault(d, []).append(t["ret_pct"])
    new_keys = {(d, t["src"], t["t_in"]) for d in r for t in r[d]["trades"]}
    lost = [(d, t) for d in b for t in b[d]["trades"] if (d, t["src"], t["t_in"]) not in new_keys]
    gained_c20 = [(d, t) for d in r for t in r[d]["trades"] if t["src"] in POOL and
                  (d, t["src"], t["t_in"]) not in {(dd, tt["src"], tt["t_in"]) for dd in b for tt in b[dd]["trades"]}]
    diffs = list(c["by_day"].values())
    simple_new = sum(t["ret_pct"] for d in r for t in r[d]["trades"])
    simple_old = sum(t["ret_pct"] for d in b for t in b[d]["trades"])
    row = {"sum": s["sum_pct"], "noBest": s["sum_without_best_day"], "up": s["days_up"], "worst": s["worst_day"], "trades": s["trades"],
           "W": s["winners"], "L": s["losers"], "dSum": c["sum_diff"], "better": c["better"], "worse": c["worse"], "same": c["same"],
           "p": c["p_signflip"], "dSum_noBestDiff": round(sum(diffs) - max(diffs), 1), "dSum_noWorstDiff": round(sum(diffs) - min(diffs), 1),
           "last5": round(sum(list(s["by_day"].values())[-5:]), 1),
           "add_n": len(add), "add_days": len(add_by_day), "add_W": sum(1 for _, t in add if t["pnl_rs"] > 0),
           "add_L": sum(1 for _, t in add if t["pnl_rs"] < 0), "add_sumret": round(sum(t["ret_pct"] for _, t in add), 1),
           "add_days+": sum(1 for v in add_by_day.values() if sum(v) > 0),
           "lost_c20": len(lost), "lost_sumret": round(sum(t["ret_pct"] for _, t in lost), 1), "gained_c20": len(gained_c20),
           "dSimple": round(simple_new - simple_old, 1), "by_day_diff": c["by_day"], "by_day": s["by_day"]}
    return row, r


def clears(row):
    """the README bar for an admission."""
    return (row["add_n"] >= 10 and row["add_days"] >= 5 and row["dSum"] > 0 and row["better"] >= row["worse"]
            and row["dSum_noBestDiff"] > 0)


def fmt(name, row):
    return (f"{name:44s} sum {row['sum']:+8.1f} noBest {row['noBest']:+7.1f} up {row['up']:2d} worst {row['worst']:+6.1f} | d {row['dSum']:+7.1f} "
            f"(noBestDiff {row['dSum_noBestDiff']:+7.1f}) b/w {row['better']}/{row['worse']} p {row['p']:.3f} dSimple {row['dSimple']:+7.1f} | "
            f"add {row['add_n']:3d} on {row['add_days']:2d}d W{row['add_W']}/L{row['add_L']} sum {row['add_sumret']:+7.1f} d+ {row['add_days+']:2d} | "
            f"lost c20 {row['lost_c20']:2d} ({row['lost_sumret']:+6.1f}) last5 {row['last5']:+6.1f} {'BAR' if clears(row) else ''}")
