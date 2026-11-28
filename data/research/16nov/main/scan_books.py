"""Every book as an unconditional filler BEHIND the live pool, and as the leader AHEAD of it: the account effect on the
13 discovery sessions. A first map; conditions come from the agents."""
import json, sys, time, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
warnings.filterwarnings("ignore")
t0 = time.time()
base = lab.account()
sb = lab.summary(base)
bt = lab.books_table()
out = []
for _, r in bt.iterrows():
    b = r["book"]
    if r["account"] or b in lab.LIVE_POOL:
        continue
    row = {"book": b, "family": r["family"]}
    for mode, members in (("behind", lab.LIVE_POOL + [b]), ("ahead", [b] + lab.LIVE_POOL), ("alone", [b])):
        res = lab.account(members=members)
        s = lab.summary(res)
        c = lab.compare(res, base, n_perm=2000, show=False)
        row[mode] = {"sum": s["sum_pct"], "wo_best": s["sum_without_best_day"], "up": s["days_up"], "worst": s["worst_day"], "trades": s["trades"],
                     "winners": s["winners"], "losers": s["losers"], "diff": c["sum_diff"], "better": c["better"], "worse": c["worse"],
                     "p": c["p_signflip"], "last5": round(sum(list(s["by_day"].values())[-5:]), 1), "own": s["owners"].get(b, 0)}
    out.append(row)
json.dump({"baseline": sb, "books": out}, open(r"D:\ApexOptions\data\research\16nov\main\scan_books.json", "w"))
print(f"baseline sum {sb['sum_pct']} wo_best {sb['sum_without_best_day']} last5 {round(sum(list(sb['by_day'].values())[-5:]),1)} trades {sb['trades']} losers {sb['losers']}")
for mode in ("behind", "ahead", "alone"):
    print(f"\n== {mode}: top 14 by sum (diff vs baseline, days better/worse, without best day, last 5 sessions, trades, losers, trades it owns)")
    for r in sorted(out, key=lambda r: -r[mode]["sum"])[:14]:
        m = r[mode]
        print(f"  {r['book']:26} {r['family']:9} sum {m['sum']:+8.1f} diff {m['diff']:+7.1f} b/w {m['better']}/{m['worse']} p {m['p']:.2f} wo_best {m['wo_best']:+7.1f} last5 {m['last5']:+6.1f} trades {m['trades']:3d} losers {m['losers']:3d} owns {m['own']}")
print("\nbooks that improve the account BEHIND the pool:", sum(1 for r in out if r["behind"]["diff"] > 0), "of", len(out))
print("time %.0f s" % (time.time() - t0))
