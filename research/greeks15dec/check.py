import json, os, pickle, sys, random
import numpy as np
import filters as Fm
R, K, FE = Fm.R, Fm.K, Fm.FE
F = json.load(open('filters.json')); m = lambda v: f"{v/1e7:.2f}cr" if v >= 1e7 else f"{v/1e5:.2f}L"
print("days-to-expiry and decay rows:")
for o in F:
    if o['reading'] in ('dte', 'theta_pct_min') and o['scope'] == 'all four':
        print(f"  {o['reading']:14s} {'<' if o['low'] else '>'}p{o['pct']} thr {o['thr']:7.3f} L{o['all36']['lost']}/{o['all36']['trades']} {m(o['all36']['end_rs'])} live {o['live10']['end_rs']:,} f18 {m(o['first18']['end_rs'])} l18 {m(o['last18']['end_rs'])} costs {m(o['real_costs']['end_rs'])} ref {o['ref_all']}")
# by whole days to expiry: account trades and all books
acc = Fm.ACC
print("\nby days to expiry (account | all 120 books):  n, lost %, avg %, wins of 20 %+")
allf = list(FE.values())
for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 8)):
    a = [f for f in acc if lo <= f['dte'] < hi]; g = [f for f in allf if lo <= f['dte'] < hi]
    days = len({f['day'] for f in a})
    if a: print(f"  {lo}-{hi} days: {len(a):3d} trades on {days} days, lost {100*np.mean([f['ret']<=0 for f in a]):4.1f} %, avg {np.mean([f['ret'] for f in a]):6.2f} %, big {sum(f['ret']>=20 for f in a):2d} | {len(g):5d}, lost {100*np.mean([f['ret']<=0 for f in g]):4.1f} %, avg {np.mean([f['ret'] for f in g]):5.2f} %")
# inside one days-to-expiry band, does decay still separate? (decay beyond the calendar)
print("\nwithin each days-to-expiry band, slow-decay half vs fast-decay half (account): lost %, avg %")
for lo, hi in ((0, 1), (1, 3), (3, 5), (5, 8)):
    a = [f for f in acc if lo <= f['dte'] < hi]
    if len(a) < 12: continue
    md = np.median([f['theta_pct_min'] for f in a]); s = [f for f in a if f['theta_pct_min'] > md]; q = [f for f in a if f['theta_pct_min'] <= md]
    print(f"  {lo}-{hi}: slow {len(s)} lost {100*np.mean([f['ret']<=0 for f in s]):.0f} % avg {np.mean([f['ret'] for f in s]):.2f} | fast {len(q)} lost {100*np.mean([f['ret']<=0 for f in q]):.0f} % avg {np.mean([f['ret'] for f in q]):.2f}")
# placebo: refuse each signal with a fixed chance so that about as many are refused
random.seed(7); keys = {}
def coin(p):
    def rule(day, trig, m_, t, closed, ctx):
        k = (day, m_["book"], round(float(t["t_in"])))
        if k not in keys: keys[k] = random.random()
        return "coin" if keys[k] < p else None
    return rule
res = []
for i in range(120):
    keys.clear(); by, ref = R.run(coin(0.17)); sc = K.evaluate(by); res.append((sc["all36"]["end_rs"], sc["all36"]["lost"], len(ref), sc["first18"]["end_rs"] > 2588253 and sc["last18"]["end_rs"] > 12813991))
e = np.array([r[0] for r in res]); print(f"\nplacebo (coin-toss refusals, avg {np.mean([r[2] for r in res]):.0f} refused): median {m(np.median(e))}, beat today {100*np.mean(e>33.9132844e7):.0f} %, beat 153 cr {100*np.mean(e>153.17e7):.1f} %, beat 110 cr {100*np.mean(e>110.26e7):.1f} %, both halves {100*np.mean([r[3] for r in res]):.0f} %, median lost {np.median([r[1] for r in res]):.0f}")
json.dump({"placebo": res}, open('placebo.json', 'w'))
# save the candidates in full
os.makedirs('own', exist_ok=True)
v_all = lambda n, books=None: np.array([f[n] for f in acc if (not books or f['book'] in books)], float)
L = ("ts_c20_9y",)
CANDS = [("four", "Today's four, no filter", None),
         ("slow_decay_p85", "Refuse when the option loses under 0.020 % of its price a minute (slowest 15 %)", Fm.make("theta_pct_min", float(np.percentile(v_all("theta_pct_min"), 85)), False)),
         ("leader_iv_low_p35", "Leader only: refuse when implied volatility is under 16.6", Fm.make("iv", float(np.percentile(v_all("iv", L), 35)), True, L)),
         ("leader_iv_low_p15", "Leader only: refuse when implied volatility is under 14.5", Fm.make("iv", float(np.percentile(v_all("iv", L), 15)), True, L)),
         ("breakeven_low_p15", "Refuse when the index needs under 0.078 points a minute to cover time decay", Fm.make("breakeven_pts_min", float(np.percentile(v_all("breakeven_pts_min"), 15)), True)),
         ("dte_high_p75", "Refuse when more than about 5 days remain to expiry", Fm.make("dte", float(np.percentile(v_all("dte"), 75)), False))]
for nm, how, rule in CANDS:
    by, ref = R.run(rule); sc = R.save('own', nm, by, how, ref); a = sc["all36"]
    print(f"{nm:20s} L{a['lost']}/{a['trades']} {m(a['end_rs'])} live {sc['live10']['end_rs']:,} nobig {m(sc['no_big_days']['end_rs'])} fall {a['deepest_fall_pct']:.0f} ref L{sum(r['ret_pct']<=0 for r in ref)} W{sum(r['ret_pct']>0 for r in ref)} big{sum(r['ret_pct']>=20 for r in ref)} days refused on: {len({r['day'] for r in ref})}")
