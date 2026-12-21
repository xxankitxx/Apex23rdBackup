import json, time, lk
import numpy as np
R = lk.R; t0 = time.time(); out = {}
print(R.ACCTS)
up1 = lambda f: f["peak"] is not None and f["peak"] >= 1
CAND = [("no rule", None), ("rule 3 as it is (any loss, same side, 60)", lk.loss_rule(lambda f: True)),
        ("was up 1%+ then lost, same side, 60", lk.loss_rule(up1)),
        ("was up 1%+ and held under 30 min, same side, 60", lk.loss_rule(lambda f: up1(f) and f["mins"] < 30)),
        ("held under 30 min, same side, 60", lk.loss_rule(lambda f: f["mins"] < 30)),
        ("not ended by stop, same side, 60", lk.loss_rule(lambda f: f["kind"] != "stop")),
        ("trail-exit loss, either side, 60", lk.loss_rule(lambda f: f["kind"] == "trail", same_side=False)),
        ("trail-exit loss, either side, 30", lk.loss_rule(lambda f: f["kind"] == "trail", same_side=False, minutes=30))]
out["shadow"] = {}
for nm, pol in R.ACCTS:
    if pol in (None, "", "regime"): continue
    print("ACCOUNT", nm, pol); out["shadow"][nm] = []
    for cn, rule in CAND:
        try:
            row, by, ref, sc = lk.score(cn, rule, policy=pol)
        except Exception as e:
            print("  failed", cn, repr(e)[:100]); break
        print("  " + lk.show(row)[:190]); out["shadow"][nm].append(row)
json.dump(out, open(lk.HERE + "/checks_shadow.json", "w"), indent=1)
# (d) paper trades of the 120 books
rows = json.load(open(lk.HERE + "/describe_books.json")); L = [r for r in rows if not r["afterwin"] and r["peak"] is not None]
def st(name, rs):
    if len(rs) < 5: print(f"{name:52s} n={len(rs)}"); return
    n = np.array([r["next"] for r in rs]); print(f"{name:52s} n={len(n):5d} days {len({r['day'] for r in rs}):2d} next lost {100*(n<=0).mean():5.1f}% avg {n.mean():6.2f}% big {100*(n>=20).mean():4.1f}%")
for fam in ("ALL 120 books", "Leader", "noise_brk", "Pullback"):
    S = L if fam.startswith("ALL") else [r for r in L if r["fam"] == fam]
    print(fam); st("  loss was up 1%+ first", [r for r in S if r["peak"] >= 1]); st("  loss never up 1%", [r for r in S if r["peak"] < 1])
    st("  up 1%+ and held under 30 min", [r for r in S if r["peak"] >= 1 and r["mins"] < 30]); st("  ended by trail", [r for r in S if r["kind"] == "trail"]); st("  not trail", [r for r in S if r["kind"] != "trail"])
lk.save_peaks(); print("secs", round(time.time() - t0))
