"""Nightly frozen-rule standard; writes evidence, never promotes a trading rule."""
import argparse
import json
import os
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import score, register
from apex.conductor.diary import load_days
from apex.engine import defects
from apex import config
from research.conductor.quote_comparison import book_comparison


def book_report(books, declared):
    """All books versus the account; descriptive tests cannot invent a freeze date."""
    reports = {}
    names = sorted({name for day in books.values() for name in day})
    for name in names:
        days = sorted(d for d in books if name in books[d] and 'conductor' in books[d])
        ev = score.evidence(books, name, 'conductor', days, declared)
        strata = {}
        for label in ('all', 'expiry', 'normal'):
            subset = {}
            for d, pair in ev.items():
                if label == 'all':
                    subset[d] = pair
                else:
                    filtered = tuple([t for t in ts if (str(t.get('key', '')).split('|')[2:3] == [d]) == (label == 'expiry')] for ts in pair)
                    if any(filtered):
                        subset[d] = filtered
            tests, summary = score.tests(subset, sorted(subset), name + ':' + label, perms=200)
            distinct = {(d, t.get('key'), t.get('trigger_t', t.get('t_in'))) for d, pair in subset.items() for t in pair[0]}
            tests['6_trade_count'] = (len(distinct) >= 30, f'{len(distinct)} distinct entries; provisional minimum 30')
            tests['7_forward_windows'] = (False, 'No automatic promotion: use predeclared frozen-rule windows, not these descriptive comparisons')
            strata[label] = dict(tests=tests, summary=summary, distinct_entries=len(distinct))
        reports[name] = strata
    return reports


def run(day, data):
    books, missed = load_days(str(data))
    if day not in books:
        raise ValueError(f'no completed paper record for {day}')
    books = {d: b for d, b in books.items() if d <= day}
    declared, err = defects.load_declared(str(data / 'learning/defects.json'))
    if err:
        raise ValueError('cannot score with unreadable quarantine declarations: ' + err)
    results = score.score_all(score.expand_family_rules(register.load()), books, declared)
    report = dict(day=day, scope='frozen restricted/free rule pairs; no promotion',
                  rules=results, books=book_report(books, declared),
                  recorded_quote_comparison=book_comparison(books),
                  missed_record_days=sorted(missed), defect_notes=err,
                  price_basis='recorded paper returns; no inferred bid/ask fills or costs')
    out = data / 'conductor/standard'
    out.mkdir(parents=True, exist_ok=True)
    target = out / f'{day}.json'
    tmp = target.with_suffix('.tmp')
    tmp.write_text(json.dumps(report, indent=2, default=str), encoding='utf-8')
    os.replace(tmp, target)
    return target


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('day')
    ap.add_argument('--data', type=Path, default=ROOT / 'data')
    a = ap.parse_args()
    print(run(a.day, a.data))
