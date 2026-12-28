"""Adds one line to research/ui30/break/MENDED.md under "## Installed by the second mender of card".  py -3.13 mended.py "23:40" "K5-2 (live-card.js)" "what the owner sees now"
The file is read and written in one go, right away: other menders add their lines to it too."""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
P = 'D:/ApexOptions/research/ui30/break/MENDED.md'; HEAD = '## Installed by the second mender of card'
t, item, what = sys.argv[1:4]; row = '| %s | %s | %s |\n' % (t, item, what.replace('|', '/').replace('\n', ' '))
b = open(P, 'rb').read().decode('utf-8'); crlf = '\r\n' in b; s = b.replace('\r\n', '\n')
if not s.endswith('\n'): s += '\n'
if HEAD not in s: s += '\n' + HEAD + '\n\n| time | fault | what the owner sees now |\n|---|---|---|\n' + row
else:
    i = s.index(HEAD); j = s.find('\n## ', i + 1); sec = s[i:] if j < 0 else s[i:j + 1]; rest = '' if j < 0 else s[j + 1:]
    sec = sec.rstrip('\n') + '\n' + row + ('\n' if rest else ''); s = s[:i] + sec + rest
tmp = P + '.card2'; open(tmp, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('utf-8')); replace(tmp, P); print('MENDED.md:', row.strip()[:140])
