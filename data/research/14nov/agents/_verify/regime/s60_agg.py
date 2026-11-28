"""skeptic of F3: tables from the s60_t_* trades (frozen current snapshot) -- idea vs delay, flip, nulls, gate-free
controls, per split and day type and both; concentration (found + judged); per component; per pricing mode."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s60_common as S
S.freeze("cur")
import numpy as np, pandas as pd
import arena
SPL = ("found", "judged", "window")
SEEDS = [11, 23, 37, 41, 53]
VARS = ["idea", "delay30", "delay120", "flip", "fade_all", "follow_all"] + [f"null_{s}" for s in SEEDS] + [f"tnull_{s}" for s in SEEDS]
DD = {(sp, t): S.ddays(sp, t) for sp in SPL for t in ("normal", "expiry")}
DD.update({(sp, "both"): DD[(sp, "normal")] + DD[(sp, "expiry")] for sp in SPL})
C = arena.champion_trades()
T = {v: pd.concat([pd.read_parquet(os.path.join(S.V, f"s60_t_{sp}_{v}.parquet")) for sp in SPL], ignore_index=True) for v in VARS}
rows = []
for v in VARS:
    for sp in SPL:
        for typ in ("normal", "expiry", "both"):
            days = DD[(sp, typ)]
            Tt = T[v][(T[v].split == sp) & T[v].day.isin(days)]
            st = arena.stats(Tt, days)
            Ct = C[C.day.isin(days)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            st["pooled_gain"] = round(arena.stats(both, days).get("day_sum", 0) - arena.stats(Ct, days).get("day_sum", 0), 1)
            st["pe"] = round(100 * (Tt.side == "PE").mean(), 1) if len(Tt) else np.nan
            rows.append(dict(variant=v, split=sp, typ=typ, **st))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(S.V, "s60_res.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
cols = ["variant", "split", "typ", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain", "pe"]
print(R[~R.variant.str.contains("null")][cols].to_string(index=False))

# evaluate consistency
EV = pd.read_parquet(os.path.join(S.V, "s60_ev_cur_found_judged_window.parquet"))
k = lambda X: set(zip(X.day, X.i_in, X.side, X.ret.round(6)))
print("\nidea trades == arena.evaluate trades:", k(EV) == k(T["idea"]), len(EV), len(T["idea"]))

# nulls
print("\nNULLS (mean / std / max over 5 seeds) vs idea")
for fam in ("null", "tnull"):
    N = R[R.variant.str.match(fr"^{fam}_\d+$")].groupby(["split", "typ"])[["trades", "per_trade", "day_sum"]].agg(["mean", "std", "max"]).round(2)
    I = R[R.variant == "idea"].set_index(["split", "typ"])[["trades", "per_trade", "day_sum"]]
    I.columns = pd.MultiIndex.from_product([["idea"], I.columns])
    print(fam); print(pd.concat([I, N], axis=1).to_string())

# concentration, found + judged, both day types (and normal only)
print("\nCONCENTRATION")
for typs in (("normal",), ("normal", "expiry")):
    P = pd.concat([T["idea"][(T["idea"].split == sp) & T["idea"].day.isin(sum((DD[(sp, t)] for t in typs), []))] for sp in ("found", "judged")])
    tot = sum(arena.stats(P[P.split == sp], sum((DD[(sp, t)] for t in typs), []))["day_sum"] for sp in ("found", "judged"))
    top = P.sort_values("ret", ascending=False).head(5)
    rem = sum(arena.stats(P[(P.split == sp) & ~P.index.isin(top.index)], sum((DD[(sp, t)] for t in typs), [])).get("day_sum", 0.0) for sp in ("found", "judged"))
    print(typs, "trades", len(P), "day_sum f+j", round(tot, 1), "| top5 rets", top.ret.round(1).tolist(), "| share by sum %", round(100 * top.ret.sum() / tot, 1),
          "| day_sum without top5", round(rem, 1), "| share by removal %", round(100 * (tot - rem) / tot, 1))
    print(top[["day", "split", "side", "i_in", "ret", "why", "dte", "tag", "price"]].to_string(index=False))

# per component, per pricing mode
I = T["idea"]
I["typ"] = np.where(I.dte == 0, "expiry", "normal")
print("\nPER COMPONENT (sum of returns, not compounded)")
print(I.groupby(["split", "typ", "tag"]).ret.agg(["count", "mean", "sum"]).round(2).to_string())
print("\nPER PRICING MODE")
print(I.groupby(["split", "typ", "price"]).ret.agg(["count", "mean", "sum"]).round(2).to_string())
print("\nTIME OF DAY (idea vs null_11), found + judged, normal")
bins = [0, 3600, 7200, 10800, 14400, 18000, 21000]
for nm in ("idea", "null_11"):
    X = T[nm]; X = X[(X.split != "window") & (X.dte != 0)]
    print(nm, X.groupby(pd.cut(X.i_in, bins)).ret.agg(["count", "mean"]).round(2).T.to_string())
