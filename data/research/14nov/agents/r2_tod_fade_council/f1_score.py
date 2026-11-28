"""ONE look at judged and window for the three frozen finalists (sealed banks; replay == arena.run_day, checked in
c1_equiv.py), alone and pooled with the champion (champion first on a tie, arena.pool). Then, for F1 only and AFTER
the finalists were frozen, leave-one-out per stream on every split (diagnostic, not used to choose anything)."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pandas as pd, numpy as np
import council as C, arena
import importlib.util

THEME = "r2_tod_fade_council"
CH = arena.champion_trades()
BK = {"found": pd.read_parquet(os.path.join(HERE, "bank_found.parquet")),
      "judged": pd.read_parquet(os.path.join(HERE, "bank_sealed_judged.parquet")),
      "window": pd.read_parquet(os.path.join(HERE, "bank_sealed_window.parquet"))}
DAYS = {sp: C.day_types_of(sp) for sp in BK}


def spec_of(f):
    sp = importlib.util.spec_from_file_location("spec_" + os.path.basename(f)[:-3], os.path.join(HERE, f))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m.SPEC


FIN = {"F1_council_am": "gen_council_am.py", "F2_council_am_pm": "gen_council_am_pm.py", "F3_council_am_hmm": "gen_council_am_hmm.py"}
rows = []
for name, f in FIN.items():
    spec = spec_of(f)
    rr = []
    for sp in ("found", "judged", "window"):
        for typ in ("normal", "expiry"):
            d = DAYS[sp][typ]
            T = C.replay(BK[sp], spec[typ], typ)
            T = T[T.day.isin(d)] if len(T) else T
            r = C.score(T, d, CH)
            r.update(idea=name, split=sp, days=typ)
            if len(T):
                r["by_stream"] = json.dumps({k: [int(len(g)), round(float(g.ret.mean()), 2)] for k, g in T.groupby("stream")})
            rr.append(r)
    R = pd.DataFrame(rr)
    arena.record(THEME, name + "_FINAL", R[[c for c in R if c != "by_stream"]][R.split != "found"], "single look at judged + window, sealed bank replay (== arena.run_day)")
    rows.append(R)
R = pd.concat(rows, ignore_index=True)
R.to_csv(os.path.join(HERE, "f1_final.csv"), index=False)
cols = ["idea", "split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day",
        "champ_day_sum", "pooled_day_sum", "pooled_gain", "idea_in_pool", "champ_displaced", "displaced_ret"]
with pd.option_context("display.width", 260, "display.max_columns", 30):
    print(R[[c for c in cols if c in R]].to_string(index=False), flush=True)
    for r in R.itertuples():
        print("  ", r.idea, r.split, r.days, getattr(r, "by_stream", ""))

# post-hoc LOO for F1 (diagnostic)
spec = spec_of(FIN["F1_council_am"])
L = []
for sp in ("found", "judged", "window"):
    for typ in ("normal", "expiry"):
        d = DAYS[sp][typ]; units = spec[typ]
        for k in [None] + list(range(len(units))):
            u2 = units if k is None else units[:k] + units[k + 1:]
            T = C.replay(BK[sp], u2, typ); T = T[T.day.isin(d)] if len(T) else T
            r = C.score(T, d, CH)
            L.append(dict(split=sp, days=typ, drop="(none)" if k is None else units[k][0], trades=r.get("trades", 0), per_trade=r.get("per_trade"),
                          day_sum=r.get("day_sum", 0), pooled_gain=r.get("pooled_gain", 0), idea_in_pool=r.get("idea_in_pool", 0)))
L = pd.DataFrame(L)
for (sp, typ), x in L.groupby(["split", "days"], sort=False):
    b = x[x["drop"] == "(none)"].iloc[0]
    x = x.assign(adds_alone=(b.day_sum - x.day_sum).round(1), adds_pooled=(b.pooled_gain - x.pooled_gain).round(1))
    print(x.to_string(index=False))
L.to_csv(os.path.join(HERE, "f1_loo_posthoc.csv"), index=False)
