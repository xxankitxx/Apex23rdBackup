"""s17: final numbers for the two proposals, and their robustness to the pool they sit behind
(the five live books; c20_9y alone; the two twins docs/64 liked)."""
import sys, json
from harness import *
import harness
book = "spot_dc12_t12"
fQ = lambda w, trig, taken: w["rv_ratio"] < 1.0
fQN = lambda w, trig, taken: w["rv_ratio"] < 1.0 and (w["dte"] == 0 or bool(w["day_before_expiry"]))
fQ9 = lambda w, trig, taken: w["rv_ratio"] < 0.9
out = {}
for nm, f in (("P1 quiet retest (rv_ratio<1.0)", fQ), ("P2 quiet retest, last two sessions of the contract", fQN), ("P1b quiet retest (rv_ratio<0.9)", fQ9)):
    row, r = run([book], {book: f}, n_perm=20000)
    print(fmt(nm, row)[:330])
    print("     new by day:  " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in row["by_day"].items()))
    print("     diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in row["by_day_diff"].items()))
    print(f"     account trades {row['trades']} W {row['W']} L {row['L']} win rate {row['W'] / row['trades']:.3f}; added {row['add_n']} W {row['add_W']} L {row['add_L']}; last five sessions {row['last5']:+.1f} (base +10.6)")
    out[nm] = row
print("\nbehind other pools:")
for pool in (["c20_9y"], ["tp_c20_9y"], ["st15_c20_9y"], ["c20_9y", "c20_9s", "c20_9v", "c20_9x", "c20_9t"]):
    b = lab.account(members=pool)
    sb = lab.summary(b)
    for nm, f in (("P1", fQ), ("P2", fQN)):
        r = lab.account(members=pool + [book], admit=make_admit({book: f}))
        s = lab.summary(r)
        c = lab.compare(r, b, show=False, n_perm=5000)
        d = list(c["by_day"].values())
        add = [t for x in r for t in r[x]["trades"] if t["src"] == book]
        print(f"   pool {'+'.join(pool)[:28]:28s} base {sb['sum_pct']:+8.1f} -> {nm} {s['sum_pct']:+8.1f}  d {c['sum_diff']:+7.1f} (without best diff {sum(d) - max(d):+7.1f}) b/w {c['better']}/{c['worse']} p {c['p_signflip']:.3f}; added {len(add)} W {sum(1 for t in add if t['pnl_rs'] > 0)} sum {sum(t['ret_pct'] for t in add):+.1f}")
json.dump(out, open("s17_final.json", "w"), indent=1)
