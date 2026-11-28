"""run the 3 finalists ONCE each through arena.evaluate (found re-check, judged, window; expiry days), record them,
save their trades, then the combined account (F1 replacing the champion's expiry exits, plus the F2/F3 book) and the
zero-return-null contribution of F2/F3 per split."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, numpy as np
import arena, lab1s
from score import exp_days

F = [("F1_champ_oiexit", "gen_champ_oiexit.py"), ("F2_book_pe", "gen_book_pe.py"), ("F3_book_all", "gen_book_all.py")]
SP = ("found", "judged", "window")
out = []
for name, g in F:
    sv = os.path.join(HERE, f"final_{name}_trades.parquet")
    R = arena.evaluate(os.path.join(HERE, g), name=name, splits=SP, day_types=("expiry",), save=sv)
    arena.record("r2_expiry_book", "FINAL " + name, R, note="finalist, judged and window once each")
    arena.report(R); sys.stdout.flush()
    out.append(R)
R = pd.concat(out, ignore_index=True)
R.to_csv(os.path.join(HERE, "final.csv"), index=False)
C = arena.champion_trades()
T = {n: pd.read_parquet(os.path.join(HERE, f"final_{n}_trades.parquet")) for n, _ in F}
rows = []
for sp in SP:
    days = exp_days(sp)
    Ce = C[C.day.isin(days)]; sc = arena.stats(Ce, days)
    f1 = T["F1_champ_oiexit"]; f1 = f1[f1.day.isin(days)]
    s1 = arena.stats(f1, days)
    rows.append(dict(split=sp, what="champion (cache)", **sc))
    rows.append(dict(split=sp, what="F1 champion + writer-flow exit", **s1, gain_vs_champ=round(s1.get("day_sum", 0) - sc["day_sum"], 1)))
    for n in ("F2_book_pe", "F3_book_all"):
        b = T[n]; b = b[b.day.isin(days)]
        p = arena.stats(arena.pool(Ce, b), days); pn = arena.stats(arena.pool(Ce, b.assign(ret=0.0)), days)
        p1 = arena.stats(arena.pool(f1, b), days)
        rows.append(dict(split=sp, what=f"champion + {n}", **p, gain_vs_champ=round(p["day_sum"] - sc["day_sum"], 1),
                         null_gain=round(pn["day_sum"] - sc["day_sum"], 1), contrib=round(p["day_sum"] - pn["day_sum"], 1)))
        rows.append(dict(split=sp, what=f"F1 + {n}", **p1, gain_vs_champ=round(p1["day_sum"] - sc["day_sum"], 1)))
X = pd.DataFrame(rows)
X.to_csv(os.path.join(HERE, "final_combined.csv"), index=False)
with pd.option_context("display.width", 260, "display.max_columns", 30):
    print(X[[c for c in ("split", "what", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "sessions", "gain_vs_champ", "null_gain", "contrib") if c in X]].to_string(index=False))
