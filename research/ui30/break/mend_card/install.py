"""Puts tried files of my copy in the place of the real ones, each in one go (apex.fsutil.replace), and only when the real file is still
the one my copy was made from.  py -3.13 install.py apex/static/live-card.js tests/mend_25dec.cjs ..."""
import hashlib, json, os, sys
sys.path.insert(0, 'D:/ApexOptions')
from apex.fsutil import replace
HERE = os.path.dirname(os.path.abspath(__file__)); REAL = 'D:/ApexOptions'; COPY = os.path.join(HERE, 'copy'); B = os.path.join(HERE, 'bases.json')
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
bases = json.load(open(B)) if os.path.exists(B) else {}
if sys.argv[1:] == ['--base']:                      # remember the real files as they are now (run once, right after copying)
    for rel in ['apex/static/live-card.js', 'apex/static/live-card.css', 'apex/static/score-trail.js', 'apex/static/score-trail.css', 'tests/live_card_25dec.cjs', 'tests/mend_25dec.cjs']:
        bases[rel] = sha(os.path.join(REAL, rel))
    json.dump(bases, open(B, 'w'), indent=1); print(bases); sys.exit(0)
rels = sys.argv[1:]
for rel in rels:                                    # check all before changing any
    real, mine = os.path.join(REAL, rel), os.path.join(COPY, rel)
    assert rel in bases, rel
    assert sha(real) == bases[rel], rel + ': the real file changed since my copy was made. Merge by hand.'
    assert b'\r\n' not in open(mine, 'rb').read() or b'\r\n' in open(real, 'rb').read(), rel + ': line endings changed'
for rel in rels:
    real, mine = os.path.join(REAL, rel), os.path.join(COPY, rel)
    if sha(mine) == bases[rel]: print('same', rel); continue
    tmp = real + '.newcard'
    with open(tmp, 'wb') as f: f.write(open(mine, 'rb').read())
    replace(tmp, real); bases[rel] = sha(real); print('installed', rel, bases[rel][:10])
json.dump(bases, open(B, 'w'), indent=1)
