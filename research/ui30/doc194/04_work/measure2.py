"""books reading: today / held-only as the file says it (flag can be out of date) / held-only with the agree.py line; write gaps."""
import json, os, sys
sys.path.insert(0, 'D:/ApexOptions'); os.environ['APEX_PORT'] = '8824'
from apex.engine import agree as A
r2 = lambda f, g: None if not f + g else (f - g) / (f + g)
for day in ('2026-12-23', '2026-12-24'):
    J = json.load(open(f'D:/ApexOptions/data/paper/{day}.json', encoding='utf8'))
    V = {k: v.get('trades') or [] for k, v in J.items() if isinstance(v, dict) and A.is_voice(k)}
    for t in J['conductor']['trades']:
        rr, x, n, sig, wt, gap = t['rr'], t['t_in'], 0, None, 0, 0; S = [0, 0, 0]; E = []; soldn = []
        while x < t['t_out']:
            al = {}
            for k, tr in V.items():
                if k == t.get('src'): continue
                v = A._view_hist(tr, x)
                if v: al[k] = (v, any(u.get('t_in') and u['t_in'] <= x < (u.get('t_out') or 9e12) for u in tr))
            s = tuple(sorted((k, v) for k, (v, h) in al.items()))
            if s != sig:
                if sig is not None: gap = max(gap, x - wt)
                sig, wt, W = s, x, {k: h for k, (v, h) in al.items()}
            tot = [r2(sum(v == rr and c for v, c in z), sum(v != rr and c for v, c in z)) for z in
                   ([(v, 1) for v, h in al.values()], [(v, W[k]) for k, (v, h) in al.items()], [(v, h) for v, h in al.values()])]
            n += 1; soldn.append(sum(not h for v, h in al.values()) / max(1, len(al)))
            if None not in tot:
                for i in range(3): S[i] += tot[i]
                E.append(abs(tot[1] - tot[2]))
            x += 2
        gap = max(gap, t['t_out'] - wt)
        print(day[5:], t['time_in'], t['src'], t.get('net_rs'), 'mean today %.2f  page-only %.2f  with engine line %.2f' % tuple(100 * a / len(E) for a in S),
              '| page-only error mean %.1f max %.1f' % (100 * sum(E) / len(E), 100 * max(E)), '| sold share of the list %.0f%%' % (100 * sum(soldn) / n), '| longest time with no new file %.0f s' % gap)
