"""Doc 205 offline reconciliation. No engine, live state, market feed, or policy imports.

Only the controller's completed attempts are read. Coverage is explicit for every
date. The 'all' sample follows Doc 203 by excluding the known defective date;
'all_diagnostic' retains it. These two samples are pairwise. 'triad' uses
the same dates against both baselines for a given variant. 'balanced' also
requires all five individual policies and their joint policy to be priced.
Missing or unpriced days are never assigned zero.
"""
import csv
import hashlib
import json
import math
import os
import random
import re
import statistics
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from operator import itemgetter
from pathlib import Path

B = Path(__file__).resolve().parents[3] / 'data/replay/batch/doc205'
REF = B.parent / 'doc203'
PAIR, SUMMIT = 'conductor', 'trial_summit'
NATIVE = (PAIR, SUMMIT, 'trial_plan_pressure', 'trial_entry', 'conductor_pf',
          'conductor_pl', 'conductor_pp', 'conductor_p4', 'conductor_y23')
MODELS = ('control', 'premise', 'room', 'regime', 'slot', 'state', 'combined', 'combined_plus')
ORDER = (PAIR, SUMMIT) + MODELS[1:] + ('control',) + NATIVE[2:]
PRIMARY = (PAIR, SUMMIT, 'premise', 'room', 'regime', 'slot', 'state', 'combined')
IST = timezone(timedelta(hours=5, minutes=30))
CASH, LOT = 100000, 65


def read(p):
    return json.loads(p.read_bytes())


def write(name, rows, minimum):
    path = B / 'tables' / ('results_' + name + '.csv')
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_suffix('.%s.tmp' % os.getpid())
    fields = list(dict.fromkeys(minimum.split() + [k for row in rows for k in row]))
    with tmp.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


def require(test, text):
    if not test:
        raise ValueError(text)


def fee(day, qty, price, buy):
    # Independent of apex. The October slice rule used by this study is dated.
    limit = 3510 if '2026-10-05' <= day < '2026-11-02' else 1755
    value = qty * price
    return (20 * math.ceil(qty / limit) + .0003563 * value) * 1.18 + value * (.00003 if buy else .0015)


def money(x):
    return round(x, 2) + 0.


def sumrs(xs):
    return money(math.fsum(xs))


def matches(x, y):
    return abs(x - y) < .005


def one(day, account, book, summary):
    """Check closure, native prices, whole lots, independently recomputed charges and every balance."""
    require(book['name'] == ('test_' + account if account in MODELS else account), 'account identity mismatch')
    capital, peak, last = CASH, 0., -math.inf
    fills, legs = [], Counter()
    for i, t in enumerate(book['trades']):
        qty, buy, sell = t['qty'], t['fill_entry'], t['fill_exit']
        require(t['true_fill'] and not t.get('adjustment'), f'{i}: missing true fill or adjustment')
        require(qty == LOT*t['lots'] and qty > 0 and qty % LOT == 0, f'{i}: lot violation')
        require(math.isfinite(buy) and buy > 0 and math.isfinite(sell) and sell >= 0, f'{i}: price')
        require(last <= t['t_in'] <= t['t_out'] < math.inf, f'{i}: overlapping trades or reversed clock')
        for leg in ('in', 'out'):
            ts = datetime.fromtimestamp(t['t_' + leg], IST)
            require(ts.strftime('%Y-%m-%d') == day and ts.strftime('%H:%M:%S') == t['time_' + leg],
                    f'{i}: wrong IST date or clock for {leg}')
        last = t['t_out']
        require(not t.get('trigger_t') or t['trigger_t'] <= t['t_in'], f'{i}: filled before trigger')
        bf = money(fee(day, qty, buy, True))
        sf = fee(day, qty, sell, False)
        gross = qty * (sell - buy)
        net = money(gross - (bf + sf))
        require(matches(t['buy_fee'], bf) and matches(t['fees_rs'], money(bf + sf))
                and matches(t['net_rs'], net), f'{i}: fee or net mismatch')
        require(qty * buy + bf <= capital + .011, f'{i}: order exceeds cash')
        fin, fout = t['fill_in'], t['fill_out']
        require({fin, fout} <= {'sweep', 'touch', 'ltp'}, f'{i}: unknown fill basis')
        # Sweep price depends on quantity. One more lot at the old average can
        # be misleading, so the maximal-size check applies only at flat prices.
        if fin in ('touch', 'ltp'):
            nxt = qty + LOT
            require(buy*nxt + fee(day, nxt, buy, True) > capital - 1e-8, f'{i}: unused affordable lot')
        before = capital
        capital = money(capital + net)
        require(matches(t['capital_after'], capital), f'{i}: running balance mismatch')
        peak = max(peak, capital - CASH)
        legs.update((fin, fout))
        ret = 100 * net / (qty * buy)
        trig = t.get('signal_trig') or {}
        fills.append(dict(day=day, account=account, id=i, book=t.get('src'), key=t['key'],
                          side=t.get('rr'), regime=trig.get('regime'), fillRegime=t.get('regime'),
                          trigger=t.get('trigger_t'), entry=t['t_in'], tOut=t['t_out'],
                          start=t['time_in'], end=t['time_out'], hold=round(t['t_out'] - t['t_in'], 3),
                          entryAsk=t.get('entry_ask'), exitBid=t.get('exit_bid'),
                          buy=buy, sell=sell, qty=qty, before=before, after=capital, gross=money(gross),
                          buyFee=bf, sellFee=money(sf), fees=t['fees_rs'], net=net, returnPct=round(ret, 5),
                          runner20=ret >= 20, reason=t['reason'], inBasis=fin, outBasis=fout,
                          basis=fin + '/' + fout, inWhy=t.get('fill_in_why'), outWhy=t.get('fill_out_why'),
                          unpriced=bool(t.get('unpriced') or 'ltp' in (fin, fout))))
    pnl = money(capital - CASH)
    opened = bool(book['pos'])
    require(matches(capital, book['capital']), 'ending balance mismatch')
    require(len(fills) == summary['count'] and matches(pnl, summary['net']) and opened == summary['open'],
            'worker daily totals differ')
    why = []
    if opened:
        why.append('open position')
    if any(t['unpriced'] for t in fills):
        why.append('unpriced fill')
    wins = sum(t['net'] > 0 for t in fills)
    losses = sum(t['net'] < 0 for t in fills)
    stress = sum(.0025 * t['qty'] * (t['buy'] + t['sell']) for t in fills)
    return dict(day=day, account=account, valid=not why, exclusion=', '.join(why),
                trades=len(fills), wins=wins, losses=losses, flat=len(fills)-wins-losses,
                profit=pnl, fees=sumrs(t['fees'] for t in fills), startingCash=CASH, endingCash=capital,
                runners20=sum(t['runner20'] for t in fills), swept=sum(t['basis']=='sweep/sweep' for t in fills),
                sweepLegs=legs['sweep'], touchLegs=legs['touch'], ltpLegs=legs['ltp'], open=opened,
                peakBooked=money(peak), gaveBackBooked=money(peak-pnl),
                stressAtFixedSize=money(pnl-stress), events=fills)


def identical(a, b):
    """Control must follow the same orders and account path. Ignore labels and ancillary UI metadata."""
    require(a['open'] == b['open'] and a['profit'] == b['profit'] and a['trades'] == b['trades'],
            'control differs from pair in account totals')
    fields = ('book', 'key', 'side', 'trigger', 'entry', 'tOut', 'qty', 'buy', 'sell', 'basis',
              'buyFee', 'fees', 'net', 'after', 'reason')
    for i, (x, y) in enumerate(zip(a['events'], b['events'], strict=True)):
        mismatches = [k for k in fields if x[k] != y[k]]
        require(not mismatches, f'control fill {i} differs from pair: {mismatches}')


def check_inputs(day, run, rec):
    source = read(REF / 'frames' / (day+'.json'))
    start = read(run / 'started.json')
    stop = read(run / 'finished.json')
    engine = (run / 'logs/engine.log').read_text('utf8', errors='replace')
    fast = (run / 'logs/replay.log').read_text('utf8', errors='replace')
    last = re.findall(r'fast replay: (\d+) engine steps in .*?\((?:.*?), (\d+) packets\)', fast)
    require(last, 'no final replay step and packet totals')
    steps, applied = map(int, last[-1])
    expected = {p['part']:p['sha256'] for p in source['parts']}
    rec.update(steps=stop['steps'], applied=applied, processed=stop['packets'], elapsedMin=round(stop['seconds']/60, 2),
               accounts=len(stop['accounts']), bookCount=len(start['books']),
               workerSHA=hashlib.sha256((run / 'worker.py').read_bytes()).hexdigest(),
               engineExceptions=len(re.findall(r'Traceback|Error:|Exception:', engine)),
               memBreak='loaded' if 'carry a fall top' in engine else 'unavailable' if 'mem_brk: no trade possible' in engine else 'unknown')
    require(start['day'] == stop['day'] == source['day'] == day, 'day mismatch')
    require(set(start['accounts']) == set(NATIVE) and set(stop['accounts']) == set(ORDER), 'account set')
    require(start['variants'] == dict(zip(MODELS, ('', 'A', 'B', 'C', 'D', 'E', 'ABCDE', 'ABCDE+')))
            and rec['bookCount'] == len(set(start['books'])) == 171, 'unexpected strategy set')
    manifest = read(run/'input.json')
    require(manifest['parts'] == expected, 'tape hash mismatch')
    first = read(B/'strategy.json')
    second = read(B/'strategy2.json') if (B/'strategy2.json').exists() else first
    code = manifest['code']
    require(code in (first, second) and set(first)==set(second) and
            all(first[k]==second[k] for k in first if k!='worker.py') and
            all(hashlib.sha256((run/name).read_bytes()).hexdigest() == digest for name, digest in code.items()),
            'attempt does not match frozen research files')
    session = read(run/'engine.json')
    require(session['day'] == day and session['ran_with']['champion'] == PAIR, 'native champion or date mismatch')
    require(session['books'] == start['books'] and all(session['trades'][k] == stop['accounts'][k]['count']
            for k in NATIVE), 'native book order or trade count mismatch')
    require(session['switches']['REPLAY_STEP_S'] == start['speed']['step'] == 0.1, 'engine clock mismatch')
    require(steps + 1 == stop['steps'], 'final stop tick mismatch')
    # Every boundary from the first packet through just before the last, plus
    # two final boundaries. Other frames after the last packet can add ticks.
    step_ns = 100_000_000
    minimum = max(0, (source['last'] - 1) // step_ns - source['first'] // step_ns) + 2
    require(steps >= minimum, 'clock ended before the final packet')
    require(applied == stop['packets'] == source['packets'] == int(rec['packets']), 'applied packet mismatch')
    require(all(stop['counts'].get(str(i), [0])[0] == p['packets']
                for i, p in enumerate(source['parts'], 1)), 'per-part packet mismatch')
    packet_parts = [stop['counts'][str(i)] for i, p in enumerate(source['parts'], 1) if p['packets']]
    require((packet_parts[0][1], packet_parts[-1][2], stop['backwards']) ==
            (source['first'], source['last'], source['backwards']), 'packet clock range or reversal count mismatch')
    require(not rec['engineExceptions'], 'engine exception logged')
    require(not (run/'error.txt').exists() and not (run/'suite_error.txt').exists(), 'worker exception logged')
    return stop['accounts']


def attribution(left, right):
    def index(day):
        z = {(t['book'], t['key'], t['entry']):t for t in day['events']}
        require(len(z) == day['trades'], 'duplicate entry key')
        return z
    x, y = index(left), index(right)
    removed, new, same = x.keys()-y.keys(), y.keys()-x.keys(), y.keys() & x.keys()
    early = [k for k in same if y[k]['tOut'] < x[k]['tOut']]
    # Earlier sales are comparable at identical entry exposure only. All other
    # shared deltas also include changes to cash, lot count or price.
    comparable = [k for k in early if all(x[k][c] == y[k][c] for c in ('qty', 'buy', 'buyFee'))]
    early_diff = [money(y[k]['net'] - x[k]['net']) for k in comparable]
    out = dict(gone=len(removed), avoidedLosers=sum(x[k]['net'] < 0 for k in removed),
               skippedWinners=sum(x[k]['net'] > 0 for k in removed),
               skipped20=sum(x[k]['runner20'] for k in removed), avoidedNet=sumrs(-x[k]['net'] for k in removed),
               new=len(new), newWinners=sum(y[k]['net'] > 0 for k in new), newLosses=sum(y[k]['net'] < 0 for k in new),
               newNet=sumrs(y[k]['net'] for k in new), shared=len(same),
               sharedNet=sumrs(y[k]['net'] - x[k]['net'] for k in same),
               earlierExits=len(early), sameExposureEarlier=len(comparable),
               earlierImproved=sum(v > 0 for v in early_diff), earlierHurt=sum(v < 0 for v in early_diff),
               earlierSavedNet=sumrs(v for v in early_diff if v > 0),
               earlierCostNet=sumrs(v for v in early_diff if v < 0),
               earlierWinToLoss=sum(x[k]['net'] > 0 > y[k]['net'] for k in comparable),
               earlierLossToWin=sum(x[k]['net'] < 0 < y[k]['net'] for k in comparable),
               cut20=sum(x[k]['runner20'] and not y[k]['runner20'] for k in same))
    require(matches(sum(out[k] for k in ('avoidedNet', 'newNet', 'sharedNet')),
                    right['profit']-left['profit']), 'attribution mismatch')
    return out


def totals(rows):
    paid = [x['profit'] for x in rows]
    run = peak = drawdown = 0.
    for p in paid:
        run += p
        peak = max(peak, run)
        drawdown = min(drawdown, run - peak)
    stats = {column:sum(x[column] for x in rows) for column in
             ('trades', 'wins', 'losses', 'flat', 'runners20', 'swept', 'sweepLegs', 'touchLegs', 'ltpLegs')}
    return dict(**stats, net=sumrs(paid), fees=sumrs(x['fees'] for x in rows),
                red=sum(p < 0 for p in paid), green=sum(p > 0 for p in paid), quiet=sum(not x['trades'] for x in rows),
                median=money(statistics.median(paid)), worst=min(paid), best=max(paid), drawdown=money(drawdown),
                lossPct=round(100*stats['losses']/stats['trades'], 3) if stats['trades'] else None,
                stressAtFixedSize=sumrs(x['stressAtFixedSize'] for x in rows))


@lru_cache(maxsize=12)
def resample(n):
    # Common, seeded bootstrap indices across matched samples of equal length.
    # Generate once per denominator rather than once per model pair.
    rng = random.Random('Doc205 paired dates')
    return tuple(itemgetter(*rng.choices(range(n), k=n)) for _ in range(2500))


def comparison(base, variant, sample, days, data, contrib):
    a = totals([data[d, base] for d in days])
    b = totals([data[d, variant] for d in days])
    diff = [money(data[d, variant]['profit'] - data[d, base]['profit']) for d in days]
    ranked = sorted(zip(days, diff), key=lambda x:-x[1])
    n, mid = len(days), len(days)//2
    interval = (None, None)
    if n >= 3 and min(diff) == max(diff):
        interval = (sumrs(diff),) * 2
    elif n >= 3:
        draws = sorted(sum(choose(diff)) for choose in resample(n))
        interval = money(draws[62]), money(draws[2437])
    effect = Counter()
    for d in days:
        effect.update(contrib[d])
    return dict(sample=sample, base=base, variant=variant, days=n, fromDay=days[0], lastDay=days[-1],
                sampleDates='|'.join(days),
                net=b.pop('net'), baseNet=a['net'], delta=sumrs(diff),
                baseTr=a['trades'], baseLoss=a['losses'], baseWins=a['wins'], baseRed=a['red'],
                baseRunners20=a['runners20'], baseFees=a['fees'], baseLossPct=a['lossPct'],
                tradeChange=b['trades']-a['trades'], lossChange=b['losses']-a['losses'], redChange=b['red']-a['red'],
                better=sum(p>0 for p in diff), worse=sum(p<0 for p in diff), medianGain=money(statistics.median(diff)),
                bestGainDay=ranked[0][0], bestGain=ranked[0][1],
                exBest=sumrs(x[1] for x in ranked[1:]) if n>1 else None,
                exBestTwo=sumrs(x[1] for x in ranked[2:]) if n>2 else None,
                first=sumrs(diff[:mid]) if mid else None, second=sumrs(diff[mid:]), lastHalfFrom=days[mid],
                CI025=interval[0], CI975=interval[1],
                stressDelta=money(b['stressAtFixedSize']-a['stressAtFixedSize']),
                **b, **{k:money(v) if k.endswith('Net') else v for k, v in effect.items()})


def generate():
    with (REF/'tables/tape_quality.csv').open(encoding='utf-8-sig') as f:
        quality = {x['day']:x for x in csv.DictReader(f)}
    status = read(B/'current.json' if (B/'current.json').exists() else B/'status.json')
    inventory = read(B/'inventory.json')
    dates = sorted(k for k, v in inventory.items() if v['eligible']) if isinstance(inventory, dict) else sorted(inventory)
    require(set(dates) == set(quality), 'inventory does not match independent tape scan')
    require(set(status['done']) <= set(dates), 'unrecognized completed session')
    running = {v[1] if isinstance(v, list) else v.get('day', k) for k,v in status.get('running', {}).items()}
    records, data, daily, fills, wide, contrasts, changes, errors = {}, {}, [], [], [], [], [], []
    for d in dates:
        rid = status['done'].get(d)
        state = 'failed' if d in status.get('failed', {}) else 'running' if d in running else 'queued'
        rec = records[d] = dict(**quality[d], run=rid, state=state, controlMatch=None, verified=False)
        if rid is None:
            if state == 'failed':
                errors.append(dict(day=d, account='', severity='failed', reason='controller reported failed session'))
            continue
        rec['state'] = 'invalid'
        run = B / 'sessions' / rid
        account = ''
        try:
            summary = check_inputs(d, run, rec)
            db = read(run/'accounts.json')
            require(set(db) == set(ORDER), 'stored accounts differ from expected')
            local = {}
            for account in ORDER:
                local[account] = one(d, account, db[account], summary[account])
            account = 'control'
            rec['controlMatch'] = False
            identical(local[PAIR], local['control'])
            rec.update(state='complete', verified=True, controlMatch=True)
        except (ValueError, TypeError, KeyError, IndexError, OSError, ArithmeticError) as exc:
            errors.append(dict(day=d, account=account, severity='invalid', reason=str(exc)))
            continue
        for account, row in local.items():
            row.update(whole=rec['whole'], knownDefect=rec['knownDefect'])
            for base, col in ((PAIR, 'deltaPair'), (SUMMIT, 'deltaSummit')):
                row[col] = money(row['profit'] - local[base]['profit']) if row['valid'] and local[base]['valid'] else None
            if not row['valid']:
                errors.append(dict(day=d, account=account, severity='excluded', reason=row['exclusion']))
            data[d,account] = row
            daily.append({k:v for k, v in row.items() if k != 'events'})
            fills.extend(dict(t, validAccountDay=row['valid'], knownDefect=rec['knownDefect']) for t in row['events'])
    balanced = [d for d in dates if records[d]['knownDefect'] != 'True'
                and all((d,k) in data and data[d,k]['valid'] for k in PRIMARY)]
    for d in dates:
        rec = records[d]
        view = {k:rec[k] for k in ('day', 'state', 'whole', 'knownDefect', 'badParts', 'largestGap')}
        view['balanced'] = d in balanced
        for col in ('net', 'trades', 'wins', 'losses', 'fees', 'runners20'):
            for k in ORDER:
                x = data.get((d,k))
                view[k + '_' + col] = x['profit' if col == 'net' else col] if x and x['valid'] else None
        wide.append(view)
    for base in (PAIR, SUMMIT):
        for variant in ORDER:
            common = [d for d in dates if (d, variant) in data and data[d, base]['valid'] and data[d, variant]['valid']]
            contrib = {d:attribution(data[d, base], data[d, variant]) for d in common}
            changes.extend(dict(day=d, base=base, variant=variant, knownDefect=records[d]['knownDefect'], **v)
                           for d,v in contrib.items())
            normal = [d for d in common if records[d]['knownDefect'] != 'True']
            groups = {'all':normal, 'unbroken':[d for d in normal if records[d]['whole'] == 'True'],
                      'all_diagnostic':common,
                      'triad':[d for d in normal if data[d,PAIR]['valid'] and data[d,SUMMIT]['valid']],
                      'omit_two':[d for d in normal if d not in ('2026-11-17', '2026-12-08')],
                      'sweep_only':[d for d in normal if not (data[d,base]['touchLegs'] or data[d,variant]['touchLegs'])]}
            if variant in PRIMARY:
                groups['balanced'] = balanced
                groups['balanced_unbroken'] = [d for d in balanced if records[d]['whole'] == 'True']
            for sample, days in groups.items():
                if days:
                    contrasts.append(comparison(base, variant, sample, days, data, contrib))
    write('coverage', list(records.values()), 'day state run verified controlMatch')
    write('daywise', wide, 'day state whole knownDefect')
    write('daily', daily, 'day account valid profit trades wins losses fees runners20 deltaPair deltaSummit')
    write('fills', fills, 'day account id book key start end net')
    write('comparison', contrasts, 'sample base variant days net baseNet delta')
    write('attribution', changes, 'day base variant')
    write('errors', errors, 'day account severity reason')
    print('Verified', sum(r['verified'] for r in records.values()), '/', len(dates),
          'dates,', len(fills), 'trades,', len(contrasts), 'comparisons,', len(errors), 'issues or exclusions')
    return int(any(x['severity'] != 'excluded' for x in errors))


if __name__ == '__main__':
    sys.exit(generate())
