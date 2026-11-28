"""One exploratory account: t28_fwd then t28_fill, normal sessions only.

Selected after viewing the component results. NOT held-out or forward evidence.
Uses saved triggers/fills and the shared account simulator; lapsed source
orders are absent from completed-trade records. No forced takeover or slicing.
"""
import copy
import json
from pathlib import Path

from apex.conductor.account_sim import simulate_day
from research.conductor.quote_comparison import reprice

ROOT = Path(__file__).resolve().parents[2]
NAMES = ('t28_fwd', 't28_fill')


def main():
    rows = []
    members = [dict(book=n, rule=None, tier=1, standing='full', ret_per_trade=0) for n in NAMES]
    for path in sorted((ROOT/'data/paper').glob('2026-11-*.json')):
        day = path.stem
        if not '2026-11-09' <= day <= '2026-11-20':
            continue
        source = json.loads(path.read_text(encoding='utf-8'))
        if not all(n in source for n in NAMES):
            continue
        row = {'day':day}
        for label, friction in [('quote',0), ('stress50bp',.005)]:
            books = copy.deepcopy({n:source[n] for n in NAMES})
            if any(reprice(b)['return_pct'] is None for b in books.values()):
                row[label] = {'invalid': 'incomplete quote records'}
                continue
            for b in books.values():
                for t in b['trades']:
                    t['entry'], t['exit'] = t['entry_ask'], t['exit_bid'] - t['entry_ask'] * friction
                    t['ret_pct'] = 100*(t['exit']/t['entry']-1)
            def admit(trig, member, trade, taken, all_books):
                expiry = str(trade.get('key','')).split('|')[2:3]
                return None if expiry and expiry[0] > day else 'normal sessions only'
            row[label] = simulate_day(day, books, members, list(NAMES), reg={}, admit=admit)
        rows.append(row)
        print(day, [(k, row[k].get('n'), row[k].get('ret_day_pct')) for k in ('quote','stress50bp')], flush=True)
    out = ROOT/'data/research/shadow_review_20nov/normal_duo.json'
    out.write_text(json.dumps({'status':'selected exploratory account; not validated', 'days':rows},indent=2),encoding='utf-8')


if __name__ == '__main__':
    main()
