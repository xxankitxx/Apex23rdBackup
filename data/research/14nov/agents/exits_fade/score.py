"""score the grid with arena.stats / arena.pool exactly as arena.evaluate does (same day lists, same champion pooling),
and log every (stream, ladder) to the multiple-testing record (arena.record) when run with --record."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work'); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import arena, lab1s

THEME = "exits_fade"


def daylist(split, typ):
    return [d for d in arena.sessions(split) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def rows_for(Tv, name, split, C, DL):
    rows = []
    for typ in ("normal", "expiry"):
        dd = DL[typ]
        Tt = Tv[Tv.day.isin(dd)] if len(Tv) else Tv
        r = dict(idea=name, split=split, days=typ, **arena.stats(Tt, dd))
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt.drop(columns=[c for c in ("stream", "var") if c in Tt], errors="ignore")) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r.update(champ_trades=sc.get("trades", 0), champ_day_sum=sc.get("day_sum", 0), champ_winners=sc.get("winners"),
                 pooled_trades=sb.get("trades", 0), pooled_day_sum=sb.get("day_sum", 0), pooled_winners=sb.get("winners"),
                 pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
        rows.append(r)
    return pd.DataFrame(rows)


def main(split="found", record=False, src=None):
    T = pd.read_parquet(src or os.path.join(HERE, f"grid_{split}.parquet"))
    C = arena.champion_trades()
    DL = {typ: daylist(split, typ) for typ in ("normal", "expiry")}
    out = []
    for (sn, vn), Tv in T.groupby(["stream", "var"]):
        R = rows_for(Tv, f"{sn}:{vn}", split, C, DL)
        if record:
            arena.record(THEME, f"{sn}:{vn}", R, note=f"grid on {split}: fade stream {sn}, exit ladder {vn} (grid.py)")
        out.append(R)
    R = pd.concat(out, ignore_index=True)
    R.to_csv(os.path.join(HERE, f"score_{split}.csv"), index=False)
    return R


if __name__ == "__main__":
    R = main(sys.argv[1] if len(sys.argv) > 1 else "found", "--record" in sys.argv)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    cols = ["idea", "days", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "days_up", "worst_day", "champ_day_sum", "pooled_day_sum", "pooled_gain"]
    for typ in ("normal", "expiry"):
        print(f"\n=== {typ}")
        print(R[R.days == typ].sort_values("day_sum", ascending=False)[cols].to_string(index=False))
