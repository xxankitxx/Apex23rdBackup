"""195E and 195K once, as small number tables (own reading of the readings the document describes)."""
from lib18 import *
t0 = time.time()
E = list(csv.DictReader(open(D + '195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv', encoding='utf-8-sig')))
K = list(csv.DictReader(open(D + '195K_AT_CONTACT_25DEC.csv', encoding='utf-8-sig')))
F = lambda r, k: float(r[k]) if r[k] != '' else np.nan
out = {}
c = [r for r in E if r['outcome'] in ('held', 'broke')]
out['E_day'] = np.array([r['session'] for r in c]); out['E_y'] = np.array([r['outcome'] == 'held' for r in c]) * 1.
rows = []
for r in c:
    d = F(r, 'distance_w'); m = max(-8., min(8., F(r, 'move60_w'))); v = F(r, 'range_w'); sp = F(r, 'spread_w'); q = F(r, 'queue_imbalance')
    rows.append([r['side'] == 'support', math.log(d), min(d, 10), int(r['expiry_day']), r['rr'] == 'PE',
                 m, abs(m), math.log1p(v), math.log1p(F(r, 'churn_w')), math.log(F(r, 'width_pct')), sp, q, r['source'] == 'swing', r['source'] == 'prior', r['source'] == 'opening', F(r, 'move60_w') / (v + 1), q * sp])
out['E_X'] = np.array(rows, float); out['E_res'] = np.array([F(r, 'resolution_s') for r in c]); out['E_con'] = np.array([F(r, 'contact_s') for r in c])
out['E_t'] = np.array([F(r, 'level_epoch') for r in c]); out['E_key'] = np.array([r['key'] for r in c])
out['K_day'] = np.array([r['session'] for r in K]); out['K_y'] = np.array([r['outcome'] == 'held' for r in K]) * 1.
rows = []
for r in K:
    d, s, h = F(r, 'distance'), F(r, 'spread'), F(r, 'queue')
    rows.append([d, s, r['side'] == 'support', min(0., d), r['rr'] == 'PE', int(r['expiry']), h, h * s, F(r, 'queue_change'), F(r, 'speed'), F(r, 'step'), F(r, 'stretch'), F(r, 'own'), F(r, 'opposite'), F(r, 'old_imb'), math.log(F(r, 'contact_s')), r['source'] == 'swing', r['source'] == 'prior', r['source'] == 'opening'])
out['K_X'] = np.array(rows, float); out['K_doc'] = np.array([[F(r, k) for k in ('location', 'plus_queue', 'expanded')] for r in K])
out['K_t'] = np.array([F(r, 'level_epoch') for r in K]); out['K_con'] = np.array([F(r, 'contact_s') for r in K]); out['K_res'] = np.array([F(r, 'resolution_s') for r in K])
out['K_key'] = np.array([r['key'] for r in K]); out['K_level'] = np.array([F(r, 'level') for r in K]); out['K_width'] = np.array([F(r, 'width') for r in K]); out['K_label'] = np.array([r['label'] for r in K]); out['K_src'] = np.array([r['source'] for r in K])
print('nan in E_X', int(np.isnan(out['E_X']).sum()), 'in K_X', int(np.isnan(out['K_X']).sum()), len(c), len(K))
np.savez_compressed(H + 'tables.npz', **out); print(f'{time.time()-t0:.1f}s')
