"""finalists, evaluated ONCE on judged (one pass, sweep.evaluate_many = arena.run_day/stats/pool) and ONCE on window
(arena.evaluate itself), with a code-equivalence check of evaluate_many against arena.evaluate on window."""
import sys
sys.path.insert(0, "D:/ApexOptions/data/research/14nov/agents/gamma_rent")
sys.path.insert(0, "D:/ApexOptions/data/research/14nov/work")
import pandas as pd, arena, sweep
G = "D:/ApexOptions/data/research/14nov/agents/gamma_rent/"
F = {"F1_rent_trend": G + "gen_rent_trend.py", "F2_fade60_rent": G + "gen_fade60_rent.py", "F3_exp_rent_wide": G + "gen_exp_rent_wide.py"}
which = sys.argv[1]
if which == "window":
    allR = []
    for k, p in F.items():
        R = arena.evaluate(p, name=k, splits=("window",), save=G + f"final_window_{k}.parquet")
        arena.record("gamma_rent", k + "@window", R, "finalist, window, arena.evaluate")
        arena.report(R); allR.append(R)
    pd.concat(allR).to_csv(G + "final_window.csv", index=False)
    chk = sweep.evaluate_many({"F1_rent_trend": arena.load_gen(F["F1_rent_trend"])}, split="window", record=False)
    a = allR[0][["days", "trades", "day_sum", "pooled_day_sum"]].to_numpy().tolist()
    b = chk["F1_rent_trend"][["days", "trades", "day_sum", "pooled_day_sum"]].to_numpy().tolist()
    print("equivalence evaluate_many vs arena.evaluate (window, F1):", a == b, a, b)
else:
    out = sweep.evaluate_many({k: arena.load_gen(p) for k, p in F.items()}, split="judged", note="finalist, judged",
                              save_trades=G + "final_judged_trades.parquet")
    R = sweep.show(out)
    R.to_csv(G + "final_judged.csv", index=False)
