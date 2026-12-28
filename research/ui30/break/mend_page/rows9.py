"""The small lines under the header tiles, pixel by pixel: py -3.13 rows9.py LOG PREFIX
For each header strip the tool saved: in the columns of each small line, the rows that hold lit pixels. Wanted: the tile's own line, at least
2 dark rows, the small line, and at least 1 dark row above the header line's lower edge (row 44)."""
import sys, json, re
import numpy as np
from PIL import Image
log, pre = sys.argv[1], sys.argv[2]
bad = 0; seen = {}
for l in open(log, encoding='utf-8'):
    m = re.match(r'UNDER (\d+) (\w+) (.*)', l)
    if not m: continue
    W, k, under = m.group(1), m.group(2), json.loads(m.group(3))
    a = np.asarray(Image.open(f'D:/ApexOptions/research/ui30/break/mend_page/run/{pre}_{W}_{k}.png').convert('RGB')).astype(int)
    lum = a.max(axis=2)
    for i, x0, x1 in under:
        rows = [y for y in range(0, 44) if (lum[y, max(0, x0):x1] > 120).sum() > 0]
        runs = []
        for y in rows:
            if runs and y == runs[-1][1] + 1: runs[-1][1] = y
            else: runs.append([y, y])
        ok = len(runs) == 2 and runs[1][0] - runs[0][1] - 1 >= 2 and 44 - runs[1][1] - 1 >= 1
        bad += not ok
        seen.setdefault((i, tuple(map(tuple, runs))), []).append(f'{W} {k}')
        if not ok: print('BAD', W, k, i, runs)
for (i, runs), where in sorted(seen.items()): print(i, 'rows', list(runs), 'x', len(where), where[:3])
print('strips with a fault:', bad)
