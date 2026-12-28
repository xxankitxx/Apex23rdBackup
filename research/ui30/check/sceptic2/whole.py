"""Every publication of the four tapes against the raw records of 24 Dec (not only forty seconds).
   py -3.13 whole.py [apex loss ce orb]
Looks for: a minute row later than the publication, one of another trade, a wrong sign, strike or expiry, a forecast the engine did not have, other books of another second,
a file about another trade, and what the page's guard says against the guard of the day."""
import json, sys, os, bisect
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
R = 'D:/ApexOptions/'; D = '2026-12-24'; E = '2026-12-29'
clock = lambda t: datetime.fromtimestamp(t).strftime('%H:%M:%S')
ep = lambda h: datetime.fromisoformat(f'{D}T{h}+05:30').timestamp()
rows = [json.loads(l) for l in open(R + f'data/paper/readings_{D}.jsonl', encoding='utf-8')]
TS = [r['ts'] for r in rows]
P = json.load(open(R + f'data/paper/{D}.json', encoding='utf-8'))
ACC = P['conductor']['trades']
VOICE = [k for k, b in P.items() if isinstance(b, dict) and 'trades' in b and not k.startswith(('conductor', 'trial_')) and not k.endswith('#cf')
         and k not in ('futures_only', 'random_entry', 'premium_momentum', 'RAW', 'edge_clock', 'summit_turn')]
VT = {k: sorted(((q['t_in'], q.get('t_out') or 9e12, q['rr']) for q in P[k]['trades'] if q.get('t_in')), key=lambda q: q[0]) for k in VOICE}
batch = {}                                                    # the forecaster's own 15 second batches
for l in open(R + f'data/paper/forecasts_{D}.jsonl', encoding='utf-8'):
    if '"sample"' not in l: continue
    r = json.loads(l)
    if r['role'] != 'sample': continue
    s = r['instrument'].split('|')
    batch.setdefault(int(r['issued_t']), {})[(float(s[-2]), s[-1])] = (r['forecast']['pT']['300'], r['forecast']['pA']['300'], (r.get('extra') or {}).get('tag'))
B = sorted(batch)
every = {}                                                    # and every other recorded forecast of a contract (books that asked between two batches)
for l in open(R + f'data/paper/forecasts_{D}.jsonl', encoding='utf-8'):
    r = json.loads(l)
    if isinstance(r.get('forecast'), dict):
        s = r['instrument'].split('|'); every.setdefault((float(s[-2]), s[-1]), []).append((r['issued_t'], r['forecast']['pT']['300'], r['forecast']['pA']['300'], r['role'], r['instrument'][:5] == 'NIFTY'))
for v in every.values(): v.sort()
halted = {}
for r in json.load(open(R + 'research/ui30/check/sceptic/marks_2026-12-24.json', encoding='utf-8'))['secs']:
    halted[int(r[0])] = r[5]


def side(k, t):
    i = bisect.bisect_right(VT[k], (t, 9e13, '')) - 1
    if i < 0: return None
    a, b, rr = VT[k][i]
    return rr if b > t or t - a <= 600 else None


for tape in sys.argv[1:] or ('apex', 'loss', 'ce', 'orb'):
    L = [json.loads(l) for l in open(f'all_{tape}.jsonl', encoding='utf-8') if l.strip()]
    c = dict(pubs=len(L), held=0, later=0, over60=0, now=0, cond=0, watch=0, prem=0, lab=0, fc_line=0, fc_ok=0, fc_late=0, fc_silent=0, fc_nomatch=0, fc_exp=0, held_line=0, both=0, sign=0,
             books=0, books_ok=0, books_off=0, books_file_later=0, books_other_trade=0, card=0, card_later=0, card_other=0, card_old=0, stamp=0, guard_same=0, guard_diff=0, wrongtrade=0)
    ex = {}
    note = lambda k, x: ex.setdefault(k, []).append(x)
    age = 0; silent = []; run = 0; worst_run = 0; desks = {}
    for o in L:
        t = o['t']; i = bisect.bisect_right(TS, t) - 1; m = rows[i] if i >= 0 else None
        if o['pub'] != t or o['eng'] != t: c['stamp'] += 1
        if m and t - m['ts'] > 61: c['over60'] += 1; m = None
        acc = next((x for x in ACC if x['t_in'] <= t < x['t_out']), None); p = o['p']
        if bool(p) != bool(acc) or p and (p['key'], p['t_in'], p['strike'], p['rr'], p['expiry'], p['qty'], p['src'], p['entry'], p['fe']) != tuple(acc[k] for k in ('key', 't_in', 'strike', 'rr', 'expiry', 'qty', 'src', 'entry', 'fill_entry')):
            c['wrongtrade'] += 1; note('trade', clock(t))
        c['held'] += bool(p)
        want = m and m['now'] and [m['now']['score'], m['now']['side'], m['now']['readings']]
        got = o['now5'] and [o['now5'][0], o['now5'][1], [list(x) for x in o['now5'][2]]]
        if (got or None) == (want or None): c['now'] += 1
        else:
            note('now', clock(t)); nx = rows[i + 1] if i + 1 < len(rows) else None
            if nx and nx['now'] and got == [nx['now']['score'], nx['now']['side'], nx['now']['readings']]: c['later'] += 1
        h = m and m['held']; w = h['conditions'] if p and h and h['key'] == p['key'] and abs(h['t_in'] - p['t_in']) < 1e-3 else None
        g = o['cond'] and [list(x) for x in o['cond'][2]]
        c['cond'] += (g or None) == (w or None)
        if (g or None) != (w or None): note('cond', clock(t))
        if g:
            s = sum(x[1] for x in g)
            if o['cond'][0] != s or o['cond'][1] != ('FAVOUR' if s >= 3 else 'AGAINST' if s <= -3 else 'MIXED'): note('condword', clock(t))
        c['watch'] += (o['sw'] and dict(CE=o['sw'][0], PE=o['sw'][1])) == (m and m['watch'])
        if o['sw'] and o['sw'][2] > t: note('watch file later', clock(t))
        c['prem'] += (o['ph'] and dict(CE=o['ph'][0], PE=o['ph'][1])) == (m and m['premium'])
        c['lab'] += (o['lab'] and o['lab'][0]) == (m and m['lab'])
        F = o['fc']; c['fc_exp'] += F['exp'] != E
        j = bisect.bisect_right(B, t) - 1; b = B[j] if j >= 0 else None; quiet = b is None or t - b >= 15.0
        lines = [(x[0], x[1], x[3], x[4], x[2]) for x in F['rows']] + [(x[0], x[1], x[2], x[3], 'near') for x in F['near']]
        if quiet and lines: c['fc_silent'] += 1; silent.append(t)
        for k, rr, up, dn, tag in lines:
            c['fc_line'] += 1
            hit = next((q for q in range(j, max(-1, j - 5), -1) if (k, rr) in batch[B[q]] and abs(batch[B[q]][(k, rr)][0] - up) < 6e-5 and abs(batch[B[q]][(k, rr)][1] - dn) < 6e-5), None)
            if hit is not None: c['fc_ok'] += 1; age = max(age, t - B[hit])
            elif m and m['forecast'] and (m['forecast'].get(rr) or {}).get('strike') == k and abs(m['forecast'][rr]['up'] - up) < 6e-5: c['fc_ok'] += 1; age = max(age, t - m['ts'])
            elif (x := [z for z in every.get((k, rr), []) if t - 36 <= z[0] <= t and abs(z[1] - up) < 6e-5 and abs(z[2] - dn) < 6e-5]):
                c['fc_ok'] += 1; c['fc_asked'] = c.get('fc_asked', 0) + 1; age = max(age, t - x[-1][0])
                newer = [z for z in every[(k, rr)] if x[-1][0] < z[0] <= t]
                if newer: c['fc_older'] = c.get('fc_older', 0) + 1; note('an older number though a newer record exists', (clock(t), k, rr, x[-1][3], 'long name' if x[-1][4] else 'short name', '%.1f s old' % (t - x[-1][0]), newer[-1][3], '%.1f s old' % (t - newer[-1][0])))
            else:
                q = next((q for q in range(j + 1, min(len(B), j + 6)) if (k, rr) in batch[B[q]] and abs(batch[B[q]][(k, rr)][0] - up) < 6e-5), None)
                if q is not None: c['fc_late'] += 1; note('forecast from later', (clock(t), k, rr))
                else: c['fc_nomatch'] += 1; note('forecast in no batch', (clock(t), k, rr, up, dn))
        if p:
            mine = [x for x in lines if x[0] == p['strike'] and x[1] == p['rr']]
            c['held_line'] += len(mine) == 1; c['both'] += len(mine) > 1
            if not mine and not quiet: note('held contract without a line though the forecaster ran', clock(t))
            A = o['ag']
            if A:
                c['books'] += 1
                if A[0] != [p['key'], p['t_in']]: c['books_other_trade'] += 1; note('books of another trade', clock(t))
                if A[1] > t: c['books_file_later'] += 1
                y = {k for k in VOICE if k != p['src'] and side(k, t) == p['rr']}; z = {k for k in VOICE if k != p['src'] and side(k, t) not in (None, p['rr'])}
                if set(A[2]) == y and set(A[3]) == z: c['books_ok'] += 1; run = 0
                else: c['books_off'] += 1; run += .5; worst_run = max(worst_run, run); note('books', (clock(t), sorted(set(A[2]) ^ y), sorted(set(A[3]) ^ z)))
            else: note('no books file', clock(t))
            K = o['card']
            if isinstance(K, list):
                c['card'] += 1
                if K[0] != [f"{p['key']}|{p['t_in']}", p['t_in']]: c['card_other'] += 1; note('card of another trade', (clock(t), K[0]))
                c['card_later'] += K[1] > t; c['card_old'] += t - K[1] > 5.5
                q = K[2] or {}; v = (q.get('fewer', 0) - q.get('more', 0)); desks[(v, q.get('read'))] = desks.get((v, q.get('read')), 0) + 1
            else: note('no card', clock(t))
            x = halted.get(int(t))
            if x is not None:
                if bool(x) == bool(o['bl']): c['guard_same'] += 1
                else: c['guard_diff'] += 1; note('guard', (clock(t), 'day', bool(x), 'rig', o['bl']))
    print(tape, clock(L[0]['t']), clock(L[-1]['t']), json.dumps({k: v for k, v in c.items()}))
    print('   oldest forecast number %.1f s; other books unlike the record for at most %.1f s at a time; desks (fewer-more, read): %s' % (age, worst_run, desks))
    if silent: print('   forecast lines served while the forecaster was silent: %d publications, %s to %s' % (len(silent), clock(silent[0]), clock(silent[-1])))
    for k, v in ex.items(): print('   ', k, len(v), v[:4], '...' if len(v) > 4 else '', v[-1] if len(v) > 4 else '')
