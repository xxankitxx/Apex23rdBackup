"""s03: detail behind the single-filler table.
 (1) when the live account trades (hour x expiry), (2) entry types (`why`) of idle-start trades per family,
 (3) |delta| at entry of every candidate filler book (the owner's floor is 0.52),
 (4) for a few fillers: the per-day difference, the filler trades taken, and each displaced c20 trade with the filler
     trade that was holding when it triggered.

    py -3.13 -B data/research/16nov/agents/a10_idle/s03_detail.py [book ...]
"""
import os
import re
import sys

import pandas as pd

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)


def sod(t):
    return (t + 19800) % 86400


def hhmm(t):
    s = int(sod(t))
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}"


def why_kind(w):
    w = str(w or "")
    m = re.match(r"[A-Za-z0-9_\-]+", w)
    return (m.group(0) if m else w)[:24]


def main():
    base = lab.account()
    rows = [{"day": d, "exp": d in lab.EXPIRY, "hour": int(sod(t["trigger_t"]) // 3600), "ret": t["ret_pct"], "hold_min": (t["t_out"] - t["trigger_t"]) / 60}
            for d in base for t in base[d]["trades"]]
    a = pd.DataFrame(rows)
    print("(1) LIVE ACCOUNT TRADES by hour of trigger")
    print(a.groupby(["exp", "hour"]).agg(n=("ret", "size"), mean=("ret", "mean"), sum=("ret", "sum"), win=("ret", lambda v: (v > 0).mean()),
                                         hold=("hold_min", "median"), days=("day", "nunique")).round(2).to_string())

    it = pd.read_parquet(os.path.join(HERE, "idle_trades.parquet"))
    it = it[~it.book.isin(lab.LIVE_POOL)]
    it["kind"] = it["why"].map(why_kind)
    print("\n(2) ENTRY TYPES of idle-start trades, families with a positive idle mean in s01 (per family x kind x expiry)")
    for fam in ("t28", "lvl", "edge", "apex", "spot", "fade", "thrust", "gen2_p", "gen2_n", "gen2_s"):
        x = it[(it.family == fam) & it.idle]
        g = x.groupby(["expiry_day", "kind"]).agg(n=("ret_pct", "size"), books=("book", "nunique"), days=("day", "nunique"), win=("win", "mean"),
                                                  mean=("ret_pct", "mean"), hold_med=("hold_s", "median"),
                                                  overlap=("n_overlap_c20", lambda v: (v > 0).mean()))
        print(f"-- {fam}")
        print(g.round(2).to_string())

    print("\n(3) |delta| at entry, all trades of each non-live book: share below 0.52 (the owner's floor) and below 0.50")
    df = lab.trades()
    df = df[~df.family.isin(["account", "raw"])]
    df["ad"] = df.delta_in.abs()
    g = df.groupby("book").agg(family=("family", "first"), n=("ad", "size"), known=("ad", "count"), med=("ad", "median"),
                               lt52=("ad", lambda v: (v < 0.52).mean()), lt50=("ad", lambda v: (v < 0.50).mean()), mn=("ad", "min"))
    print(g[g.lt52 > 0.02].round(3).sort_values("lt52", ascending=False).to_string())
    g.to_csv(os.path.join(HERE, "delta_floor.csv"))

    books = sys.argv[1:] or ["t28_dur20", "t28_fill", "lvl_trail_rx_be", "p02_top1", "spot_dc12_t12_1130"]
    for b in books:
        new = lab.account(members=lab.LIVE_POOL + [b])
        print(f"\n(4) ===== filler {b}")
        lab.summary(new, show=True)
        lab.compare(new, base)
        for d in sorted(new):
            ft = [t for t in new[d]["trades"] if t["src"] == b]
            trig_new = {round(t["trigger_t"]) for t in new[d]["trades"] if t["src"] != b}
            disp = [t for t in base[d]["trades"] if round(t["trigger_t"]) not in trig_new]
            if not ft and not disp:
                continue
            print(f"  {d}{' E' if d in lab.EXPIRY else ''}: filler trades {len(ft)}, sum {sum(t['ret_pct'] for t in ft):+.1f} | "
                  + " ".join(f"{hhmm(t['trigger_t'])}-{hhmm(t['t_out'])}{t['rr'][0]}{t['ret_pct']:+.0f}" for t in ft))
            for t in disp:
                holder = [f for f in new[d]["trades"] if f["trigger_t"] <= t["trigger_t"] < f["t_out"]]
                h = holder[0] if holder else None
                print(f"      displaced c20 {t['src']} {hhmm(t['trigger_t'])}-{hhmm(t['t_out'])} {t['rr']} {t['ret_pct']:+.1f} %"
                      + (f"   <- held by {h['src']} {hhmm(h['trigger_t'])}-{hhmm(h['t_out'])} {h['rr']} {h['ret_pct']:+.1f} %" if h else "   <- sequence shift"))


if __name__ == "__main__":
    main()
