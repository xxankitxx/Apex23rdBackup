"""score grid_<split>.parquet the way arena.evaluate does (idea alone and pooled with the champion, per day type) and
log every variant with arena.record (the multiple-testing count)."""
import sys, os, json
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import numpy as np, pandas as pd
import arena, lab1s


def daylists(split):
    days = arena.sessions(split); out = {}
    for typ in ("normal", "expiry"):
        out[typ] = [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
                    and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
    return out


def rows_for(T, name, split, typ, dd, C):
    Tt = T[T.day.isin(dd)] if len(T) else T
    r = dict(idea=name, split=split, days=typ, **arena.stats(Tt, dd))
    Ct = C[C.day.isin(dd)]
    both = arena.pool(Ct, Tt) if len(Tt) else Ct
    sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
    r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
             pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
             pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
    return r


if __name__ == "__main__":
    split = sys.argv[1] if len(sys.argv) > 1 else "found"
    rec = len(sys.argv) > 2 and sys.argv[2] == "record"
    tagf = sys.argv[3] if len(sys.argv) > 3 else ""
    G = pd.read_parquet(f"grid_{split}{tagf}.parquet")
    C = arena.champion_trades(); DL = daylists(split)
    allr = []
    for (en, vn), T in G.groupby(["ent", "var"]):
        typ = "expiry" if en == "exp" else "normal"
        r = rows_for(T, f"{en}:{vn}", split, typ, DL[typ], C)
        allr.append(r)
        if rec:
            arena.record("exits_trend", f"grid{tagf}_{en}_{vn}", pd.DataFrame([r]), note=f"grid{tagf} one-pass ladder grid, found only")
    R = pd.DataFrame(allr)
    R["why_top"] = [G[(G.ent == a.split(':')[0]) & (G["var"] == a.split(':')[1])].why.value_counts().head(3).to_dict() for a in R.idea]
    R.to_csv(f"score_{split}{tagf}.csv", index=False)
    cols = ["idea", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "champ_day_sum", "pooled_gain", "why_top"]
    with pd.option_context("display.width", 300, "display.max_columns", 40, "display.max_colwidth", 60):
        for typ in ("normal", "expiry"):
            print(R[R.days == typ].sort_values("day_sum", ascending=False)[cols].to_string(index=False))
