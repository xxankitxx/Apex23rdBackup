"""s06: (1) the fast path reproduces the SQ2 class trade for trade; (2) SQ2's neighbourhood: is the default setting on
a plateau or on a spike? One setting changed at a time and the 3 x 3 grid of box length x tightness.
Every setting is reported; the default is the one written before any result (ideas.py / ideas2.py)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import runlib as R
import slim
import vec

ref = R.load("out_s04_v2.pkl")["sq2"]
PS = {d: vec.prep(d) for d in slim.days()}
for d, P in PS.items():
    R.EXPIRY_OF[d] = P["L"].expiry


def run(**kw):
    rearm = kw.pop("REARM", 900)
    return {d: vec.seq(P, vec.sq2_events(P, **kw)[0], rearm=rearm) for d, P in PS.items()}


base = run()
same = all([(t["i_in"], t["i_out"], round(t["ret"], 6)) for t in base[d]] == [(t["i_in"], t["i_out"], round(t["ret"], 6)) for t in ref[d]] for d in ref)
print("(1) fast path equals the class on all 12 sessions:", same, sum(len(v) for v in base.values()), "trades")
if not same:
    for d in ref:
        a = [(t["t_in"], t["side"], round(t["ret"], 1)) for t in base[d]]
        b = [(t["t_in"], t["side"], round(t["ret"], 1)) for t in ref[d]]
        if a != b:
            print("  ", d, "fast", a, "| class", b)

print("\n(2) neighbourhood (default: W 900, G 60, C 0.6, M0 0.0015, BUF 1.0, REARM 900)")
sets = [dict()]
sets += [dict(W=w, C=c) for w in (600, 900, 1200) for c in (0.5, 0.6, 0.7) if not (w == 900 and c == 0.6)]
sets += [dict(M0=m) for m in (0.0, 0.001, 0.002, 0.003)]
sets += [dict(G=g) for g in (30, 120)]
sets += [dict(BUF=b) for b in (0.5, 2.0, 3.0)]
sets += [dict(REARM=r) for r in (600, 1800)]
sets += [dict(C=c) for c in (0.4, 0.8, 1.0, 9.9)]
out = {}
for kw in sets:
    tr = run(**dict(kw))
    s = R.stats(tr)
    name = "default" if not kw else " ".join(f"{k}={v}" for k, v in kw.items())
    out[name] = tr
    pl, c, _ = R.pooled(tr, "a15_x", show=False)
    print(f"{name:<16} trades {s['n']:3d} days {s['days']:2d} up {s['days_up']:2d} win {100 * s['wins'] / max(s['n'], 1):3.0f} % mean {s['mean']:+5.2f} "
          f"day-sum {s['dsum']:+7.1f} w/o best {s['dsum_xbest']:+7.1f} normal {s['norm']:+7.1f} expiry {s['exp']:+7.1f} | "
          f"pooled diff {c['sum_diff']:+7.1f} (better {c['better']}, worse {c['worse']}) took {pl['mine_n']}", flush=True)
R.save(out, "out_s06_scan.pkl")
