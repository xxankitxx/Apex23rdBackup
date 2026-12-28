"""The engine's in-trade win chance, walk-forward by day (each day scored by a table fitted on earlier days only)."""
import os, sys, json
os.environ["OMP_NUM_THREADS"]="1"; sys.path.insert(0, r"D:\ApexOptions")
import numpy as np
from apex.engine import winchance as W
R = json.load(open(W.ROWS)); T = R.get('trades') or R.get('rows'); days = sorted({t['day'] for t in T}); rows = []
for i, d in enumerate(days):
    if i < 8: continue
    tr = [t for t in T if t['day'] < d]; te = [t for t in T if t['day'] == d]
    m = W._fit_model(tr); a = W._readings(tr); b = W._readings(te)
    if m is None or not b: continue
    g = np.array([x[2] for x in a]); y = np.array([x[0]['won'] for x in a], float); up, dn, flat = y[g > 0].mean(), y[g <= 0].mean(), y.mean()
    # one weight per trade, so that a long trade does not count as many
    for t in te:
        q = [(W._p(m, W._x(t['fam'], gg, mm)), gg) for tt, mm, gg in b if tt is t]
        if not q: continue
        w = float(t['won']); p = np.array([z[0] for z in q]); s = np.array([up if z[1] > 0 else dn for z in q])
        rows.append((d, w, ((p - w) ** 2).mean(), ((s - w) ** 2).mean(), (flat - w) ** 2, p.mean()))
for nm, f in (('all', ''), ('Nov', '2026-11'), ('Dec', '2026-12')):
    r = [x for x in rows if x[0].startswith(f)]; D = sorted({x[0] for x in r})
    pd_ = np.array([[np.mean([x[k] for x in r if x[0] == d]) for k in (2, 3, 4)] for d in D])
    print(nm, 'days', len(D), 'trades', len(r), 'Brier per trade: model %.4f sign-of-gain %.4f flat %.4f' % tuple(np.mean([x[k] for x in r]) for k in (2, 3, 4)),
          '| days model WORSE than flat', int((pd_[:, 0] >= pd_[:, 2]).sum()), 'worse than sign-of-gain', int((pd_[:, 0] >= pd_[:, 1]).sum()), '| said %.1f%% happened %.1f%%' % (100 * np.mean([x[5] for x in r]), 100 * np.mean([x[1] for x in r])))
