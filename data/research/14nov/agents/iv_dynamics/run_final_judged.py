"""finalists on the judged half, ONCE, after tuning. Only judged sessions whose minute history has been downloaded by
now can produce trades (the IV inputs exist nowhere else); stats are over those sessions (normal days)."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics")
import pandas as pd, arena, lab1s
P = r"D:\ApexOptions\data\research\14nov\agents\iv_dynamics"
days = [d for d in arena.sessions("judged") if arena.has_wx(d) and not arena.is_expiry(d) and d in lab1s.meta()]
print("judged normal sessions with minute history:", len(days), days)
F = {"F1 ivconf ZT.40 A.10": "ivconf_f1.py", "F2 ivconf ZT.40 A.10 from 12:15": "ivconf_f2.py", "F3 demand ZT.40 A.10 OR VP1.6": "ivconf_f3.py"}
G = {k: arena.load_gen(os.path.join(P, v)) for k, v in F.items()}
TT = {k: [] for k in F}
for d in days:
    ctx = arena.context(d)
    if ctx is None:
        continue
    for k, g in G.items():
        TT[k] += arena.run_day(ctx, g(ctx) or [])
C = arena.champion_trades()
# the cached champion was priced on the model where no minute history existed when it was built: re-price it on these days the same way
CH = []
gc = arena.load_gen(r"D:\ApexOptions\data\research\14nov\work\gen_champion.py")
for d in days:
    CH += arena.run_day(arena.context(d), gc(arena.context(d)) or [])
Ct = pd.DataFrame(CH)
rows = []
for k in F:
    T = pd.DataFrame(TT[k])
    r = dict(idea=k, split="judged (covered days)", days="normal", **arena.stats(T, days))
    both = arena.pool(Ct, T) if len(T) else Ct
    sc, sb = arena.stats(Ct, days), arena.stats(both, days)
    r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"), pooled_trades=sb.get("trades", 0),
             pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"), pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
    R = pd.DataFrame([r])
    arena.record("iv_dynamics", k + " [JUDGED, final, once; covered days only]", R, f"judged sessions with minute history at run time: {len(days)}; champion re-priced on real IV there")
    rows.append(R)
    if len(T):
        T.to_parquet(os.path.join(P, "final_judged_" + F[k].replace(".py", ".parquet")))
R = pd.concat(rows); arena.report(R); R.to_csv(os.path.join(P, "final_judged.csv"), index=False)
