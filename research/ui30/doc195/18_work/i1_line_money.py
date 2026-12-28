"""Two closing numbers: (1) hold share when the price stands ON the line; (2) how far above the ruler the chance must be before a quick trade on a hold pays spread and charges."""
from lib18 import *
t = load(); A = np.load(H + 'add.npz'); r = np.random.default_rng(21); V = []; DD = []
for f in sorted(os.listdir(H + 'ord')): q = np.load(H + 'ord/' + f); V.append(q['v']); DD += [f[:-4]] * len(q['v'])
V = np.concatenate(V); DD = np.array(DD); C = 'start sup pe exp D line width contact_s res held z u last rms1 nifty toward10 usual10 sec'.split(); c = {k: i for i, k in enumerate(C)}; k = V[:, c['res']] > 0; V, DD = V[k], DD[k]
un = np.load(H + 'unseen.npz'); S = {'real lines, 40 days': (t['K_day'], t['K_y'], t['K_X'][:, 0], t['K_X'][:, 1], t['K_X'][:, 11], A['rms1']), 'ordinary lines, 40 days': (DD, V[:, c['held']], V[:, c['z']], V[:, c['u']], V[:, c['last']], V[:, c['rms1']]), 'ordinary lines, 6 other days': (un['d'], *un['v'].T)}
def sh(d, y, m):
    u, ix = np.unique(d[m], return_inverse=True); a, n = np.bincount(ix, y[m]), np.bincount(ix); w = r.integers(0, len(u), (10000, len(u))); s = 100 * a[w].sum(1) / n[w].sum(1); return f'{100*y[m].mean():.1f} ({np.quantile(s,.025):.1f} to {np.quantile(s,.975):.1f}), {m.sum()} visits'
for nm, (d, y, z, u, last, rms) in S.items():
    p = z + last / 2; print(nm); [print(f'   {t_:38s}', sh(d, y, m)) for t_, m in (('on the line (within a quarter width)', np.abs(p) < .25), ('half to one width before it', (p >= .5) & (p < 1)), ('half to one width past it', (p <= -.5) & (p > -1)))]
    ru = np.clip(.5 + p / (4 + u + 1.5 * rms), 0, 1); print('    ruler says on the line', round(100 * ru[np.abs(p) < .25].mean(), 1))
w = t['K_width']; sp = t['K_X'][:, 1] * w; mid = A['V'][:, 22]; ch = mid * (2 * 1.18 * .0003563 + .0015 + .00003) + 2 * 1.18 * 20 / 1755; need = 100 * (sp + ch) / (4 * w + sp)
print('\nmiddle values: option price', round(np.median(mid), 1), 'zone width Rs', round(np.median(w), 2), 'spread', round(np.median(sp), 2), 'charges a unit, both ways', round(np.median(ch), 2), '| points above the ruler needed: middle', round(np.median(need), 1), 'half of visits between', np.round(np.quantile(need, [.25, .75]), 1), '| visits where 5 points would do', round(100 * (need <= 5).mean(), 2), '%, 10 points', round(100 * (need <= 10).mean(), 1), '%')
