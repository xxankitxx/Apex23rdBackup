"""p4: re-score the found passes after fixing my apool bug (on a day with no champion trade the other families'
trades were not pooled into one position). The apool rows are rebuilt from the saved alone_* trades with
arena.pool; every account variant is unchanged. Then the handover decomposition of p3 (cut trade vs its own ladder)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import p1_run as P1
import hand as H
import arena

pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 500)


def fix(T, V):
    out = [T[~T["var"].str.endswith("_apool")]]
    for name, (kind, fams, R) in V.items():
        if kind != "apool":
            continue
        for (sp, d), g in T[T["var"].isin([f"alone_{f}" for f in fams])].groupby(["split", "day"]):
            a = g[g["var"] == f"alone_{fams[0]}"]
            b = g[g["var"].isin([f"alone_{f}" for f in fams[1:]])]
            if len(a) and len(b):
                P = arena.pool(a, b)
            elif len(b):
                P = arena.pool(b, b.iloc[:0])
            else:
                P = a
            out.append(P.drop(columns=["Index", "_p"], errors="ignore").assign(var=name))
    return pd.concat(out, ignore_index=True)


import p3_found as P3
for tag, V in (("found", P1.variants()), ("found_p3", P3.V)):
    T = pd.read_parquet(os.path.join(H.HERE, f"trades_{tag}.parquet"))
    T = fix(T, V)
    T.to_parquet(os.path.join(H.HERE, f"trades_{tag}_fixed.parquet"))
    S = P1.score(T, V, ["found"])
    S.to_csv(os.path.join(H.HERE, f"score_{tag}_fixed.csv"), index=False)
    keep = [v for v in V if not v.startswith("alone_")]
    X = S[S["var"].isin(keep)]
    cols = ["var", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "gain_vs_champ", "apool_day_sum", "gain_vs_apool", "pt_vs_apool", "hand_exits"]
    print(f"\n===== {tag} (apool fixed)")
    print(X[cols].to_string(index=False))
    for name in V:
        if V[name][0] == "apool" or (tag == "found" and V[name][0] == "acct" and name.split("_")[0] in ("S4", "S5", "S4tlxf300")):
            arena.record(H.THEME, name + "_FIXEDPOOL", S[S["var"] == name].rename(columns={"var": "idea"}),
                         note=f"re-score of {name} ({tag}) after the apool fix; not a new variant")

# decomposition (p3 has nat_ret)
T = pd.read_parquet(os.path.join(H.HERE, "trades_found_p3_fixed.parquet"))
C = T[T.why.str.startswith("HAND")].copy()
C["delta"] = C.ret - C.nat_ret
print("\n-- handed-over trades (found): result when sold vs its own ladder's result")
print(C.groupby(["var", "typ", "fam", "by"]).agg(n=("ret", "size"), sold=("ret", "mean"), own_ladder=("nat_ret", "mean"),
                                                 delta=("delta", "mean"), delta_sum=("delta", "sum")).round(2).to_string())
N_ = T[T.via == "hand"]
print("\n-- trades entered by a handover (found)")
print(N_.groupby(["var", "typ", "fam"]).ret.agg(["count", "mean", "sum"]).round(2).to_string())
for v in ("S4_P_none", "S4_P_hA", "S4_P_hAB", "S4_P_prio", "S5_P_hA"):
    X = T[T["var"] == v]
    print(f"\n-- {v} exit reasons\n", X.groupby(["typ", "why"]).ret.agg(["count", "mean", "sum"]).round(2).to_string())
