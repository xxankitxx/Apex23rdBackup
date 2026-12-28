"""Document 194's tick list: does the proof named for each point exist, and did it pass?

    py -3.13 research/ui30/check/finish_194.py            only looks (is every named test there?)
    py -3.13 research/ui30/check/finish_194.py --write    runs nothing; fills `outcome` from tests_run.json (file -> true/false)

A point counts as proved only when the named file exists, the quoted name of the case stands in it, and that file passed.
"""
import csv, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
LIST = os.path.join(ROOT, 'research', 'ui30', 'check', 'doc194_checks.csv')
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open(LIST, encoding='utf-8-sig')))
text = {}
def body(f):
    if f not in text:
        p = os.path.join(ROOT, f)
        text[f] = open(p, encoding='utf-8', errors='replace').read() if os.path.isfile(p) else None
    return text[f]
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()
def look(proof):
    """[(file, case or None, 'ok' | 'no such file' | 'no such case')]"""
    out, at = [], None
    for m in re.finditer(r'([\w./-]+\.(?:cjs|mjs|py))|"([^"]{4,})"|\b(test_\w+)\b', proof):
        if m[1]:
            f = m[1] if '/' in m[1] else ('tests/' + m[1] if os.path.isfile(os.path.join(ROOT, 'tests', m[1])) else 'research/ui30/check/' + m[1])
            at = f; out.append([f, None, 'ok' if body(f) is not None else 'no such file'])
        elif at and body(at) is not None:
            c = (m[2] or m[3]); words = norm(c)[:60]
            if ' ' not in words and not m[3]: continue
            out.append([at, c[:70], 'ok' if words in norm(body(at)) else 'no such case'])
    return out
bad = 0; proved = {}
for r in rows:
    if not r['handling'].lower().startswith(('fix', 'behind')): continue
    got = look(r['how_proved']); proved[r['no']] = got
    wrong = [g for g in got if g[2] != 'ok']
    if wrong or not got:
        bad += 1; print(r['no'], '|', r['statement'][:80], '|', '; '.join(f'{g[0]} · {g[1]} · {g[2]}' for g in wrong) or 'no file named: ' + r['how_proved'][:120])
print(f"{len(proved)} corrected points, {bad} without a proof that can be found")
if '--write' in sys.argv:
    ran = json.load(open(os.path.join(os.path.dirname(LIST), 'tests_run.json'), encoding='utf-8'))
    for r in rows:
        got = proved.get(r['no'])
        if got is None: r['outcome'] = r['outcome'] or r['handling'].split(':')[0].strip()[:60]; continue
        files = {g[0] for g in got if g[0].startswith(('tests/', 'research/'))}
        r['outcome'] = ('done, test passes' if files and all(ran.get(f) for f in files) and all(g[2] == 'ok' for g in got) else 'done, looked at by hand' if not files else 'done, test not found or not run: ' + ', '.join(sorted(f for f in files if not ran.get(f)))[:120])
    tmp = LIST + '.new'
    with open(tmp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    sys.path.insert(0, ROOT)
    from apex.fsutil import replace
    replace(tmp, LIST)
    from collections import Counter
    print(Counter(r['outcome'] for r in rows).most_common(12))
