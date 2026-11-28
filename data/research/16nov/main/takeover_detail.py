import sys, warnings, statistics
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov"); sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\main")
import lab, sim2
warnings.filterwarnings("ignore")
base = lab.account()
r = sim2.run(tier2=["t28_dur20"], takeover=True)
print("take-overs in detail (filler t28_dur20):")
for d in sorted(r):
    tr = r[d]["trades"]
    for i, t in enumerate(tr):
        if str(t.get("reason", "")).startswith("TAKEOVER"):
            nxt = tr[i + 1] if i + 1 < len(tr) else None
            same_key = nxt and nxt["key"] == t["key"]
            same_side = nxt and nxt["rr"] == t["rr"]
            # what the filler trade would have made if left alone
            full = [x for x in lab.books_by_day()[d]["t28_dur20"]["trades"] if x["t_in"] == t["t_in"]][0]
            print(f"  {d} filler {t['rr']} {t['strike']:.0f} held {int((t['t_out']-t['t_in'])/60)} min cut at {t['ret_pct']:+6.1f} % (left alone: {full['ret_pct']:+6.1f} %) -> main {nxt['rr'] if nxt else ''} {nxt['strike'] if nxt else ''} made {nxt['ret_pct'] if nxt else 0:+6.1f} % | same contract {bool(same_key)} same side {bool(same_side)}")
print()
# twin leadership combined with the filler and take-over
for lead in (["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"], ["st15_c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"], ["tp_c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"],
             ["c20_9y"], ["st15_c20_9y"], ["tp_c20_9y"], ["tp_c20_9y", "st15_c20_9y"]):
    for fill in ([], ["t28_dur20"], ["t28_dur20", "t28_fill"]):
        rr = sim2.run(tier1=lead, tier2=fill, takeover=True)
        s = lab.summary(rr); c = lab.compare(rr, base, n_perm=4000, show=False)
        print(f"main {'+'.join(x.replace('c20_','').replace('_9y','') for x in lead):28} fillers {'+'.join(fill) or '-':18} sum {s['sum_pct']:+8.1f} diff {c['sum_diff']:+7.1f} b/w {c['better']}/{c['worse']} p {c['p_signflip']:.2f} wo_best {s['sum_without_best_day']:+7.1f} last5 {sum(list(s['by_day'].values())[-5:]):+6.1f} worst {s['worst_day']:+6.1f} trades {s['trades']} W {s['winners']} L {s['losers']}")
