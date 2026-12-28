"""Mender of page, 25/26 Dec: installs the fourth batch. All four files are written beside their places first, then swapped in whole one
after the other (apex.fsutil.replace), so the page is never half old and half new for longer than the four swaps take."""
import sys, shutil, filecmp, time
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
REAL, COPY, W = 'D:/ApexOptions', 'D:/ApexOptions/research/ui30/break/mend_page/root', 'D:/ApexOptions/research/ui30/break/mend_page'
same = lambda a, b: filecmp.cmp(a, b, shallow=False)
# the real files are still the ones this batch was made from, and the generators' output is what was tested
for rel, was in (('apex/static/app.js', 'app_2307.js'), ('apex/static/index.html', 'index_2307.html'), ('apex/static/style.css', 'style_2307.css'),
                 ('tests/mend_page2_25dec.cjs', 'mend_page2_25dec_2307.cjs')):
    assert same(REAL + '/' + rel, W + '/before/' + was), 'changed by someone else since 23:30: ' + rel
for f in ('style.css', 'index.html'): assert same(W + '/run/gen/' + f, COPY + '/apex/static/' + f), f
rels = ('apex/static/style.css', 'apex/static/index.html', 'apex/static/app.js', 'tests/mend_page2_25dec.cjs')
for rel in rels: shutil.copyfile(COPY + '/' + rel, REAL + '/' + rel + '.new195p')
t0 = time.time()
for rel in rels: replace(REAL + '/' + rel + '.new195p', REAL + '/' + rel)
dt = time.time() - t0
for rel in rels: assert same(REAL + '/' + rel, COPY + '/' + rel), rel
print('installed', ', '.join(rels), 'in %.0f ms' % (dt * 1000), time.strftime('%H:%M:%S'))
