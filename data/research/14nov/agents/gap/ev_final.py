"""ONE evaluation on judged and window, after tuning: the finalist (revgap tag) and its control (contgap tag)."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import pandas as pd, arena, lab1s
here = "D:/ApexOptions/data/research/14nov/agents/gap"
g = "gen_gapgo_tagged"
save = os.path.join(here, f"trades_{g}_jw.parquet")
R = arena.evaluate(os.path.join(here, g + ".py"), name=g, splits=("judged", "window"), save=save)
arena.record("gap", g + " [FINAL judged+window]", R, "finalist gen_revgap = tag revgap; control = tag contgap; evaluated once")
arena.report(R); R.to_csv(os.path.join(here, f"R_{g}_jw.csv"), index=False)
T = pd.read_parquet(save); C = arena.champion_trades()
rows = []
for sp in ("judged", "window"):
    days = arena.sessions(sp)
    for typ in ("normal", "expiry"):
        dd = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
              and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
        for tag in ("revgap", "contgap"):
            Tt = T[T.day.isin(dd) & (T.tag == tag)]
            Ct = C[C.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            s = arena.stats(Tt, dd); sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
            rows.append(dict(idea=tag, split=sp, days=typ, **s, champ_day_sum=sc.get("day_sum", 0), pooled_day_sum=sb.get("day_sum", 0),
                             pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1), pooled_trades=sb.get("trades", 0)))
S = pd.DataFrame(rows)
arena.record("gap", "gen_revgap [FINAL judged+window, tag subset]", S, "gen_revgap numbers = revgap-tag subset of the one evaluation")
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
print(S.to_string(index=False)); S.to_csv(os.path.join(here, "S_final_tags.csv"), index=False)
print(T[T.tag == "revgap"][["day", "split", "side", "ret", "why", "price"]].to_string(index=False))
