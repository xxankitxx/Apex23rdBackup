"""Pre-open futures quotes the live Lab saw: distinct (bid, ask, last) of the Nifty future before 09:16."""
import gzip, json, sys, datetime as dt
for d in sys.argv[1:]:
    tok = None; last = None; out = []; n = 0; prev = None
    with gzip.open(rf'D:\ApexOptions\data\ticks\{d}.jsonl.gz', 'rt', encoding='utf-8') as f:
        for line in f:
            if len(line) < 5: continue
            if tok is None:
                if '"k":"reg"' in line[:12]: tok = next(i['token'] for i in json.loads(line)['d'] if i['key'] == 'NIFTY|FUT')
                continue
            n += 1
            if tok not in line[:80]:
                if n % 5000 == 0 and json.loads(line)['t'] / 1e9 % 86400 > 9.2667 * 3600 - 19800: break
                continue
            j = json.loads(line); hm = dt.datetime.fromtimestamp(j['t'] / 1e9)
            if hm.hour * 60 + hm.minute >= 556: break
            r = j['d']; q = (r[6], r[8], r[2])
            try: big = prev is None or abs(float(r[2]) - prev) > 15 or not (0 < float(r[6]) <= float(r[8])) or float(r[8]) - float(r[6]) > 40
            except Exception: big = True
            if big and q != last: out.append((hm.strftime('%H:%M:%S'),) + q); last = q
            try: prev = float(r[2])
            except Exception: pass
    print(d, n, 'lines;', len(out), 'odd quotes', out[:8], '...', out[-6:], flush=True)
