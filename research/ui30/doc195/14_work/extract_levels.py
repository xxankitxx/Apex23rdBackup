"""Every closed trade of every book with its option levels at the purchase (sr_in), from the ORIGINAL ledgers.
One day at a time, one small csv a day. Reads only. Usage: extract_levels.py <seconds budget>"""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import csv, gc, glob, json, sys, time

P = 'D:/ApexOptions/data/paper/'
OUT = 'D:/ApexOptions/research/ui30/doc195/14_work/levels/'
os.makedirs(OUT, exist_ok=True)
budget = float(sys.argv[1]) if len(sys.argv) > 1 else 45
t0 = time.time()
for f in sorted(glob.glob(P + '2026-??-??.json')):
    day = os.path.basename(f)[:-5]
    out = OUT + day + '.csv'
    if os.path.exists(out):
        continue
    if time.time() - t0 > budget:
        print('budget used, next', day); break
    js = json.load(open(f, encoding='utf-8'))
    n = c = 0
    rows = []
    for book, b in js.items():
        if not isinstance(b, dict):
            continue
        for i, t in enumerate(b.get('trades') or []):
            n += 1
            sr = t.get('sr_in') or {}
            has = bool(sr.get('res') or sr.get('sup'))
            c += bool(sr)
            rows.append([day, book, i, t.get('key'), t.get('t_in'), t.get('time_in'), t.get('rr'), t.get('expiry'),
                         sr.get('px'), int(bool(sr)), int(has),
                         ';'.join(f'{a}|{l}' for a, l in (sr.get('sup') or [])),
                         ';'.join(f'{a}|{l}' for a, l in (sr.get('res') or []))])
    with open(out, 'w', newline='', encoding='utf-8') as h:
        w = csv.writer(h)
        w.writerow('day book row key t_in time_in rr expiry px has_sr has_level sup res'.split())
        w.writerows(rows)
    print(day, 'books', len(js), 'trades', n, 'with sr_in', c, f'{time.time()-t0:.0f}s', flush=True)
    del js, rows
    gc.collect()
print('done', len(glob.glob(OUT + '*.csv')), 'days')
