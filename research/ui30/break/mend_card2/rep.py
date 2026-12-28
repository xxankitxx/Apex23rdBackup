"""Prints what a run saw: the card's texts at each look, and for each size what is cut, under 12 px or overlapping inside the card, its tiles and small cards.
py -3.13 rep.py JOBNAME [JOBNAME...] [--full]"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
full = '--full' in sys.argv; names = [a for a in sys.argv[1:] if not a.startswith('--')]
mine = lambda p: p.startswith('#liveCard') or p.startswith('#liveTiles') or p.startswith('#liveSmall')
for n in names:
    try: d = json.load(open('D:/ApexOptions/research/ui30/break/mend_card2/logs/' + n + '_seen.json', encoding='utf-8'))
    except Exception as e: print(n, 'NO RESULT', e); continue
    for label, v in d['seen'].items():
        c = v.get('js') or {}
        print('==', label, c.get('clock'), 'status', c.get('st'), 'shows', c.get('shows'), 'heights', c.get('h'))
        for k in ['head', 'line', 'score', 'mid', 'money', 'low', 'tiles', 'small'] + ['tv'] + (['tcls', 'lab', 'proof'] if full else []): print('  ', k, c.get(k))
        for size, r in v.items():
            if size == 'js' or size.endswith(' each'): continue
            e = v.get(size + ' each') or {}
            cut = [x for x in r['cut'] if mine(x[0])]; small = [x for x in r['small'] if mine(x[0])]; over = [x for x in r['over'] if mine(x[0]) or mine(x[2])]
            print('  ', size, 'page', r['W'], 'x', r['H'], 'wide', r['wide'], 'card h', e.get('h'), '| cut', len(cut), 'small', len(small), 'overlap', len(over), '| whole page: cut', len(r['cut']), 'small', len(r['small']), 'overlap', len(r['over']))
            for x in cut[:6]: print('      CUT', x)
            for x in small[:6]: print('      SMALL', x)
            for x in over[:6]: print('      OVER', x)
            if full: print('      lab', e.get('lab')); print('      low', e.get('low'), '| line', e.get('line'), '| mid', e.get('mid'))
    try:
        er = json.load(open('D:/ApexOptions/research/ui30/break/mend_card2/logs/' + n + '_errors.json', encoding='utf-8'))
        bad = [x for x in er if not x.startswith('log:') and 'forecast' not in x]
        print('  console messages', len(er), 'not plain logs', len(bad), bad[:3])
    except Exception as e: print('  no error file', e)
