"""Tuning on FOUND only (bank replay). Pre-registered base schedule S0 from the round-1 clock findings, then a short
list of one-knob questions. Decision metric (fixed before looking): standalone day_sum with both found halves > 0;
pooled gain on found is NOT used to choose (found's champion loses, so displacing it looks like a gain: the G1 trap);
the 'neutral' in-pool score (the idea's own surviving trades) is the tie-breaker. Every variant is recorded."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import council as C, arena

THEME = "r2_tod_fade_council"
B = pd.read_parquet(os.path.join(HERE, "bank_found.parquet"))
CH = arena.champion_trades()
DAYS = C.day_types_of("found")
ONLY = sys.argv[1:] if len(sys.argv) > 1 else None

NORM0 = [("orbL", "10:15", "13:30"), ("f3rt", "09:45", "14:15"), ("thr", "09:45", "14:15"), ("s10", "09:45", "13:00"), ("xf", "09:45", "14:15")]
EXP0 = [("f3rt", "09:45", "14:15"), ("s10", "09:45", "13:00")]


def endat(units, t, keep=()):
    return [(u[0], u[1], t if (u[2] > t and u[0] not in keep) else u[2]) + tuple(u[3:]) for u in units]


def startat(units, t):
    return [(u[0], t if u[1] < t else u[1], u[2]) + tuple(u[3:]) for u in units]


def swap(units, a, b):
    return [(b,) + tuple(u[1:]) if u[0] == a else u for u in units]


VARS = {
    "S0": (NORM0, EXP0, None),
    "pm_off": (endat(NORM0, "13:00"), endat(EXP0, "13:00"), None),
    "pm_s60f": (endat(NORM0, "13:00") + [("s60f", "13:00", "14:30")], endat(EXP0, "13:00") + [("s60f", "13:00", "14:30")], None),
    "pm_pb": (endat(NORM0, "13:00") + [("pb", "13:00", "14:30")], endat(EXP0, "13:00"), None),
    "pm_trend_first": ([("s60f", "13:00", "14:30")] + NORM0, [("s60f", "13:00", "14:30")] + EXP0, None),
    "f3tp": (swap(NORM0, "f3rt", "f3tp"), swap(EXP0, "f3rt", "f3tp"), None),
    "tp_s10_orbL": (swap(swap(NORM0, "s10", "s10tp"), "orbL", "orbLtp"), swap(EXP0, "s10", "s10tp"), None),
    "end1330": (endat(NORM0, "13:30"), endat(EXP0, "13:30"), None),
    "end1445": ([(u[0], u[1], "14:45" if u[2] == "14:15" else u[2]) for u in NORM0], [(u[0], u[1], "14:45" if u[2] == "14:15" else u[2]) for u in EXP0], None),
    "start0930": (startat([(u[0], "09:30" if u[1] == "09:45" else u[1], u[2]) for u in NORM0], "09:15"), [(u[0], "09:30", u[2]) for u in EXP0], None),
    "start1000": (startat(NORM0, "10:00"), startat(EXP0, "10:00"), None),
    "dedupe10": (NORM0, EXP0, 600),
    "hmm_for_s10": (swap(NORM0, "s10", "hmm"), swap(EXP0, "s10", "hmm"), None),
    "prio_rev": (NORM0[::-1], EXP0[::-1], None),
}


def run(name, norm, exp, dd, record=True, note=""):
    rows = []
    for typ, units in (("normal", norm), ("expiry", exp)):
        days = DAYS[typ]
        T = C.replay(B, units, typ, dedupe=dd)
        T = T[T.day.isin(days)] if len(T) else T
        r = C.score(T, days, CH)
        h1, h2 = C.halves(T, days, CH)
        r.update(idea=name, split="found", days=typ, h1=h1.get("day_sum", 0), h2=h2.get("day_sum", 0))
        if len(T):
            r["by_stream"] = {k: [int(len(g)), round(g.ret.mean(), 2)] for k, g in T.groupby("stream")}
        rows.append(r)
    R = pd.DataFrame(rows)
    if record:
        arena.record(THEME, name, R.drop(columns=["by_stream"], errors="ignore"), note or f"bank replay found; norm={norm} exp={exp} dedupe={dd}")
    return R


def show(R):
    cols = ["idea", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "h1", "h2", "days_up", "worst_day",
            "pooled_gain", "idea_in_pool", "champ_displaced", "displaced_ret"]
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(R[[c for c in cols if c in R]].to_string(index=False), flush=True)
        for r in R.itertuples():
            if isinstance(getattr(r, "by_stream", None), dict):
                print("   ", r.days, r.by_stream)


if __name__ == "__main__" and True:
    print("bank rows", len(B), B.groupby(["typ", "stream"]).size().to_dict())
    # each stream alone, in its S0 window (reference only, not a choice)
    for typ, units in (("normal", NORM0 + [("s60f", "13:00", "14:30"), ("pb", "09:15", "15:00"), ("hmm", "09:45", "13:00")]),
                       ("expiry", EXP0 + [("s60f", "13:00", "14:30"), ("hmm", "09:45", "13:00")])):
        for u in units:
            T = C.replay(B, [u], typ)
            r = C.score(T[T.day.isin(DAYS[typ])] if len(T) else T, DAYS[typ], CH)
            print(f"alone {typ:6s} {str(u):40s} tr {r.get('trades',0):4d} pd {r.get('per_day',0):5.2f} pt {r.get('per_trade',0):6.2f} "
                  f"ds {r.get('day_sum',0):7.1f} t {r.get('t',0):5.2f} pg {r.get('pooled_gain',0):7.1f} neutral {r.get('idea_in_pool',0):7.1f}", flush=True)
    out = []
    for k, (n, e, dd) in VARS.items():
        if ONLY and k not in ONLY:
            continue
        R = run(k, n, e, dd)
        show(R); out.append(R)
    pd.concat(out).to_csv(os.path.join(HERE, "t1_found.csv"), index=False)
