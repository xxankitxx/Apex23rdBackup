"""Read only verified Doc 205 end-of-day books. No engine imports or new simulation.

The paper file contains two accounting methods. In a Conductor account, the
native booked amount is net of fees at the account's own prices and quantity.
A source book updates its own cash at the signal prices, before fees. Its fixed
quantity fee sensitivity is *not* a funded or executable account. A source
crossing the all-in cash limit after those charges is explicitly flagged.

No book switch, filter or counterfactual is tested here. The adoption table
uses only actual accepted closures in the nine native controls, so it cannot
price a refusal. The same opportunity can be copied by multiple accounts.
No amounts across books or accounts are additive.
"""
import csv
import math
import os
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from report205 import (B, CASH, LOT, IST, NATIVE, PAIR, SUMMIT, fee, identical,
                       matches, money, one, read, require, sumrs, write)

ACCOUNT = 'account_after_fees'
SOURCE = 'source_before_fees'
MISSING = 'UNKNOWN_TRIGGER'
SAMPLES = ('verified_ex_defect', 'stricter_tapes')


def csvrows(name):
    with (B / 'tables' / ('results_' + name + '.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def progress(stage, complete, total):
    value = os.environ.get('CODEX_ACTIVITY_FILE')
    if value:
        # This sidecar belongs to the user-invoked report command only.
        import json
        path = Path(value)
        tmp = path.with_suffix('.native.tmp')
        tmp.write_text(json.dumps(dict(stage=stage, completed=complete, total=total)), encoding='utf8')
        for i in range(60):
            try:
                os.replace(tmp, path)
                break
            except PermissionError:
                if i == 59:
                    raise
                time.sleep(.05)


def signal_ledger(day, name, book):
    """Replicate only the source's documented gross accounting at its actual quantity."""
    capital, after_fees, previous = CASH, CASH, -math.inf
    result = []
    for i, t in enumerate(book['trades']):
        qty, buy, sell = t['qty'], t['entry'], t['exit']
        require(not t.get('true_fill') and not t.get('adjustment') and t.get('net_rs') is None,
                f'{i} mixed accounting or adjustment')
        require(math.isfinite(buy) and buy > 0 and math.isfinite(sell) and sell >= 0, f'{i} invalid price')
        require(previous <= t['t_in'] <= t['t_out'] < math.inf, f'{i} invalid or overlapping clock')
        previous = t['t_out']
        for leg in ('in', 'out'):
            stamp = datetime.fromtimestamp(t['t_' + leg], IST)
            require(stamp.strftime('%Y-%m-%d') == day and stamp.strftime('%H:%M:%S') == t['time_' + leg],
                    f'{i} clock outside session')
        tick = round(buy * 100)
        lots = (round(capital*100)//(tick*LOT) if tick and abs(buy*100-tick) <= 1e-7
                else int(capital/(buy*LOT)))
        require(t['lots'] == lots and qty == LOT*lots and qty > 0, f'{i} source sizing mismatch')
        gross = money((sell-buy)*qty)
        capital = money(capital + gross)
        require(matches(t['pnl_rs'], gross) and matches(t['capital_after'], capital),
                f'{i} source gross or running balance mismatch')
        bf, sf = money(fee(day, qty, buy, True)), fee(day, qty, sell, False)
        adjusted = money((sell-buy)*qty - (bf+sf))
        result.append(dict(sourceGross=gross, feeOnlySameQty=money(bf+sf),
                           feeOnlySameQtyPnl=adjusted, unfundedSameQty=buy*qty+bf > after_fees+.011,
                           priceBasis='source/source', paid=buy, sold=sell))
        after_fees = money(after_fees+adjusted)
    require(matches(capital, book['capital']), 'source ending balance mismatch')
    return result


def priced_ledger(day, name, book, summary, control):
    # Shares the independent cash and fee reconstruction used by report205.
    row = one(day, name, book, summary)
    if control is not None:
        identical(row, one(day, name, control, summary))
        for raw, compact in zip(book['trades'], control['trades'], strict=True):
            for k in ('signal_trig', 'regime', 'unpriced', 'capital_after'):
                require(raw.get(k) == compact.get(k), f'{name} differs from control in {k}')
    return [dict(net=t['net'], fees=t['fees'], fillGross=t['gross'], priceBasis=t['basis'],
                 paid=t['buy'], sold=t['sell'], unpriced=t['unpriced'])
            for t in row['events']]


def event(raw, amounts, i):
    at = raw.get('trigger_t')
    trig = raw.get('signal_trig') or {}
    regime = (trig.get('regime') if isinstance(trig, dict) and at else None) or MISSING
    require(not at or at <= raw['t_in'], f'{i} trigger after fill')
    return dict(id=i, source=raw.get('src'), key=raw['key'], side=raw.get('rr'),
                trigger=at, entry=raw['t_in'], start=raw['time_in'], end=raw['time_out'],
                holdSec=round(raw['t_out']-raw['t_in'], 3), qty=raw['qty'], triggerRegime=regime,
                fillRegime=raw.get('regime'), gap=bool(raw.get('gap')), staleExit=bool(raw.get('stale_exit')),
                reason=raw.get('reason'), **amounts)


def measures(events, method):
    field = 'net' if method == ACCOUNT else 'sourceGross'
    amounts = [t[field] for t in events]
    ans = dict(closes=len(events), wins=sum(x > 0 for x in amounts), losses=sum(x < 0 for x in amounts),
               flats=sum(x == 0 for x in amounts), gapTrades=sum(t['gap'] for t in events),
               staleExits=sum(t['staleExit'] for t in events), missingTriggerRegime=sum(
                   t['triggerRegime'] == MISSING for t in events),
               changedByFill=sum(t['triggerRegime'] != MISSING and bool(t['fillRegime']) and
                                 t['triggerRegime'] != t['fillRegime'] for t in events))
    if method == ACCOUNT:
        ans.update(net=sumrs(amounts), fees=sumrs(t['fees'] for t in events),
                   fullSweep=sum(t['priceBasis'] == 'sweep/sweep' for t in events),
                   touchLegs=sum(t['priceBasis'].count('touch') for t in events),
                   net20=sum(100*t['net']/(t['qty']*t['paid']) >= 20 for t in events))
    else:
        ans.update(sourceGross=sumrs(amounts),
                   feeOnlySameQty=sumrs(t['feeOnlySameQty'] for t in events),
                   feeOnlySameQtyPnl=sumrs(t['feeOnlySameQtyPnl'] for t in events),
                   unfundedSameQty=sum(t['unfundedSameQty'] for t in events))
    return ans


def process_date(cov, reported):
    day = cov['day']
    base = B/'sessions'/cov['run']
    paper = read(base/'paper'/(day+'.json'))
    engine, started = read(base/'engine.json'), read(base/'started.json')
    require(day == started['day'] == engine['day'], f'{day} session identity')
    require(len(paper) == 171 and list(paper) == engine['books'] == started['books'], f'{day} native book order')
    stops, controls = read(base/'finished.json')['accounts'], read(base/'accounts.json')
    require(set(started['accounts']) == set(NATIVE), f'{day} control set')
    # A leader or follower may exit independently. Match only the actual source entry.
    idx = defaultdict(list)
    for name, book in paper.items():
        for t in book['trades'] + ([book['pos']] if book['pos'] else []):
            idx[name, t.get('key'), t.get('trigger_t'), t.get('t_in')].append(t)
    daily, fills = [], []
    for name, book in paper.items():
        isctl = name in NATIVE
        method = ACCOUNT if book['p'].get('conductor') else SOURCE
        flag = dict(day=day, book=name, basis=method, control=isctl, whole=cov['whole']=='True',
                    defect=cov['knownDefect']=='True')
        raw = book['trades']
        require(book['day'] == day and book['name'] == name and len(raw) == engine['trades'][name],
                f'{day} {name} book metadata')
        row = dict(**flag, recordedCloses=len(raw), open=bool(book['pos']),
                   pendingOwner=bool(book.get('owner')), endingCash=book['capital'])
        problems = []
        if row['open']:
            problems.append('open position')
        if any(t.get('unpriced') or 'ltp' in (t.get('fill_in'), t.get('fill_out')) for t in raw):
            problems.append('unpriced fill')
        if any(t.get('adjustment') for t in raw):
            problems.append('account adjustment')
        events = []
        try:
            if method == ACCOUNT:
                summary = stops[name] if isctl else dict(net=money(book['capital']-CASH), count=len(raw),
                                                         open=bool(book['pos']))
                calc = priced_ledger(day, name, book, summary, controls[name] if isctl else None)
            else:
                require(not isctl, 'control account missing conductor flag')
                calc = signal_ledger(day, name, book)
            events = [event(t, extra, n) for n,(t, extra) in enumerate(zip(raw,calc,strict=True))]
            if isctl:
                reported_day = reported[day,name]
                require(int(reported_day['trades']) == len(raw) and
                        matches(float(reported_day['profit']), book['capital']-CASH) and
                        matches(float(reported_day['fees']), sumrs(t['fees'] for t in events)) and
                        (reported_day['valid']=='True') == (not problems),
                        f'{day} {name} inconsistent with reported control')
            for t in events:
                if method == ACCOUNT:
                    source = idx.get((t['source'], t['key'], t['trigger'], t['entry']), [])
                    t['sourceEntryMatch'] = bool(t['trigger']) and len(source) == 1 and (
                        (source[0].get('signal_trig') or {}).get('regime') or MISSING) == t['triggerRegime']
            row['reconciled'] = True
        except (KeyError, ValueError, TypeError, ArithmeticError) as err:
            if isctl:
                raise ValueError(f'{day} {name} control reconciliation failed') from err
            problems.append('accounting check failed - '+str(err))
            row['reconciled'] = False
        row.update(valid=not problems, exclusion=' | '.join(problems))
        if not problems:
            row.update(measures(events, method))
        daily.append(row)
        fills.extend(dict(**flag, valid=not problems, **t) for t in events)
    return daily, fills


def aggregate(daily, fills, verified):
    accounts = defaultdict(list)
    by_day = {}
    groups = defaultdict(list)
    regimes, summary, adoptions = [], [], []
    for row in daily:
        accounts[row['book']].append(row)
        by_day[row['book'],row['day']]=row
    for t in fills:
        groups[t['book']].append(t)
    for sample in SAMPLES:
        dates = {c['day'] for c in verified if c['knownDefect'] != 'True'
                 and (sample != 'stricter_tapes' or c['whole'] == 'True')}
        for name, records in accounts.items():
            methods = {row['basis'] for row in records}
            require(len(methods) == 1, f'{name} changed basis')
            method = next(iter(methods))
            label = dict(sample=sample, book=name, basis=method, control=name in NATIVE)
            rows = [r for r in records if r['day'] in dates and r['valid']]
            usable = {r['day'] for r in rows}
            events = [t for t in groups[name] if t['day'] in usable]
            info = dict(**label, datesAvailable=len(dates), datesUsed=len(rows),
                        datesExcluded=len(dates)-len(rows), datesWithTrades=sum(bool(r['closes']) for r in rows),
                        datesNoClose=sum(not r['closes'] for r in rows),
                        dates='|'.join(sorted(usable)))
            summary.append(info)
            if not rows:
                continue
            field = 'net' if method == ACCOUNT else 'sourceGross'
            amounts = [r[field] for r in rows]
            info.update(measures(events,method), green=sum(n>0 for n in amounts),
                        red=sum(n<0 for n in amounts), best=max(amounts), worst=min(amounts),
                        excludingBestDay=sumrs(sorted(amounts)[:-1]) if len(amounts) > 1 else None)
            require(matches(sumrs(amounts),info[field]), f'{name} summary mismatch')
            if method == ACCOUNT:
                # Matched dates for each candidate. No ranking between unequal samples.
                for control, title in [(PAIR,'Pair'),(SUMMIT,'Summit')]:
                    shared = [r for r in rows if by_day[control, r['day']]['valid']]
                    info['daysVs'+title] = len(shared)
                    if shared:
                        info['deltaVs'+title] = sumrs(r[field]-by_day[control,r['day']][field] for r in shared)
            per_regime, per_copy = defaultdict(list), defaultdict(list)
            for t in events:
                per_regime[t['triggerRegime']].append(t)
                if name in NATIVE:
                    src = t['source'] if t['sourceEntryMatch'] else 'UNMATCHED_SOURCE_ENTRY'
                    per_copy[src,t['triggerRegime']].append(t)
            require(len(events) == sum(len(z) for z in per_regime.values()), 'regime counts')
            for rg, group in sorted(per_regime.items()):
                regimes.append(dict(**label, triggerRegime=rg, bookDates=len(usable),
                                    datesWithCloses=len({t['day'] for t in group}), **measures(group,method)))
            if name in NATIVE:
                require(matches(sumrs(t['net'] for group in per_copy.values() for t in group), info[field]),
                        f'{name} adoption totals')
                for (src,rg), group in sorted(per_copy.items()):
                    adoptions.append(dict(sample=sample, account=name, source=src, triggerRegime=rg,
                                          accountDates=len(usable), datesWithCloses=len({t['day'] for t in group}),
                                          **measures(group,method)))
    return summary, regimes, adoptions


def build(verified, reported, emit=False):
    daily, fills, coverage = [], [], []
    require(verified and len(verified) == len({r['day'] for r in verified}), 'no dates or duplicate dates')
    roster = None
    for i,cov in enumerate(verified):
        day=cov['day']
        require(cov['verified']=='True' and cov['state']=='complete', f'{day} incomplete date')
        if emit:
            progress('Reconciling native books on '+day, i, len(verified))
        rows, trades=process_date(cov,reported)
        names={row['book'] for row in rows}
        if roster is None:
            roster=names
        require(names == roster and len(names)==171, f'{day} different native roster')
        counts=Counter(row['basis'] for row in rows)
        coverage.append(dict(day=day,run=cov['run'],knownDefect=cov['knownDefect'],whole=cov['whole'],
                             books=len(rows),accounts=counts[ACCOUNT],sources=counts[SOURCE],
                             controlsMatched=sum(x['control'] for x in rows),
                             rawCloses=sum(row['recordedCloses'] for row in rows),
                             accountingChecked=sum(row['reconciled'] for row in rows),
                             unusableBookDates=sum(not row['valid'] for row in rows),
                             missingControlSource=sum(t['control'] and not t['sourceEntryMatch'] for t in trades)))
        daily.extend(rows)
        fills.extend(trades)
    summary, regimes, adoptions=aggregate(daily,fills,verified)
    tables=dict(coverage=coverage,daily=daily,fills=fills,summary=summary,regime=regimes,adoptions=adoptions,
                exclusions=[r for r in daily if not r['valid']])
    if emit:
        progress('Writing source and account tables',len(verified),len(verified))
        for name, data in tables.items():
            header={'coverage':'day run','summary':'sample book basis','regime':'sample book basis triggerRegime',
                    'adoptions':'sample account source triggerRegime'}.get(name,'day book basis')
            write('native_'+name,data,header)
    print('Native audit',len(verified),'dates',len(daily),'book days',len(fills),'closes',
          sum(t['controlsMatched'] for t in coverage),'control days',len(tables['exclusions']),'excluded book days')
    print('Accounting failures',sum(not row['reconciled'] for row in daily),
          'unmatched copied control entries',sum(t['missingControlSource'] for t in coverage))
    return tables


def main():
    verified=[r for r in csvrows('coverage') if r['verified']=='True']
    reported={(r['day'],r['account']):r for r in csvrows('daily') if r['account'] in NATIVE}
    tables=build(verified,reported,emit=True)
    return int(any(not row['reconciled'] for row in tables['daily']))


if __name__=='__main__':
    raise SystemExit(main())

