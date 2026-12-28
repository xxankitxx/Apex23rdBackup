"""Agent 04: what each age / population rule did on 23 and 24 Dec, from recorded files only. Read-only."""
import json, collections, sys, os
sys.path.insert(0, 'D:/ApexOptions'); os.environ['APEX_PORT'] = '8824'
from apex.engine import agree as A
D = 'D:/ApexOptions/data/'
for day in ('2026-12-23', '2026-12-24'):
    J = json.load(open(D + f'paper/{day}.json', encoding='utf8'))
    voices = {k: v.get('trades') or [] for k, v in J.items() if isinstance(v, dict) and A.is_voice(k)}
    print('==', day, len(voices), 'voices')
    for t in J['conductor']['trades']:
        src, rr, a0, b0 = t.get('src'), t['rr'], t['t_in'], t['t_out']
        n = flip = diffbig = hnull = 0; ex = []; big = 0; stale = 0; st_max = 0
        prev_sig = None; written = None
        x = a0
        while x < b0:
            al = {}; 
            for k, tr in voices.items():
                if k in (src, 'conductor'): continue
                v = A._view_hist(tr, x)
                if v: al[k] = (v, any(u['t_in'] <= x and (u.get('t_out') is None or u['t_out'] > x) for u in tr if u.get('t_in')))
            f = sum(v == rr for v, h in al.values()); g = len(al) - f
            fh = sum(v == rr and h for v, h in al.values()); gh = sum(v != rr and h for v, h in al.values())
            old = (f - g) / (f + g) if f + g else None; new = (fh - gh) / (fh + gh) if fh + gh else None
            sig = tuple(sorted((k, v) for k, (v, h) in al.items()))
            if sig != prev_sig: prev_sig, written, wt = sig, {k: h for k, (v, h) in al.items()}, x
            wrong = sum(written[k] and not h for k, (v, h) in al.items())
            stale += wrong > 0; st_max = max(st_max, wrong)
            n += 1
            if old is None or new is None: hnull += 1
            else:
                big += abs(old - new) >= .25; flip += old * new < 0
            if len(ex) < 1 or n % 150 == 0: ex.append((round(x - a0), f, g, fh, gh))
            x += 2
        print(t['key'][-8:], src, t['time_in'], t['time_out'], 'looks', n, 'only-sold/none', hnull, 'diff>=.25', big, 'sign flips', flip, '| looks with a held flag out of date', stale, 'max books', st_max, '\n   (sec, for, against, for-held, against-held)', ex)
R = {}
for l in open(D + 'paper/readings_2026-12-24.jsonl', encoding='utf8'):
    r = json.loads(l); R[r['t'][:5]] = r
for day in ('2026-12-23', '2026-12-24'):
    c = collections.Counter(); peers = collections.Counter(); vt = collections.Counter(); last = None; same = other = nofc = 0; calls = []
    for l in open(D + f'evidence/{day}.jsonl', encoding='utf8'):
        r = json.loads(l); rd = r.get('reading'); held = bool(r.get('trade'))
        if held: vt[json.dumps(r.get('votes'))[:90]] += 1
        if rd and isinstance(rd, list) and len(rd) >= 6 and rd[1] is not None:
            c['held' if held else 'flat', 'cov>=25' if rd[1] >= 25 else 'thin', 'pending' if rd[4] else '-', 'essential' if rd[5] else 'not-ess'] += 1
        if day.endswith('24') and not held and r.get('contract'):
            hm = __import__('time').strftime('%H:%M', __import__('time').gmtime(r['at'] + 19800))
            if hm != last and hm in R:
                last = hm; q = (R[hm]['forecast'] or {}).get(r['contract'][1])
                if not q: nofc += 1
                elif q['strike'] == r['contract'][0]: same += 1
                else: other += 1
    print(day); [print('  ', k, v) for k, v in c.most_common()]; print('  votes', vt.most_common(4))
    if day.endswith('24'): print('  flat minutes: forecast same strike', same, 'another strike', other, 'none', nofc)
