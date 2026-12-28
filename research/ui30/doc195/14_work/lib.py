"""Shared pieces: quotes of a day, usable seconds."""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import calendar, numpy as np, pandas as pd
H = 'D:/ApexOptions/research/ui30/doc195/14_work/'
PX = 'D:/ApexOptions/research/books25dec/px/'
N = 24600

def load(day):
    z = np.load(PX + day + '.npz', allow_pickle=False)
    keys = [str(k) for k in z['keys']]; a = z['a']; age = z['age']; base = int(z['base'])
    y, m, d = map(int, day.split('-'))
    assert base == calendar.timegm((y, m, d, 9, 0, 0)) - 19800
    return keys, a, age, base

def usable(a, age):
    """One contract: a[second, (last, bid, bid units, ask, ask units)]. Fresh and sane quote in this very second."""
    b, bq, s, sq = a[:, 1], a[:, 2], a[:, 3], a[:, 4]
    with np.errstate(invalid='ignore'):
        return (age == 0) & np.isfinite(b) & np.isfinite(s) & (b > 0) & (s >= b) & (s <= 1.05 * b) & (bq > 0) & (sq > 0)

def levels(txt):
    if not isinstance(txt, str) or not txt:
        return []
    out = []
    for p in txt.split(';'):
        v, l = p.split('|'); out.append((float(v), l))
    return out
