"""Control: the same purchases, but the line stands at an ordinary price. Usage: f1_ordinary.py <seconds budget>."""
from lib18 import *
import calendar, gc, zlib
t0 = time.time(); budget = float(sys.argv[1]); S = dict(np.load(H + 'starts.npz')); PX = R + 'research/books25dec/px/'
COL = 'start sup pe exp D line width contact_s res held z u last rms1 nifty toward10 usual10 sec'.split()
def day_(day):
    g = np.random.default_rng(zlib.crc32(day.encode())); q = np.load(PX + day + '.npz', allow_pickle=False); keys = {str(k): i for i, k in enumerate(q['keys'])}; a = q['a']; age = q['age']; base = int(q['base']); sp = a[keys['NIFTY|SPOT'], :, 0]; sa = age[keys['NIFTY|SPOT']]
    out = []; cache = {}; tally = dict(noline=0, far=0, censored=0, unresolved=0)
    for n in np.flatnonzero(S['day'] == day):
        k = str(S['key'][n]); w = S['w'][n]; m0 = S['mid'][n]; i = int(S['t'][n]) - base; lv = S['L'][n]
        if k not in cache:
            v = np.round(a[keys[k]].astype(float), 2); l, b, bq, o, oq = v.T
            with np.errstate(invalid='ignore'): ok = (age[keys[k]] == 0) & (b > 0) & (o >= b) & (bq > 0) & (oq > 0) & (o <= b * 1.05)
            cache[k] = l, b, o, ok, np.where(ok, (b + o) / 2, np.nan)
        l, b, o, ok, mid = cache[k]; aft = np.flatnonzero(ok[i + 1:i + 181]) + i + 1; hole = np.flatnonzero(np.diff(np.r_[i, aft]) > 5); stop = aft[hole[0]] if len(hole) else 10 ** 9
        for sup in (1, 0):
            s = 1 if sup else -1; side = lv[:4] if sup else lv[4:]; side = side[np.isfinite(side)]; allv = lv[np.isfinite(lv)]
            if not len(side): tally['noline'] += 1; continue
            last_ok = np.max(np.abs(side - m0)) / w; pool = S['ds'] if sup else S['dr']; line = None
            for _ in range(30):
                D_ = pool[g.integers(len(pool))]; z = m0 - s * D_ * w
                if D_ <= last_ok and z > .05 and np.abs(allv - z).min() >= 1.5 * w: line = round(z * 20) / 20; break
            if line is None: tally['noline'] += 1; continue
            x = s * (mid[aft] - line) / w; h = np.flatnonzero((x <= 1) & (aft < stop) & (aft <= i + 90))
            if not len(h):
                tally['far'] += 1; continue
            c = aft[h[0]]; sl = aft[(aft >= c) & (aft <= c + 90) & (aft < stop)]
            hd = (s * ((b[sl] if sup else o[sl]) - line) >= 2 * w); br = (s * ((o[sl] if sup else b[sl]) - line) <= -2 * w); e = np.flatnonzero(hd | br)
            if not len(e): tally['unresolved' if sl[-1] - c >= 86 else 'censored'] += 1; continue
            st = np.diff(mid[c - 60:c + 1]); st = st[np.isfinite(st)]; back = np.flatnonzero(ok[c - 13:c - 9]); j = c - 13 + back[-1] if len(back) else None; h0 = max(910, c - 610); u10 = np.abs(mid[h0:c - 9] - mid[h0 - 10:c - 19]); u10 = u10[np.isfinite(u10)]
            nif = (sp[c] - sp[c - 60]) * s * (-1 if S['pe'][n] else 1) if c < 22500 and sa[c] <= 5 and sa[c - 60] <= 5 else np.nan
            out.append([n, sup, S['pe'][n], S['exp'][n], D_, line, w, c - i, sl[e[0]] - c, hd[e[0]], s * (mid[c] - line) / w, (o[c] - b[c]) / w, s * (l[c] - mid[c]) / w if l[c] == l[c] else 0., np.sqrt(np.mean(st ** 2)) / w if len(st) else 0., nif, -s * (mid[c] - mid[j]) * 10 / (c - j) if j else np.nan, np.median(u10) if len(u10) >= 60 else np.nan, c])
    np.savez_compressed(H + f'ord/{day}.npz', v=np.array(out, float), day=day, tally=np.array(list(tally.values()))); return len(out), tally
days = sorted(set(map(str, S['day'])))
for d in days:
    if os.path.exists(H + f'ord/{d}.npz'): continue
    if time.time() - t0 > budget: print('budget used, next', d); break
    print(d, *day_(d), f'{time.time()-t0:.0f}s', flush=True); gc.collect()
print('done', len(os.listdir(H + 'ord')), 'of', len(days))
