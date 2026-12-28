"""Real share held against a price without direction, by group, 40 days drawn again 10,000 times.
Usage: stats.py <name> [filter]     filter: all | clean (without opening range before 09:30 and swings not confirmed)"""
import sys
from lib import *
def groups(c):
    L = c.label.fillna(''); early = c.sec < 1800
    return [('all', np.ones(len(c), bool)), ('support', c.side == 'support'), ('resistance', c.side == 'resistance'),
            ('day high/low', L.str.contains('day ')), ('swing', L.str.contains('swing')), ('opening range', L.str.contains('OR ')), ('previous day', L.str.contains('prior')),
            ('expiry day', c.expday == 1), ('other days', c.expday == 0)]
def line(c, days, rng, col=('nh', 'nb'), B=10000):
    """share held, share without direction, difference and range, resampling days"""
    q = c[c.o.isin(['held', 'broke'])]; g = q.assign(H=(q.o == 'held').astype(float), E=q[col[0]] / (q[col[0]] + q[col[1]]) if col[1] else q[col[0]]).groupby('day')[['H', 'E']].agg(['sum', 'count'])
    H_ = g[('H', 'sum')].reindex(days, fill_value=0).values; E_ = g[('E', 'sum')].reindex(days, fill_value=0).values; N_ = g[('H', 'count')].reindex(days, fill_value=0).values
    W = rng.multinomial(len(days), np.ones(len(days)) / len(days), B).astype(float); n = W @ N_; ok = n > 0
    d = 100 * (W @ (H_ - E_))[ok] / n[ok]; h = 100 * (W @ H_)[ok] / n[ok]
    pt = 100 * (H_ - E_).sum() / N_.sum(); have = N_ > 0; dd = (H_ - E_)[have]
    return dict(n=int(N_.sum()), days=int(have.sum()), real=100 * H_.sum() / N_.sum(), none=100 * E_.sum() / N_.sum(), diff=pt, lo=np.percentile(d, 2.5), hi=np.percentile(d, 97.5),
                slo=np.percentile(d, 100 * .025 / 9), shi=np.percentile(d, 100 - 100 * .025 / 9), rlo=np.percentile(h, 2.5), rhi=np.percentile(h, 97.5), up=int((dd > 0).sum()), sd=d.std())
def show(c, title, col=('nh', 'nb')):
    rng = np.random.default_rng(7); days = sorted(c.day.unique()); out = []
    for nme, k in groups(c):
        r = line(c[np.asarray(k)], days, rng, col); out.append(dict(group=nme, **r))
    t = pd.DataFrame(out); print('\n' + title); print(t.round(2).to_string(index=False)); return t
if __name__ == '__main__':
    pd.set_option('display.width', 220)
    name = sys.argv[1]; c = pd.read_csv(H + f'res_{name}.csv')
    t = show(c, name + ' | no direction = made-up paths, steps from before the contact')
    t.to_csv(H + f'table_{name}.csv', index=False)
    show(c, name + ' | steps from after the contact', ('ah', 'ab'))
    show(c, name + ' | formula', ('f', None))
