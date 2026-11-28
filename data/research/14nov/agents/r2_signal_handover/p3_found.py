"""p3 (found only): the handover rules on arena.pool's own semantics. Round 1's pool takes each family's trades as it
trades ALONE (a family's own trade, even one the pool then drops, blocks its later signals: a 'phantom' trade).
p1 showed that this alone is worth +145 on found normal days against an account that lets a blocked family fire
again (S4_fcfs 573 vs S4_apool 718): repeated fades of a stretch that keeps stretching lose. So here every family
offers only the signals it takes when alone, and the handover rules act on those. With no rules this IS arena.pool
(checked: S4_P_none == S4_apool). Cut trades keep their own ladder's result (nat_ret) for the decomposition."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import p1_run as P1
import hand as H
import arena

R = {
    "none": {},
    "prio": {"B": "always", "B_same": True},
    "hA": {"A": "always"},
    "hAp": {"A": "profit", "A_th": 0.0},
    "hB": {"B": "flat", "B_th": 0.02},
    "hAB": {"A": "always", "B": "flat", "B_th": 0.02},
    "hApB": {"A": "profit", "A_th": 0.0, "B": "flat", "B_th": 0.02},
}
V = {f"alone_{f}": ("alone", [f], None) for f in ("champ", "calm", "orb", "xfade", "f3tp")}
for s, fams in P1.SETS.items():
    V[f"{s}_apool"] = ("apool", fams, None)
    for r, rr in R.items():
        V[f"{s}_P_{r}"] = ("pacct", fams, rr)
V["S4_P_hB_bm5"] = ("pacct", P1.SETS["S4"], {"B": "flat", "B_th": -0.05})
V["S4_P_hAB_b5"] = ("pacct", P1.SETS["S4"], {"A": "always", "B": "flat", "B_th": 0.05})
V["S4_P_hAxB"] = ("pacct", P1.SETS["S4"], {"A": "exit", "B": "flat", "B_th": 0.02})
V["S4_P_hAp5"] = ("pacct", P1.SETS["S4"], {"A": "profit", "A_th": 0.05})

if __name__ == "__main__":
    T, V = P1.run(["found"], tag="_p3", V=V)
    S = P1.score(T, V, ["found"])
    S.to_csv(os.path.join(H.HERE, "score_found_p3.csv"), index=False)
    cols = ["var", "split", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day",
            "champ_day_sum", "gain_vs_champ", "apool_day_sum", "gain_vs_apool", "pt_vs_apool", "hand_exits", "via_hand"]
    with pd.option_context("display.width", 300, "display.max_columns", 40, "display.max_rows", 500):
        print(S[[c for c in cols if c in S]].to_string(index=False))
    for name in V:
        if name.startswith(("alone_", "S2_apool", "S4_apool", "S5_apool")):
            continue                       # already logged by p1 (same numbers)
        Rr = S[S["var"] == name].rename(columns={"var": "idea"})
        arena.record(H.THEME, name, Rr, note="p3 pool-semantics handover account (found only); " + json.dumps(V[name][1:]))
