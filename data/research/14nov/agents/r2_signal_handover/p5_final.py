"""p5: the ONE look at judged and window: finalists F1-F3 and the baselines on the same signals, one pass."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import p1_run as P1
import hand as H
import arena

S4 = P1.SETS["S4"]
V = {f"alone_{f}": ("alone", [f], None) for f in ("champ", "calm", "orb", "xfade", "f3tp")}
V.update({
    "S4_apool": ("apool", S4, None),
    "S4_P_none": ("pacct", S4, {}),
    "S4_fcfs": ("acct", S4, {}),
    "S4_P_prio": ("pacct", S4, {"B": "always", "B_same": True}),
    "S4_P_hAp": ("pacct", S4, {"A": "profit", "A_th": 0.0}),                                  # F1
    "S4_P_hApB": ("pacct", S4, {"A": "profit", "A_th": 0.0, "B": "flat", "B_th": 0.02}),     # F2
    "S4_P_hB": ("pacct", S4, {"B": "flat", "B_th": 0.02}),                                     # F3
})
FIN = ("S4_P_hAp", "S4_P_hApB", "S4_P_hB")
json.dump({k: V[k][1:] for k in FIN}, open(os.path.join(H.HERE, "finalists.json"), "w"), indent=1)

_fs = H.family_signals
H.family_signals = lambda ctx, H1s=(): _fs(ctx, H1s=())          # no scalp families needed here

if __name__ == "__main__":
    sp = ["judged", "window"]
    T, V = P1.run(sp, tag="_final", V=V)
    S = P1.score(T, V, sp)
    S.to_csv(os.path.join(H.HERE, "score_judged_window_final.csv"), index=False)
    cols = ["var", "split", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day",
            "champ_day_sum", "gain_vs_champ", "pt_vs_champ", "apool_day_sum", "gain_vs_apool", "pt_vs_apool", "hand_exits", "via_hand"]
    with pd.option_context("display.width", 300, "display.max_columns", 40, "display.max_rows", 500):
        print(S[[c for c in cols if c in S]].to_string(index=False))
    for name in V:
        arena.record(H.THEME, name + ("" if name in FIN else "_baseline"), S[S["var"] == name].rename(columns={"var": "idea"}),
                     note=("FINALIST, one look at judged+window; " if name in FIN else "baseline on the same signals, judged+window; ") + json.dumps(V[name][1:]))
    C = T[T.why.str.startswith("HAND")].copy()
    if len(C):
        C["delta"] = C.ret - C.nat_ret
        print(C.groupby(["var", "split", "typ", "fam", "by"]).agg(n=("ret", "size"), sold=("ret", "mean"), own_ladder=("nat_ret", "mean"),
                                                                  delta_sum=("delta", "sum")).round(2).to_string())
        N_ = T[T.via == "hand"]
        print(N_.groupby(["var", "split", "typ", "fam"]).ret.agg(["count", "mean", "sum"]).round(2).to_string())
