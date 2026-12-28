"""Mender of page, 25 Dec: installs the third batch. Each file is written beside its place and swapped in whole (apex.fsutil.replace).
Order: styles, scripts, page, then the tests that follow."""
import sys, shutil, subprocess, filecmp, time
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
REAL, COPY, W = 'D:/ApexOptions', 'D:/ApexOptions/research/ui30/break/mend_page/root', 'D:/ApexOptions/research/ui30/break/mend_page'
def swap(src, rel):
    t = REAL + '/' + rel + '.new195p'
    shutil.copyfile(src, t); replace(t, REAL + '/' + rel); print('installed', rel, flush=True)
for f in ('style.css', 'index.html'): assert filecmp.cmp(W + '/run/gen/' + f, COPY + '/apex/static/' + f, shallow=False)
swap(W + '/run/gen/style.css', 'apex/static/style.css')
subprocess.run([sys.executable, W + '/m3.py', REAL], check=True)
swap(W + '/run/gen/index.html', 'apex/static/index.html')
subprocess.run([sys.executable, W + '/m3_tests.py', REAL], check=True)
swap(COPY + '/tests/mend_page2_25dec.cjs', 'tests/mend_page2_25dec.cjs')
for rel in ('apex/static/app.js', 'apex/static/commentary.js', 'apex/static/style.css', 'apex/static/index.html', 'apex/static/folds.js',
            'tests/mend_page2_25dec.cjs', 'tests/ideas184_accounts.cjs', 'tests/ideas186_accounts.cjs', 'tests/panels_25dec.cjs'):
    assert filecmp.cmp(REAL + '/' + rel, COPY + '/' + rel, shallow=False), rel
print('real tree = tested copy for the nine files', time.strftime('%H:%M:%S'))
