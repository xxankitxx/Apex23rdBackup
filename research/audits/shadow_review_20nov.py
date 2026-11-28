"""Reproducible live-paper comparison. No replay or fitted threshold enters this report."""
import json
import math
import hashlib
from pathlib import Path
from research.conductor.quote_comparison import reprice

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'data/research/shadow_review_20nov'


def trades(book):
    return [t for t in book.get('trades', []) if t.get('exit') is not None and not t.get('adjustment')]


def quoted(book, friction=0.):
    return reprice(book, friction)['return_pct']


def main():
    books = {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT / 'data/paper').glob('2026-11-*.json'))
             if '2026-11-09' <= p.stem <= '2026-11-20'}
    windows = {'live_nine': list(books), 'forward_four': [d for d in books if d >= '2026-11-17'],
               'normal_three': [d for d in books if d >= '2026-11-18'],
               'normal_seven': [d for d in books if d not in ('2026-11-09', '2026-11-17')]}
    report = {'windows': {}, 'today_trades': {}, 'price_basis': 'gross recorded paper capital; ask/bid resimulation; friction is sensitivity, not statutory costs'}
    report['paper_sha256'] = {d: hashlib.sha256((ROOT/'data/paper'/f'{d}.json').read_bytes()).hexdigest() for d in books}
    names = sorted(set.union(*(set(b) for b in books.values())))
    for label, days in windows.items():
        rows = []
        for name in names:
            if not all(name in books[d] for d in days):
                continue
            daily = [100 * (books[d][name]['capital'] / 100000 - 1) for d in days]
            ts = [t for d in days for t in trades(books[d][name])]
            q = [quoted(books[d][name]) for d in days]
            stress = [quoted(books[d][name], .005) for d in days]
            base = [100 * (books[d]['conductor']['capital'] / 100000 - 1) for d in days]
            baseq = [quoted(books[d]['conductor']) for d in days]
            rows.append(dict(book=name, days=days, n=len(ts), wins=sum(t.get('ret_pct', 0)>0 for t in ts),
                daily=[round(x,4) for x in daily], sum_daily=round(sum(daily),4),
                without_best=round(sum(daily)-max(daily),4), worst=round(min(daily),4),
                better_days=sum(a>b+.005 for a,b in zip(daily,base)),
                quoted_daily=q, quoted_sum=round(sum(q),4) if None not in q else None,
                quoted_better_days=sum(a>b+.005 for a,b in zip(q,baseq)) if None not in q+baseq else None,
                stress_50bp_sum=round(sum(stress),4) if None not in stress else None,
                sum_trade_pct=round(sum(t.get('ret_pct',0) for t in ts),4),
                peak_then_loss=sum(t.get('peak_bid',0)>t['entry']*1.05 and t.get('ret_pct',0)<0 for t in ts)))
        report['windows'][label] = sorted(rows, key=lambda x:x['sum_daily'], reverse=True)
    for name in ('conductor','conductor_f3','fx_c20_9y','c20_9y','ch_break','t28_fill','t28_fwd','apex_edge'):
        report['today_trades'][name] = [{k:t.get(k) for k in ('src','key','time_in','time_out','entry','exit','ret_pct','peak_bid','hold_s','reason','entry_ask','exit_bid')}
                                      for t in trades(books['2026-11-20'][name])]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'comparison.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    for label in windows:
        print(label)
        for r in report['windows'][label]:
            if r['book'] in ('conductor','conductor_f3','fx_c20_9y','c20_9y','ch_break','conductor_candidate','conductor_f7','conductor_rt'):
                print(r)


if __name__ == '__main__':
    main()
