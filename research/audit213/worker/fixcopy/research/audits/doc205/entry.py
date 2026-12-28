"""Pre-fill, research-only entry tests. No trading state changes or future trade labels.

B estimates the upper quartile of best three-minute, full-size net marks before
the next visible spot obstacle. It also checks the median in a breakout scenario
where the obstacle has no effect. Both must miss Summit's existing target and
the candidate must lack fresh bid expansion before B can refuse an entry.
These are trigger-time scenarios, not fitted probabilities or exit instructions.
C applies just the documented Opening Range regime experiment.
"""
import math
from datetime import datetime
from statistics import median, quantiles

from apex import config
from apex.engine import summit_entry as se


def _obstacle(day, spot, direction):
    """Distance in points. Do not mix an absolute spot price with a futures quote."""
    keys = ['hi', 'lo', 'pdh', 'pdl', 'pdc']
    if day.get('or_done') and not day.get('or_late'):
        keys.extend(('or_hi', 'or_lo'))
    ahead = [(direction * (float(x) - spot), name) for name in keys
             if se.finite(x := day.get(name)) and x > 0 and direction * (x - spot) > 0]
    return min(ahead) if ahead else (None, None)


def _gain(dx, d, gamma):
    """Integral of the local signed delta, constrained to the long-option bounds."""
    if not gamma:
        return d * dx
    u = max(-d / gamma, min((1 - d) / gamma, dx))
    return d * u + .5 * gamma * u * u + max(dx - u, 0.)


def _opportunity(pe, cb, ctx, out):
    now = ctx['now_s']
    key = pe['key']
    opt = ctx['by_key'].get(key)
    if not se.fresh(opt) or opt.get('rr') not in ('CE', 'PE'):
        return 'unavailable: option quote stale, crossed or missing'
    if opt.get('key') != key or pe.get('id') not in (None, opt['id']):
        return 'unavailable: contract mismatch'
    sign = 1 if opt['rr'] == 'CE' else -1
    spot, age = ctx.get('spot'), ctx.get('spot_age')
    if not (se.finite(spot) and spot > 0 and se.finite(age) and 0 <= age <= config.SPOT_STALE_S):
        return 'unavailable: spot untrusted'
    snap = ctx['entry_snap']
    live = se.frame(dict(ctx, options=()), snap, ctx.get('entry_fid'))
    if live is None or not math.isfinite(live.future):
        return 'unavailable: futures midpoint untrusted'
    # The expiry-day IV solver floors remaining life at 600 seconds. Do not
    # project a linear theta across that floor. Missing input leaves Pair intact.
    expiry = datetime.fromisoformat(opt['expiry']).replace(hour=15, minute=30, tzinfo=config.IST)
    if expiry.timestamp() - now < 600 + se.HORIZON:
        return 'unavailable: expiry pricing floor in scenario'
    delta, gamma, theta, iv = (opt.get(k) for k in ('delta', 'gamma', 'theta_min', 'iv'))
    vega = ctx['entry_greeks'].get(opt['id'], {}).get('vega')
    if not (all(se.finite(v) for v in (delta, gamma, theta, iv, vega))
            and 0 < sign*delta <= 1 and gamma >= 0 and theta <= 0 and iv > 0 and vega > 0):
        return 'unavailable: invalid Greeks or IV'
    # Engine theta spreads a calendar day over 375 session minutes. Paths
    # use actual elapsed minutes. IV and vega are both in volatility points.
    theta = theta * (375.0 / 1440.0)
    px = se.friction(opt, snap, now, cb.capital)
    if px is None:
        return 'unavailable: two-sided depth for all-in order'
    room, level = _obstacle(ctx.get('day') or {}, spot, sign)
    out.update(qty_est=int(px['units']), buy_est=px['buy'], bid_est=px['sell'],
               friction=px['friction'], theta_calendar=theta, delta=delta, gamma=gamma,
               iv=iv, vega=vega, room=room, barrier=level, future=live.future)
    tape = ctx.get('entry_tape')
    if tape is None:
        return 'unavailable: no trigger history'
    prior = []
    for lag in (15, 60):
        h = tape.frames.get(int(now) - lag)
        if h is None or abs(now - h.t - lag) > 1 or key not in h.quotes:
            return 'unavailable: missing fresh prior quote'
        prior.append(h)
    push = sign * (live.future - prior[1].future)
    expanding = any(opt['bid'] > h.quotes[key][1] for h in prior)
    paths, group = tape.analogues(now, key, sign, push)
    out.update(paths=len(paths), group=group, expanding=bool(expanding))
    if len(paths) < se.MIN_PATHS:
        return 'unavailable: insufficient disjoint same-contract history'

    # Reprice against today's executable bid, preserving observed spread and
    # depth slippage. Per-slice brokerage stays constant at the trigger quantity.
    # The 1-point fee difference captures the extra turnover charge on a gain.
    q, bid, ask = px['units'], px['sell'], px['buy']
    fee = lambda price: se.fees(q, q*price, False, px['fee_day']) / q
    keep = 1. - (fee(bid + 1.) - fee(bid))
    cost = px['friction']
    unconstrained, limited = [], []
    for path in paths:
        if any(iv + div <= 0 for _, div, _ in path):
            continue
        free = capped = 0.
        for dx, div, minutes in path:
            carry = theta * minutes + vega * div
            gain = _gain(dx, abs(delta), gamma) + carry
            free = max(free, gain)
            before_level = _gain(room, abs(delta), gamma) + carry if room is not None and dx > room else gain
            capped = max(capped, before_level)
        unconstrained.append(100 * (free * keep - cost) / ask)
        limited.append(100 * (capped * keep - cost) / ask)
    out['valid_paths'] = len(limited)
    if len(limited) < se.MIN_PATHS:
        return 'unavailable: insufficient valid IV scenarios'
    upper = quantiles(limited, n=4, method='inclusive')[2]
    mid = median(unconstrained)
    target = 100 * se.TARGET
    # Edge is in premium return percentage points above the target. No use as
    # estimated odds or expected account profit.
    out.update(net_q75_pct=upper, breakout_median_pct=mid, target_pct=target,
               edge=max(upper, mid)-target,
               needed_flat_iv=se.required_points((cost + se.TARGET * ask) / keep
                                                  - theta * se.HORIZON / 60, delta, gamma))
    if expanding:
        return 'keep: current bid above a recent offer'
    if max(upper, mid) < target:
        out['veto_b'] = True
        return 'decline: limited net premium opportunity and no bid expansion'
    return 'keep: a favorable scenario clears the net target'


def evaluate(book, pe, cb, ctx):
    """Take a single snapshot on the trigger step. No position or cash mutation."""
    out = dict(veto_b=False, veto_c=False, edge=None)
    if not se.finite(pe.get('t')) or pe['t'] != ctx.get('now_s') or (ctx.get('blackout') or {}).get('on'):
        return dict(out, reason_b='unavailable: not the live trigger step',
                    reason_c='unavailable: not the live trigger step')
    # A pending order carries its original signal snapshot. A same-step
    # immediate fill in Conductor._fired has only the contemporaneous context.
    state = (pe.get('signal_trig') or {}).get('regime')
    if not state and pe.get('filled'):
        state = (ctx.get('regime') or {}).get('state')
    out['regime'] = state
    if book != 'spot_orb45':
        out['reason_c'] = 'unchanged: not Opening Range'
    elif not state:
        out['reason_c'] = 'unavailable: trigger regime missing'
    else:
        out['veto_c'] = state in ('RANGE', 'EXHAUSTION')
        out['reason_c'] = ('decline: ' if out['veto_c'] else 'keep: ') + 'Opening Range in ' + state
    try:
        out['reason_b'] = _opportunity(pe, cb, ctx, out)
    except (KeyError, IndexError, ValueError, AttributeError, TypeError, ArithmeticError) as exc:
        out['reason_b'] = 'unavailable: malformed trigger inputs ' + type(exc).__name__
    return out
