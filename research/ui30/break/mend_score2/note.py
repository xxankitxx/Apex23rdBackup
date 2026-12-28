"""Add one row to my table in MENDED.md (the section "Installed by the second mender of score"), in one go.
py -3.13 note.py "| time | item | words |"   The file is read anew each time: other menders write to it too."""
import sys
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
p = 'D:/ApexOptions/research/ui30/break/MENDED.md'
s = open(p, encoding='utf-8', newline='').read()
head = '## Installed by the second mender of score'
assert s.count(head) == 1
nl = '\r\n' if '\r\n' in s else '\n'
a = s.index(head)
b = s.find(nl + '## ', a + len(head))
if b < 0: b = len(s)
mine = s[a:b].rstrip('\r\n')
assert mine.endswith('|'), 'my section does not end with its table'
line = sys.argv[1].strip()
assert line.startswith('| ') and line.endswith(' |') and nl not in line
s = s[:a] + mine + nl + line + nl + (nl if b < len(s) else '') + s[b:].lstrip('\r\n')
t = p + '.newscore2'
open(t, 'w', encoding='utf-8', newline='').write(s)
replace(t, p)
print('added', len(line))
