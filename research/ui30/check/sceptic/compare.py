"""Every one of the nine readings the installed test server SENT at 40 random seconds, against the raw records of 24 Dec.
Written without looking at nine.mjs: reads readings_, forecasts_, the paper day. Prints a line per second and every mismatch."""
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import json, sys, bisect
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
R = 'D:/ApexOptions/'
served = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'served.json', encoding='utf-8'))
clock = lambda t: datetime.fromtimestamp(t).strftime('%H:%M:%S')
rows = [json.loads(l) for l in open(R + 'data/paper/readings_2026-12-24.jsonl', encoding='utf-8')]
ts = [r['ts'] for r in rows]
FC = {}
for l in open(R + 'data/paper/forecasts_2026-12-24.jsonl', encoding='utf-8'):
    if '"forecast": {' not in l: continue
    r = json.loads(l); FC.setdefault(r['instrument'], []).append((r['issued_t'], r['forecast']['pT']['300'], r['forecast']['pA']['300'], r['forecast']['edge'], (r.get('extra') or {}).get('exe'), (r.get('extra') or {}).get('tag')))
for v in FC.values(): v.sort(key=lambda x: x[0])
P = json.load(open(R + 'data/paper/2026-12-24.json', encoding='utf-8'))
ACC = P['conductor']['trades']
NOT = ('futures_only', 'random_entry', 'premium_momentum', 'RAW', 'edge_clock', 'summit_turn')
voice = lambda n: not (n.startswith(('conductor', 'trial_')) or n in NOT or n.endswith('#cf'))
def side_of(trades, t):                       # a book's side at t: held, or its LAST entry when that is at most 600 s old
    last = None
    for x in trades:
        if x.get('t_in') is not None and x['t_in'] <= t and (last is None or x['t_in'] > last['t_in']): last = x
    if last is None: return None, None
    if (last.get('t_out') or 9e12) > t: return last['rr'], 'held'
    return (last['rr'], 'sold') if t - last['t_in'] <= 600 else (None, None)
bad = []; ages = []
def check(o, what, got, want, by=1e-9):
    same = got == want or (isinstance(got, (int, float)) and isinstance(want, (int, float)) and abs(got - want) <= by)
    if not same: bad.append((o['tape'], o['at'], what, got, want))
    return same
for o in served:
    s, f, t = o['s'], o['files'], o['s']['published_s']
    m = rows[bisect.bisect_right(ts, t) - 1]; later = rows[bisect.bisect_right(ts, t)]
    age = t - m['ts']; ages.append(age)
    acc = next((x for x in ACC if x['t_in'] <= t < x['t_out']), None); pos = s.get('pos')
    check(o, 'held or flat', bool(pos), acc is not None)
    if pos and acc:
        for k, q in (('key', 'key'), ('strike', 'strike'), ('rr', 'rr'), ('t_in', 't_in'), ('qty', 'qty'), ('src', 'src'), ('fill_entry', 'fill_entry'), ('buy_fee', 'buy_fee'), ('entry', 'entry'), ('expiry', 'expiry')):
            check(o, 'pos.' + k, pos.get(k), acc.get(q), 1e-4)
    v = s.get('voice') or {}
    check(o, 'voice.t is this publication', v.get('t'), t, 1.01)
    n = v.get('now')
    check(o, 'sidenow score', n and n['score'], m['now'] and m['now']['score']); check(o, 'sidenow side', n and n['side'], m['now'] and m['now']['side'])
    check(o, 'sidenow readings', n and [[r['key'], r['dir']] for r in n['readings']], m['now'] and m['now']['readings'])
    c = ((v.get('hold') or {}).get('cond') or {}); mh = m['held'] if m['held'] and acc and m['held']['key'] == acc['key'] and abs(m['held']['t_in'] - acc['t_in']) < .001 else None
    check(o, 'conditions', [[r['key'], r['dir']] for r in c['readings']] if c.get('readings') else None, mh and mh['conditions'])
    w = f['side_watch']; check(o, 'side watch', w and {'CE': w['calls'], 'PE': w['puts']}, m['watch'])
    if w: check(o, 'side watch day/expiry', (w['day'], w['expiry']), ('2026-12-24', '2026-12-29')); check(o, 'side watch made', w['made'], m['ts'], .001)
    h = f['premium_hold']; cnt = h and {q: sum(1 for e in h['events'] if e['active'] and e['side'] == q) for q in ('CE', 'PE')}
    check(o, 'premium', cnt, m['premium']);
    if h: check(o, 'premium day/expiry', (h['day'], h['expiry']), ('2026-12-24', '2026-12-29')); check(o, 'premium t', h['t'], clock(m['ts'])[:5])
    L = f['forecast_lab']; way = next((r['text'] for r in ((L or {}).get('plain') or {}).get('rows', []) if r['k'] == 'way'), None)
    check(o, 'lab sentence', way, m['lab'])
    # forecast: every row served must be the last recorded one of that contract, not later, and its age is printed
    fr = s['forecast']; worst = 0; held_row = None
    check(o, 'forecast expiry', fr['expiry'], '2026-12-29'); check(o, 'forecast t', fr['t'], t, .001)
    for r in (fr['rows'] or []) + (fr.get('near') or []):
        k = f"{int(r['strike'])}|{r['side']}"; L0 = FC.get(k, []); i = bisect.bisect_right([x[0] for x in L0], t) - 1
        src = L0[i] if i >= 0 else None; mr = (m['forecast'] or {}).get(r['side'])
        if src and abs(src[1] - r['up']) < 6e-5 and abs(src[2] - r['down']) < 6e-5: worst = max(worst, t - src[0]); a = t - src[0]
        elif mr and mr['strike'] == r['strike'] and mr['up'] == r['up'] and mr['down'] == r['down']: a = age
        else: bad.append((o['tape'], o['at'], 'forecast row without a source', r, src and (round(t - src[0], 1),) + src[1:3])); a = None
        if pos and r['strike'] == pos['strike'] and r['side'] == pos['rr'] and r['tag'] in ('held', 'exe'): held_row = (r['tag'], round(r['up'] - r['down'], 4), a and round(a, 1))
    exe = {r['side']: r['strike'] for r in fr['rows'] if r['tag'] == 'exe'}
    check(o, 'exe strikes', exe, {k: x['strike'] for k, x in (m['forecast'] or {}).items()})
    # the other books
    a = f['agree']; txt = ''
    if acc:
        ag = sorted(k for k, b in P.items() if isinstance(b, dict) and 'trades' in b and voice(k) and k not in ('conductor', acc['src']) and side_of(b['trades'], t)[0] == acc['rr'])
        dis = sorted(k for k, b in P.items() if isinstance(b, dict) and 'trades' in b and voice(k) and k not in ('conductor', acc['src']) and side_of(b['trades'], t)[0] not in (None, acc['rr']))
        ga, gd = sorted(x['book'] for x in a['agree']), sorted(x['book'] for x in a['disagree'])
        ok = ga == ag and gd == dis; txt = f"books {len(ga)}/{len(gd)} record {len(ag)}/{len(dis)}"
        if not ok: bad.append((o['tape'], o['at'], 'books', f'only served {sorted(set(ga)-set(ag))} {sorted(set(gd)-set(dis))}', f'only recorded {sorted(set(ag)-set(ga))} {sorted(set(dis)-set(gd))}'))
        check(o, 'agree trade', (a['trade']['key'], a['trade']['rr'], round(a['trade']['t_in'], 3)), (acc['key'], acc['rr'], round(acc['t_in'], 3)))
        check(o, 'agree made not later', a['made'] <= t, True)
        k = f['trade_card']; txt += f" card made {t-k['made']:.1f}s t {k['t']}"
        check(o, 'card trade', (k['trade']['name'], k['trade']['side'], round(k['trade']['t_in'], 3)), (acc['key'], acc['rr'], round(acc['t_in'], 3)))
    print(f"{o['tape']:4} {clock(t)} row {m['t']} ({age:4.1f}s; next {later['t']}) now {n['side'] if n else None}/{n['score'] if n else None} cond {[r['dir'] for r in c['readings']] if c.get('readings') else None} watch {w and (w['calls'], w['puts'])} prem {cnt} lab {way and way[16:34]!r} fc held {held_row} oldest {worst:.0f}s {txt}")
print('\nage of the minute row: max %.1f s, middle %.1f' % (max(ages), sorted(ages)[len(ages) // 2]))
print(len(bad), 'mismatches'); [print('  ', *b) for b in bad]
