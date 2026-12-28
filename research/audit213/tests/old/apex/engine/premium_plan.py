"""Local Greek scenarios, not probabilities or an entry/exit gate.

Delta/gamma use underlying points, theta is per trading minute, vega per IV
percentage point. Inputs are entry-time snapshots; no future labels are read.
"""
import math
from datetime import datetime


def finite(value):
    if isinstance(value, bool):
        return None
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError, OverflowError):
        return None


def required_move(entry, bid, delta, gamma, theta_min, vega, target_pct,
                  horizon_min=15.0, iv_change=0.0):
    """Positive favourable underlying move solving a local premium expansion.
    Includes paid-entry/current-bid friction; positive vega stress reduces it.
    Returns None for incomplete/invalid Greek data, not a confident default.
    """
    values=[finite(x) for x in (entry,bid,delta,gamma,theta_min,vega,target_pct,horizon_min,iv_change)]
    if any(x is None for x in values):
        return None
    e,b,d,g,th,v,target,h,iv=values
    d=abs(d)
    if e<=0 or b<=0 or not 0<d<=1 or g<0 or v<0 or h<0 or target<0:
        return None
    need=e*(1+target/100)-b-th*h-v*iv
    if need<=0:
        return 0.0
    # Match the local +1 or -1 delta boundary used by Summit and the
    # dashboard. Past that point integrate a unit slope, not rising gamma.
    if g:
        cap = (1.0-d)/g
        gain_at_cap = cap*(1.0+d)/2
        if need >= gain_at_cap:
            return cap+(need-gain_at_cap)
    # Rationalised positive quadratic root avoids cancellation at small gamma.
    return 2*need/(d+math.sqrt(d*d+2*g*need))


def _minutes_left(ctx, opt):
    """Display horizon only. Standalone equation examples may omit the clock."""
    when = ctx.get("now_dt")
    expiry = opt.get("expiry") or ctx.get("w0")
    if not isinstance(when, datetime):
        return None
    from .. import config
    day = when.date().isoformat()
    expiry = str(expiry)[:10] if expiry else None
    if expiry and expiry < day:
        return 0.
    # Conservative close if a caller supplies a market clock but no expiry.
    kind = "expiry_close" if not expiry or expiry == day else "close"
    hh, mm = config.session_clock(when)[kind]
    return max(0., (when.replace(hour=hh, minute=mm, second=0, microsecond=0)-when).total_seconds()/60)


def premium_plan(ctx, opt, entry=None):
    w=ctx.get('weather_trig') or ctx.get('weather') or {}
    e=finite(entry if entry is not None else (opt.get('entry') or opt.get('ask') or opt.get('ltp')))
    bid=finite(opt.get('bid'))
    # Read only this exact instrument. A weather summary can describe another strike.
    matched = (ctx.get("entry_greeks") or {}).get(opt["id"]) if opt.get("id") is not None else None
    matched = matched if isinstance(matched, dict) else {}
    def feature(k):
        return finite(opt[k] if opt.get(k) is not None else matched.get(k))
    d,g,th,v=(feature(k) for k in ('delta','gamma','theta_min','vega'))
    if v is not None and v <= 0:
        v=None
    rr = opt.get("rr")
    if d is not None and ((rr == "CE" and d <= 0) or (rr == "PE" and d >= 0) or abs(d)>1):
        d=None
    if g is not None and g < 0:
        g=None
    if th is not None and th > 0:
        th=None
    if bid is not None and bid <= 0:
        bid=None
    missing=[k for k,val in zip(('entry','bid','delta','gamma','theta_min','vega'),(e,bid,d,g,th,v)) if val is None]
    # greeks.theta_min is day theta divided by the trading session. The
    # scenario uses calendar minutes, like the Summit entry estimates.
    elapsed_theta = th*375/1440 if th is not None else None
    horizon=15.0
    remaining=_minutes_left(ctx,opt)
    too_late=remaining is not None and remaining<horizon
    iv_now=feature("iv")
    targets={}
    for target in (10,20,30):
        targets[str(target)]={str(iv):None if too_late or iv_now is not None and iv_now+iv<=0 else
                              required_move(e,bid,d,g,elapsed_theta,v,target,horizon,iv) for iv in (-1.0,0.0,1.0)}
    room=finite(w.get('swing_ahead'))
    room=room if room is not None and room>0 else None
    req=targets['20']['0.0']
    if too_late:
        commentary='The full 15-minute scenario exceeds the remaining contract session. No target odds are available.'
    elif req is None:
        commentary='The entry quote or Greeks are incomplete. No reliable +20% or +30% odds are available.'
    else:
        adverse=targets['20']['-1.0']
        stress=(f'With IV down one point, the estimate is {adverse:.1f} points. ' if adverse is not None
                else 'A one-point IV decline would imply nonpositive volatility and is omitted. ')
        commentary=(f'At the paid premium, +20% in {horizon:.0f} minutes needs approximately {req:.1f} favourable '
                    f'underlying points at unchanged IV. {stress}'
                    'This local sensitivity includes bid friction, bounded delta, gamma, elapsed theta and vega before fees. '
                    'Large moves can invalidate the estimate. ')
        if room is not None:
            commentary+=f'The recorded swing ahead is {room:.1f} points away. '
            commentary+=('The target needs a break beyond it. ' if req>room else 'The local target fits inside that distance, but reaching it is uncertain. ')
        else:
            commentary+='No valid positive swing-distance estimate is available. '
        state=w.get('strad_state')
        breadth=finite(w.get('breadth_dir'))
        if state:commentary+=f'The straddle state is {state}. '
        if breadth is not None:commentary+=f'Trade-aligned heavyweight breadth is {100*breadth:.0f}%. '
        commentary+='Continuation needs fresh directional support and premium response. The strategy still exits under its configured rules. Calibrated target probabilities are unavailable.'
    return dict(version=2,theta_clock="calendar",horizon_min=horizon,remaining_min=remaining,
                horizon_available=None if remaining is None else not too_late,probability_status='unavailable',
                model='local_delta_gamma_theta_vega_scenario',missing=missing,
                required_underlying_points=targets,swing_ahead_points=room,
                break_required_for_20=(req>room if req is not None and room is not None else None),
                commentary=commentary)
