"""Recorded-quote sensitivity, not a fill replay or net brokerage statement."""
import math

from apex import config


def reprice(book, friction=0.):
    capital = float(config.START_CAPITAL)
    count = 0
    missing_age = 0
    previous_exit = -math.inf
    if book.get('pos'):
        return {'return_pct': None, 'reason': 'open position'}
    for trade in book.get('trades', []):
        if trade.get('adjustment'):
            return {'return_pct': None, 'reason': 'cash adjustment requires reconciliation'}
        if trade.get('exit') is None:
            return {'return_pct': None, 'reason': 'unclosed trade'}
        buy, sell = trade.get('entry_ask'), trade.get('exit_bid')
        if not all(isinstance(v, (int, float)) and math.isfinite(v) and v > 0 for v in (buy, sell)):
            return {'return_pct': None, 'reason': 'missing or invalid executable quote'}
        if ((trade.get('entry_bid') or 0) > buy or
                (trade.get('exit_ask') is not None and trade['exit_ask'] < sell)):
            return {'return_pct': None, 'reason': 'crossed quote'}
        start, end = trade.get('t_in'), trade.get('t_out')
        if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (start, end)):
            return {'return_pct': None, 'reason': 'missing trade timestamps'}
        if start < previous_exit or end < start:
            return {'return_pct': None, 'reason': 'overlapping or unordered trades'}
        previous_exit = end
        age = trade.get('exit_quote_age')
        if age is None:
            missing_age += 1
        elif not math.isfinite(age) or age < 0 or age > config.EXIT_QUOTE_STALE_S:
            return {'return_pct': None, 'reason': 'stale or invalid exit quote age'}
        # trade_age_in is the last trade's age, not a bid/ask age. Do not
        # mislabel it as evidence that an entry quote was fresh.
        quantity = max(0, int(capital // (buy * config.LOT_SIZE))) * config.LOT_SIZE
        capital += quantity * (sell - buy - buy * friction)
        count += 1
    return {'return_pct': round(100 * (capital / config.START_CAPITAL - 1), 4),
            'trades': count, 'missing_exit_quote_ages': missing_age,
            'entry_quote_age_verified': False}


def book_comparison(books):
    report = {}
    for name in sorted({name for b in books.values() for name in b}):
        days = sorted(d for d in books if name in books[d] and 'conductor' in books[d])
        daily = []
        for day in days:
            candidate, baseline = books[day][name], books[day]['conductor']
            daily.append({'day': day, 'book': reprice(candidate), 'conductor': reprice(baseline),
                          'book_50bp_stress': reprice(candidate, .005),
                          'conductor_50bp_stress': reprice(baseline, .005)})
        usable = [r for r in daily if all(r[k]['return_pct'] is not None for k in ('book', 'conductor'))]
        values = [r['book']['return_pct'] for r in usable]
        report[name] = {'daily': daily, 'common_days': len(days), 'usable_paired_days': len(usable),
                        'complete': len(usable) == len(days),
                        'sum_daily_pct_on_usable_days': round(sum(values), 4),
                        'without_best_day': round(sum(values) - max(values), 4) if values else None,
                        'worst_day': min(values) if values else None,
                        'better_days': sum(r['book']['return_pct'] > r['conductor']['return_pct'] for r in usable)}
    return {'basis': 'Recorded ask entry / bid exit, whole-lot all-in resizing; daily capital resets. '
                     'No actual fees, impact or changed fill times. 50bp is an added sensitivity per round trip. '
                     'Unfiltered diagnostic records, not quarantine-adjusted promotion evidence. '
                     'Missing days are not zero-filled; missing/stale quotes are not LTP-filled. '
                     'Current configured lot size and starting capital; historical lot revisions require separate handling.',
            'books': report}
