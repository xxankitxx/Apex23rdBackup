"""Puts new_cases.js into a copy of tests/mend_25dec.cjs, before the cases of the line, with the file's own line endings. py -3.13 put_cases.py FILE"""
import sys, os
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
block = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'new_cases.js'), encoding='utf-8', newline='').read().replace('\r\n', '\n').rstrip('\n').replace('\n', nl) + nl
a, b = '// ---- 25 Dec night, the mender of the card', '// ---- the line of the score'
assert s.count(b) == 1
i = s.find(a); j = s.find(b)
s = (s[:i] if i >= 0 else s[:j]) + block + s[j:]
open(p, 'w', encoding='utf-8', newline='').write(s); print('cases in', p, 'crlf' if nl == '\r\n' else 'lf')
