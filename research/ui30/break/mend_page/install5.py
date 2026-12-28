"""Mender of page, 26 Dec: installs K2-18's second half (app.js and its test), two whole-file swaps."""
import sys, shutil, filecmp, time
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
REAL, COPY, W = 'D:/ApexOptions', 'D:/ApexOptions/research/ui30/break/mend_page/root', 'D:/ApexOptions/research/ui30/break/mend_page'
same = lambda a, b: filecmp.cmp(a, b, shallow=False)
assert same(REAL + '/apex/static/app.js', W + '/run/pre4/apex/static/app.js'), 'app.js changed by someone else since 00:06'
assert same(REAL + '/tests/mend_page2_25dec.cjs', W + '/run/mend_page2_before_m5.cjs'), 'test changed by someone else since 00:06'
rels = ('apex/static/app.js', 'tests/mend_page2_25dec.cjs')
for rel in rels: shutil.copyfile(COPY + '/' + rel, REAL + '/' + rel + '.new195p')
for rel in rels: replace(REAL + '/' + rel + '.new195p', REAL + '/' + rel)
for rel in rels: assert same(REAL + '/' + rel, COPY + '/' + rel), rel
print('installed', ', '.join(rels), time.strftime('%H:%M:%S'))
