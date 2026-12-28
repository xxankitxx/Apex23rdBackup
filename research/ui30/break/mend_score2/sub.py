"""Exact replacements in one file, written beside it and swapped in with the project's own safe replace (one write: the page never reads half a file)."""
import os, sys
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
def sub(p, pairs):
    s = open(p, encoding='utf-8', newline='').read(); crlf = '\r\n' in s
    for a, b, n in pairs:
        if crlf: a, b = a.replace('\n', '\r\n'), b.replace('\n', '\r\n')
        assert s.count(a) == n, (p, a[:80], s.count(a))
        s = s.replace(a, b)
    t = p + '.newscore2'
    with open(t, 'w', encoding='utf-8', newline='') as f: f.write(s)
    replace(t, p)
