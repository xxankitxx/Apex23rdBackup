"""The finalists on three separate sets of days: 30 open, 18 hidden, 471 older; and the same rule on random entries."""
import sys, pickle, numpy as np
sys.path.insert(0, "D:/ApexOptions/research/sweet50"); import bench as B
Z = pickle.load(open(B.HERE + "judged.pkl", "rb")); H = set(Z["hidden"]); O = [d for d in Z["days"] if d not in H]
old = {}
for f in ("old_judged.pkl", "old_learn.pkl"):
    for p, i, n, o, r in pickle.load(open(B.HERE + f, "rb")):
        if isinstance(r, dict): old[(p.split("agent_")[1].split("/")[0], n)] = r
st = lambda r, dd=None: B.stat({d: [B.My(*x) for x in m] for d, m in r.items()}, dd)
dr = lambda r: {d: 100 * (np.prod([1 + x[5] / 100 for x in m]) - 1) for d, m in r.items()}
po = {d: [tuple(x) for x in m] for d, m in B.run(B.pair, "old").items()}; P = Z["pair"]; b = [st(P["all"], O), st(P["all"], H), st(po)]
ok = []; near = 0
for a in Z["M"]:
    for i, (n, how) in enumerate(Z["M"][a]):
        k = (a[6:], n); r = Z["out"][(a, i, "all")]
        if k not in old: continue
        s = [st(r, O), st(r, H), st(old[k])]
        if s[2]["quiet"] > 100: continue
        near += 1
        if all(x["dlost"] < y["dlost"] and x["rate"] < y["rate"] and x["money"] > y["money"] for x, y in zip(s, b)): ok.append((k, how, s, r, i, a))
print("pair-only rules with a fair older test:", near, "| fewer losing days AND lower loss rate AND more money in ALL THREE sets:", len(ok))
rng = np.random.default_rng(3)
def show(n, s): print(f"{n[:46]:46}", " || ".join(f"days lost {x['dlost']:3}/{x['dlost']+x['dwon']:3} trades {x['lost']:3}/{x['n']:4} {x['rate']:3.0f} % Rs {x['money']:+5.2f} worst {x['worst']:+.0f}" for x in s))
show("LIVE PAIR", b)
for k, how, s, r, i, a in sorted(ok, key=lambda q: q[2][2]["dlost"] / 263 + q[2][1]["dlost"] / 6 - q[2][2]["money"] / 10):
    show(k[0] + ": " + k[1], s); x, y = dr(old[k]), dr(po); df = np.array([x[d] - y[d] for d in y]); q = [rng.choice(df, len(df)).mean() for _ in range(4000)]
    x2, y2 = dr(r), dr(P["all"]); d2 = np.array([x2[d] - y2[d] for d in y2]); q2 = [rng.choice(d2, len(d2)).mean() for _ in range(4000)]; u = Z["out"][(a, i, "luck")]; l = st(u); lp = st(P["luck"])
    print(f"      gain a day over the pair: older {df.mean():+.2f} % (90 % range {np.percentile(q,5):+.2f} to {np.percentile(q,95):+.2f}), recent 48 {d2.mean():+.2f} ({np.percentile(q2,5):+.2f} to {np.percentile(q2,95):+.2f}) | on random entries: days lost {l['dlost']} against {lp['dlost']}, Rs {l['money']:+.2f} against {lp['money']:+.2f}\n      {how[:420]}")
