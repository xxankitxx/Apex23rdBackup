"""Doc 205 independent tests on fixed source orders. No engine state or training.

Each entry policy is a separate veto. Missing inputs for a policy mean keep the
source decision. False therefore includes "not measurable". A missing trigger
never falls forward to the fill. Times are elapsed seconds, not market hours.

The exit compares two losing, full-size liquidation marks against the futures
price at entry. A profitable sampled full-size bid protects the original exit.
Missing optional marks imply no evidence either way. This is a sampled test,
not a claim about every tick between observations. It cannot generate signals
the source did not take or re-run its path after an exit.
"""
import math

import pricing


BASE = 'base'
EXIT = 'failed_followthrough'
LABELS = {
    BASE: 'Source orders with trading costs',
    'trend_conflict': 'Skip against a directional or breakout regime',
    'failed_thrust': 'Skip a favorable 30s futures move fully retraced by the trigger',
    'premium_refusal': 'Skip when futures advance twice but the option bid and ask fail to rise',
    'spread_toll': 'Skip when the spread costs at least 1% of the offer',
    'unconfirmed_recovery': 'After joint weakness, require a futures turn and recovery of the prior offer',
    EXIT: 'Sell a persistent losing position on confirming futures and full-size bid deterioration',
}
ENTRY_CODES = tuple(k for k in LABELS if k not in (BASE, EXIT))
SECOND = 1_000_000_000
CHECKS = {60: 30, 120: 90, 300: 270, 600: 540}
SAMPLES = (5, 10, 15, 20, 25, 30, 45, 60, 90, 120, 150, 180, 210, 240,
           270, 300, 360, 420, 480, 540, 600)


def _ns(t):
    return int(round(t * 1000)) * 1_000_000


def _positive(x):
    return type(x) in (int, float) and math.isfinite(x) and x > 0


def _side(t):
    key, right = t.get('key'), t.get('rr')
    if right in ('CE', 'PE') and isinstance(key, str) and key.endswith('|' + right):
        return 1 if right == 'CE' else -1
    return 0


def _frame(frames, key, stamp):
    f = frames.get((stamp, key))
    if isinstance(f, (list, tuple)) and len(f) == 8 and f[0] == stamp and f[1] == key:
        return f


def _future(f):
    # Doc 203 requires a non-future futures print no more than five seconds old.
    try:
        x = pricing.future(f)
    except (TypeError, IndexError, KeyError):
        return None
    return x if _positive(x) else None


def _quote(f):
    try:
        return pricing.quote(f)
    except (TypeError, IndexError, KeyError):
        return None


def decisions(t, frames):
    """Return one independent would-skip flag per entry experiment.

    No fill, exit, quantity, outcome or post-trigger regime enters the decision.
    For puts, lower futures are favorable. Premium increases favor either buyer.
    """
    veto = dict.fromkeys(ENTRY_CODES, False)
    at, side = t.get('trigger_t'), _side(t)
    if not _positive(at) or not side:
        return veto
    signal = t.get('signal_trig')
    if isinstance(signal, dict):
        direction = signal.get('regime_dir')
        veto['trend_conflict'] = (signal.get('regime') in ('DIRECTIONAL', 'BREAKOUT')
                                  and type(direction) in (int, float) and direction == -side)
    stamp = _ns(at)
    first, prior, now = (_frame(frames, t['key'], stamp - s * SECOND) for s in (60, 30, 0))
    f0, f1, f2 = _future(first), _future(prior), _future(now)
    q0, q1, q2 = _quote(first), _quote(prior), _quote(now)
    if q2:
        # One third of the existing 3% premium target, before fees or deeper levels.
        veto['spread_toll'] = 100 * (q2['ask'] - q2['bid']) + 1e-9 >= q2['ask']
    if None in (f0, f1, f2):
        return veto
    a, b = side * (f1 - f0), side * (f2 - f1)
    # Does a breakout that already returned through its origin still pay?
    veto['failed_thrust'] = a > 0 and side * (f2 - f0) <= 0
    if q0 and q2:
        # Requiring both quote sides avoids treating a wider spread alone as refusal.
        veto['premium_refusal'] = (a > 0 and b > 0 and q2['bid'] <= q0['bid']
                                   and q2['ask'] <= q0['ask'])
    if q0 and q1 and q2:
        # After a joint drawdown, would selling now cover the prior offer?
        weak = a < 0 and q1['bid'] < q0['bid']
        veto['unconfirmed_recovery'] = weak and not (b > 0 and q2['bid'] >= q1['ask'])
    return veto


def _bid(frame, qty, after):
    """Strictly subsequent book and quote, no touch, print or partial fill."""
    q = _quote(frame)
    if not q:
        return None
    try:
        if min(q['ts'], q['td']) <= after:
            return None
        result = pricing.sweep(q, qty, False)
    except (TypeError, IndexError, KeyError, ValueError, ArithmeticError):
        return None
    return result if _positive(result) else None


def early_exit(t, frames, qty, price, day):
    """One order attempt. If unfilled after five seconds, retain the source exit.

    Checkpoints measure failed continuation beyond the spread. Both futures
    observations must be adverse to the entry, with no recovery at the second.
    Both full bids must be underwater after fees, with a strictly lower second
    bid. The first valid sale after that decision wins even if it has rebounded.
    A native exit already triggered or occurring on the same tick takes priority.
    """
    side = _side(t)
    opened, ended = t.get('t_in'), t.get('t_out')
    if (not side or not _positive(opened) or not _positive(ended) or not _positive(price)
            or not _positive(qty) or qty % pricing.LOT):
        return None
    start, stop, key = _ns(opened), _ns(ended), t['key']
    if _positive(t.get('exit_trigger_t')):
        stop = min(stop, _ns(t['exit_trigger_t']))
    if start + 61 * SECOND >= stop:
        return None
    reference = _future(_frame(frames, key, start))
    if reference is None:
        return None
    marks = {}
    for elapsed in SAMPLES:
        stamp = start + elapsed * SECOND
        if stamp >= stop:
            break
        frame = _frame(frames, key, stamp)
        bid = _bid(frame, qty, start)
        if bid is None:
            continue
        net = pricing.net(qty, price, bid, day)
        if net > 0:
            return None
        if elapsed not in CHECKS and elapsed not in CHECKS.values():
            continue
        future = _future(frame)
        if net >= 0 or future is None or side * (future - reference) >= 0:
            continue
        marks[elapsed] = (bid, future)
        prior = marks.get(CHECKS.get(elapsed))
        if prior is None or bid >= prior[0] or side * (future - prior[1]) > 0:
            continue
        for wait in range(1, 6):
            outgoing = stamp + wait * SECOND
            if outgoing >= stop:
                break
            px = _bid(_frame(frames, key, outgoing), qty, stamp)
            if px is not None:
                return dict(bid=px, t_out=outgoing / SECOND, trigger=stamp / SECOND,
                            reason=f'failed follow-through at {elapsed}s')
        return None
    return None
