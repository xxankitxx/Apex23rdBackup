"""Check historical *prefixes* against report205's reconciled executions.

No replays, no live imports. Run after report205.py. The old attempts are
incomplete. They establish the first N closes, in order, per account and day.
Their clock display truncates to seconds. An extra close strictly before that
second contradicts the old prefix, but a later close is outside the test.
These are execution consistency tests, never additional performance samples.
"""
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal

from report205 import B, REF, NATIVE, ORDER, read, require, write

INTERIM = B / 'interim'
FIELDS = ('book key side regime fillRegime trigger entry tOut start end entryAsk exitBid '
          'buy sell qty after fees net reason inBasis outBasis basis inWhy outWhy unpriced').split()
EXTRA = 'before gross buyFee sellFee runner20 hold returnPct'.split()
NUMERIC = set('trigger entry tOut entryAsk exitBid buy sell qty after fees net before gross '
              'buyFee sellFee hold returnPct'.split())


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def ledger(trades, daily, accounts):
    groups = {(r['day'], r['account']): [] for r in daily}
    require(len(groups) == len(daily), 'duplicate daily account')
    for t in trades:
        groups[t['day'], t['account']].append(t)
    for r in daily:
        d, a = r['day'], r['account']
        entries = groups[d, a]
        entries.sort(key=lambda t: int(t['id']))
        require([int(t['id']) for t in entries] == list(range(int(r['trades']))),
                f'non-contiguous prefix or wrong count {d} {a}')
        require(sum(Decimal(t['net']) for t in entries) == Decimal(r.get('profit', r.get('net'))),
                f'daily net mismatch {d} {a}')
    for d in {d for d, a in groups}:
        require({a for day, a in groups if day == d} == set(accounts), f'account set {d}')
    return groups


def histories():
    # current_fills.csv duplicates ac_pause_fills.csv. Never pool these as
    # independent fills, even for the two remaining Doc 203 session attempts.
    for name in ('interrupted_current', 'ac_pause'):
        def prior(kind):
            return rows(REF / 'tables' / f'{name}_{kind}.csv')
        groups = ledger(prior('fills'), prior('daily'), NATIVE)
        for r in prior('inputs'):
            yield name, REF, r['day'], r['run'], r['marketAsOf'], r['workerSHA'], groups
    def partial(kind):
        return rows(INTERIM / 'tables' / f'results_partial_{kind}.csv')
    groups = ledger(partial('fills'), partial('accounts'), ORDER)
    runs = read(INTERIM / 'status_at_ac_hold.json')['running']
    sha = read(INTERIM / 'freeze_before_part_check' / 'strategy.json')['worker.py']
    for _, d, rid in sorted(runs.values(), key=lambda r: r[1]):
        pulse = read(INTERIM / 'sessions' / rid / 'pulse.json')
        yield 'interim205', B, d, rid, pulse['market'], sha, groups


def inputs(root, d, rid, sha, cutoff, groups, new):
    prev = root / 'sessions' / rid
    from_old = read(prev / 'input.json')
    started = read(prev / 'started.json')
    pulse = read((INTERIM if root == B else root) / 'sessions' / rid / 'pulse.json')
    accounts = ORDER if root == B else NATIVE
    counts = {k: len(groups[d, k]) for k in accounts}
    require(pulse['day'] == d and pulse['market'] >= cutoff and pulse['closed'] == counts,
            f'prefix differs from saved pulse {rid}')
    require(all(t['end'] <= cutoff for k in accounts for t in groups[d, k]),
            f'prefix exceeds displayed clock {rid}')
    require(hashlib.sha256((prev / 'worker.py').read_bytes()).hexdigest() == sha, f'old worker {rid}')
    tape = read(B / 'tapes.json')[d]
    require(from_old['parts'] == {r['part']: r['sha256'] for r in tape['parts']}, f'old tape {rid}')
    if not new:
        return []
    latest = read(new / 'input.json')
    now = read(new / 'started.json')
    issues = [k for k in ('parts', 'seeds') if from_old[k] != latest[k]]
    issues += [k for k in ('accounts', 'day', 'books', 'rules', 'policies', 'prior') if started[k] != now[k]]
    if root == B:
        # The verifier for metadata-only parts changed. Check every other
        # strategy file independently, along with the account definitions.
        issues += [k for k in ('variants', 'speed') if started[k] != now[k]]
        for k in set(from_old['code']) | set(latest['code']):
            if k != 'worker.py' and from_old['code'].get(k) != latest['code'].get(k):
                issues.append(k)
    return sorted(issues)


def differences(x, y, interim):
    # Do not compare string formatting. Doc 203 writes the derived hold and
    # return percentages at lower precision, so recreate them from raw fields.
    for k in FIELDS + EXTRA if interim else FIELDS + ['hold', 'returnPct']:
        a, b = x[k], y[k]
        if not interim and k == 'hold':
            b = str(round(float(y['tOut']) - float(y['entry']), 2))
        if not interim and k == 'returnPct':
            b = str(round(100 * float(y['net']) / (int(y['qty']) * float(y['buy'])), 4))
        if a == b or (k in NUMERIC and a and b and Decimal(a) == Decimal(b)):
            continue
        yield k, a, b


def compare(old, current, cutoff, interim, blocked=''):
    """Strict execution order. Do not realign after a divergence or match on P&L."""
    for i, x in enumerate(old):
        if blocked:
            yield i, blocked, x, None, []
        elif i >= len(current):
            yield i, 'missing', x, None, []
        else:
            y = current[i]
            diff = list(differences(x, y, interim))
            yield i, 'changed' if diff else 'match', x, y, diff
    if not blocked:
        for i in range(len(old), len(current)):
            y = current[i]
            if y['end'] < cutoff:
                yield i, 'unexpected_earlier', None, y, []


def counts(records):
    c = Counter(x['result'] for x in records)
    return {k: c[k] for k in ('match', 'changed', 'missing', 'unexpected_earlier', 'pending', 'input_mismatch')}


def summarize(records, unique):
    if unique:
        grouped = defaultdict(list)
        for r in records:
            grouped[r['day'], r['account'], r['id']].append(r)
        # A duplicate exit is a match only if all available copies agree.
        severity = ['match', 'pending', 'input_mismatch', 'unexpected_earlier', 'missing', 'changed']
        records = [max(group, key=lambda r: severity.index(r['result'])) for group in grouped.values()]
    return dict(rows=len(records), unpricedPrior=sum(r['priorUnpriced'] == 'True' for r in records),
                **counts(records))


def run():
    require(read(REF / 'freeze2.json') == read(B / 'freeze2.json'), 'different frozen native inputs')
    def latest(kind):
        return rows(B / 'tables' / f'results_{kind}.csv')
    valid = {r['day']: r['run'] for r in latest('coverage') if r['verified'] == 'True'}
    current = ledger(latest('fills'), latest('daily'), ORDER)
    require(set(valid) == {d for d, _ in current}, 'regenerate report205 tables together')
    daily, checks, changes = [], [], []
    for name, root, d, rid, cutoff, sha, groups in histories():
        attempt = valid.get(d)
        new = B / 'sessions' / attempt if attempt else None
        issues = inputs(root, d, rid, sha, cutoff, groups, new)
        blocked = 'pending' if not attempt else 'input_mismatch' if issues else ''
        for k in ORDER if root == B else NATIVE:
            old = groups[d, k]
            fields = dict(source=name, day=d, account=k, priorRun=rid, currentRun=attempt, asOf=cutoff)
            result = []
            for i, label, x, y, diff in compare(old, current.get((d, k), []), cutoff, root == B, blocked):
                key = dict(**fields, id=i, result=label)
                result.append(dict(**key, priorUnpriced=(x or {}).get('unpriced'),
                                   priorKey=(x or {}).get('key'), currentKey=(y or {}).get('key'),
                                   priorEnd=(x or {}).get('end'), currentEnd=(y or {}).get('end'),
                                   priorNet=(x or {}).get('net'), currentNet=(y or {}).get('net'),
                                   changedFields='|'.join(f for f, _, _ in diff)))
                changes.extend(dict(**key, field=f, prior=a, current=b) for f, a, b in diff)
            checks.extend(result)
            status = blocked or ('mismatch' if any(r['result'] != 'match' for r in result)
                                 else 'match' if old else 'no_prior_exits')
            daily.append(dict(**fields, status=status, inputIssues='|'.join(issues),
                              priorRows=len(old), **counts(result)))
    summary = []
    for label, names, unique in [('interrupted_current', {'interrupted_current'}, False),
                                 ('ac_pause', {'ac_pause'}, False),
                                 ('interim205', {'interim205'}, False),
                                 ('native203_unique', {'interrupted_current', 'ac_pause'}, True),
                                 ('all_unique', {r['source'] for r in daily}, True)]:
        subset = [r for r in daily if r['source'] in names]
        stats = summarize([r for r in checks if r['source'] in names], unique)
        summary.append(dict(source=label, dates=len({r['day'] for r in subset}),
                            verifiedDates=len({r['day'] for r in subset if r['currentRun']}),
                            **stats))
        print(label, stats)
    for kind, data in [('summary', summary), ('daily', daily), ('fills', checks), ('diffs', changes)]:
        write('prefix_' + kind, data, 'source' if kind == 'summary' else
              'source day account id field prior current' if kind == 'diffs' else 'source day account')
    return int(any(r['status'] in ('mismatch', 'input_mismatch') for r in daily))


if __name__ == '__main__':
    raise SystemExit(run())
