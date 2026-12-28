"""Mender of page, 25 Dec: installs the second batch. Each file is written beside its place and swapped in whole (apex.fsutil.replace).
Order: styles first (rules without elements change nothing), then the scripts (they guard for the missing elements), the page last."""
import sys, shutil, subprocess, filecmp, time
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
REAL, COPY, GEN = 'D:/ApexOptions', 'D:/ApexOptions/research/ui30/break/mend_page/root', 'D:/ApexOptions/research/ui30/break/mend_page/run/gen'
def swap(src, rel):
    t = REAL + '/' + rel + '.new195p'
    shutil.copyfile(src, t); replace(t, REAL + '/' + rel); print('installed', rel)
assert filecmp.cmp(GEN + '/style.css', COPY + '/apex/static/style.css', shallow=False)
assert filecmp.cmp(GEN + '/index.html', COPY + '/apex/static/index.html', shallow=False)
swap(GEN + '/style.css', 'apex/static/style.css')
subprocess.run([sys.executable, 'D:/ApexOptions/research/ui30/break/mend_page/m2.py', REAL], check=True)
swap(GEN + '/index.html', 'apex/static/index.html')
swap(COPY + '/tests/mend_page2_25dec.cjs', 'tests/mend_page2_25dec.cjs')
for rel in ('apex/static/app.js', 'apex/static/folds.js', 'apex/static/style.css', 'apex/static/index.html', 'tests/mend_page2_25dec.cjs'):
    assert filecmp.cmp(REAL + '/' + rel, COPY + '/' + rel, shallow=False), rel
print('real tree = tested copy for the five files', time.strftime('%H:%M:%S'))
