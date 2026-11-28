"""Local Greek scenarios, not probabilities or an entry/exit gate.

Delta/gamma use underlying points, theta is per trading minute, vega per IV
percentage point. Inputs are entry-time snapshots; no future labels are read.
"""
import math


def finite(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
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
    # Rationalised positive quadratic root avoids cancellation at small gamma.
    return 2*need/(d+math.sqrt(d*d+2*g*need))


def premium_plan(ctx, opt, entry=None):
    w=ctx.get('weather_trig') or ctx.get('weather') or {}
    e=finite(entry if entry is not None else (opt.get('entry') or opt.get('ask') or opt.get('ltp')))
    bid=finite(opt.get('bid'))
    def feature(k):
        return finite(opt[k] if opt.get(k) is not None else w.get(k))
    d,g,th,v=(feature(k) for k in ('delta','gamma','theta_min','vega'))
    missing=[k for k,val in zip(('entry','bid','delta','gamma','theta_min','vega'),(e,bid,d,g,th,v)) if val is None]
    horizon=15.0
    targets={}
    for target in (10,20,30):
        targets[str(target)]={str(iv):required_move(e,bid,d,g,th,v,target,horizon,iv) for iv in (-1.0,0.0,1.0)}
    room=finite(w.get('swing_ahead'))
    room=room if room is not None and room>0 else None
    req=targets['20']['0.0']
    if req is None:
        commentary='Target reachability is unavailable: missing or invalid entry quote/Greeks. No reliable +20%/+30% odds can be stated.'
    else:
        adverse=targets['20']['-1.0']
        commentary=(f'At the paid premium, +20% in {horizon:.0f} minutes needs approximately {req:.1f} favourable '
                    f'underlying points at unchanged IV, or {adverse:.1f} points if IV falls one percentage point. '
                    'This includes current bid friction and local delta, gamma, theta and vega; it is a scenario, not a forecast. ')
        if room is not None:
            commentary+=f'The recorded swing ahead is {room:.1f} points away; '
            commentary+=('the target needs a break beyond it. ' if req>room else 'the local target fits inside that distance, but reaching it is uncertain. ')
        else:
            commentary+='No valid positive swing-distance estimate is available. '
        state=w.get('strad_state')
        breadth=finite(w.get('breadth_dir'))
        if state:commentary+=f'The straddle state is {state}. '
        if breadth is not None:commentary+=f'Trade-aligned heavyweight breadth is {100*breadth:.0f}%. '
        commentary+='Continuation needs fresh directional support and premium response; the strategy still exits under its configured rules. Calibrated target probabilities are unavailable.'
    return dict(version=1,horizon_min=horizon,probability_status='unavailable',
                model='local_delta_gamma_theta_vega_scenario',missing=missing,
                required_underlying_points=targets,swing_ahead_points=room,
                break_required_for_20=(req>room if req is not None and room is not None else None),
                commentary=commentary)
