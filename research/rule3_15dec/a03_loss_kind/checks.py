"""a03 unseen checks: (a) choose on one half, read the other; (b) placebo: rest after a random set of losses of the same size;
(c) the same rules on shadow accounts; (d) the 120 books' paper trades, Leader family and the four live books."""
import json, random, hashlib, time, lk
import numpy as np
R = lk.R; t0 = time.time(); out = {}
rows = [json.loads(l) for l in open(lk.HERE + "/tried.jsonl")]
print("variants so far", len(rows))
# (a)
f = np.array([r["first18"] for r in rows]); l = np.array([r["last18"] for r in rows])
def rk(a): return np.argsort(np.argsort(a))
rho = float(np.corrcoef(rk(f), rk(l))[0, 1]); print("rank agreement first18 vs last18 over all variants:", round(rho, 2))
base = next(r for r in rows if r["name"] == "any loss rest 60")
out["a"] = {"rank_agreement": rho}
for key, other in (("first18", "last18"), ("last18", "first18")):
    top = sorted(rows, key=lambda r: -r[key])[:8]
    print(f"top 8 by {key} -> their {other} (rule 3 as it is: {base[other]/1e5:.1f}L; no rule: {'128.1' if other=='last18' else '25.9'}L)")
    for r in top: print(f"   {r['name'][:60]:60s} {key} {r[key]/1e5:7.1f}L  {other} {r[other]/1e5:7.1f}L  rank in {other}: {int((np.array([x[other] for x in rows]) > r[other]).sum())+1}/{len(rows)}")
    out["a"][key] = [{"name": r["name"], key: r[key], other: r[other]} for r in top]
# (b) placebo
by0, _ = R.run(None)
losses = [(d, x) for d in by0 for x in by0[d] if (x.get("pnl_rs") or 0) <= 0]
fe = [lk.feats(d, x) for d, x in losses]
CAND = {"was up 1%+ then lost": lambda f: f["peak"] is not None and f["peak"] >= 1,
        "was up 1%+ and held under 30 min": lambda f: f["peak"] is not None and f["peak"] >= 1 and f["mins"] < 30,
        "held under 30 min": lambda f: f["mins"] < 30, "trail": lambda f: f["kind"] == "trail", "not stop": lambda f: f["kind"] != "stop"}
for nm, p in CAND.items(): print(f"share of the account's {len(fe)} losses that are '{nm}': {sum(p(f) for f in fe)}")
def rnd(q, seed):
    def pred(f): return (int(hashlib.md5(f"{seed}|{f['ret']:.6f}|{f['mins']:.4f}".encode()).hexdigest()[:8], 16) / 0xffffffff) < q
    return pred
out["b"] = {}
for nm, q, real, kw in (("was up 1%+ then lost, same side, 60", sum(CAND["was up 1%+ then lost"](f) for f in fe) / len(fe), 184.18, {}),
                        ("was up 1%+ and held under 30, same side, 60", sum(CAND["was up 1%+ and held under 30 min"](f) for f in fe) / len(fe), 213.25, {}),
                        ("trail, either side, 60", sum(CAND["trail"](f) for f in fe) / len(fe), 209.19, {"same_side": False})):
    vals = []; refl = []
    for s in range(40):
        row, by, ref, sc = lk.score("p", lk.loss_rule(rnd(q, s), minutes=60, **kw)); vals.append(row["all36"] / 1e7); refl.append((row["ref_losers"], row["ref_winners"]))
    vals = np.array(vals); print(f"PLACEBO {nm}: random {q:.0%} of losses, 40 draws: median {np.median(vals):.1f}cr, best {vals.max():.1f}, worst {vals.min():.1f}; real rule {real}cr beats {int((vals < real).sum())}/40")
    out["b"][nm] = {"q": q, "placebo_cr": [round(float(v), 2) for v in vals], "real_cr": real, "beats": int((vals < real).sum()), "refused_L_W": refl}
json.dump(out, open(lk.HERE + "/checks_ab.json", "w"), indent=1)
lk.save_peaks(); print("secs", round(time.time() - t0))
