"""28 Nov (docs/116): REACH — how likely is the premium target, from the market's own speed.

A premium target is a distance in Nifty points (delta-gamma expansion, after the spread and the theta of the hold).
Nifty's recent speed (the buyer-edge gate's v_min30: mean squared 1-minute change of spot over 30 min) says how far it
travels in the holding time. The chance that a path with NO directional push reaches the target distance before the
stop distance inside the clock is a textbook first-passage problem (two absorbing barriers, finite time); its answer
is the eigenfunction series below. Nothing here is fitted.

Checked 28 Nov (research/first_passage) for the +20 % / -10 % / 30-min bracket of the pullback book:
    the year before the recorded window, 876 twin trades on a model option:
        +10 %  predicted 44-45, happened 46-49 in 100      +20 %  predicted 22-25, happened 20-24
        +30 %  predicted 12-15, happened 10-12
    the 56 trades the book actually took 28 Oct - 27 Nov (real fills): +20 % predicted 22, happened 32;
        the half with the lower number reached it 25 in 100, the half with the higher number 39 in 100.
So it is a base rate that orders trades correctly; the live month ran above it, the year before did not. For any
other exit policy the same arithmetic is shown but marked unverified.

This module only describes a trade. It is not a gate and changes no entry, exit or size.
"""
import math

VERSION = 1
FAST_PTS_MIN = 11.0        # a pullback that retraced at 11+ Nifty points a minute: an unconfirmed lead, recorded only
VERIFIED = "first_passage_v1"
UNVERIFIED = "first_passage_v1_unverified"


def _f(x):
    try:
        x = float(x)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def need_points(prem_pts, delta, gamma, favourable=True):
    """Nifty points for the premium to change by prem_pts: |delta| x + 0.5 gamma x^2 (with the trade) or
    |delta| x - 0.5 gamma x^2 (against it)."""
    b, a, g = abs(delta), 0.5 * max(gamma, 0.0), abs(prem_pts)
    if b <= 0:
        return None
    if a <= 0:
        return g / b
    if favourable:
        return 2.0 * g / (b + math.sqrt(b * b + 4.0 * a * g))
    disc = b * b - 4.0 * a * g
    return (b - math.sqrt(disc)) / (2.0 * a) if disc > 0 else b / (2.0 * a)


def first_passage(a, b, sig, minutes, mu=0.0, terms=60):
    """A path from 0 with speed sig (points per root-minute) and push mu (points per minute); target at +a, stop at -b,
    clock `minutes`. Returns (P target first, P stop first, P the clock runs out)."""
    if not (a and b and sig) or a <= 0 or b <= 0 or sig <= 0 or minutes <= 0:
        return None
    L, s2 = a + b, sig * sig

    def upper(x0, m):
        tot = 0.0
        for n in range(1, terms + 1):
            lam = 0.5 * s2 * (n * math.pi / L) ** 2 + m * m / (2.0 * s2)
            c = (n * math.pi * s2 / (L * L)) * math.sin(n * math.pi * x0 / L) * (1.0 if n % 2 else -1.0)
            tot += c * (1.0 - math.exp(-lam * minutes)) / lam
        return min(max(math.exp(m * (L - x0) / s2) * tot, 0.0), 1.0)

    pu, pd = upper(b, mu), upper(a, -mu)
    return pu, pd, max(0.0, 1.0 - pu - pd)


def pullback_speed(ctx, book):
    """Nifty points a minute at which the pullback came back from the impulse extreme, or None."""
    pt = (getattr(book, "ctl", None) or {}).get("pb_trade") or (getattr(book, "pos", None) or {}).get("pb") or {}
    view = ctx.get("pb") or {}
    rng, f, ext_t, now = _f(pt.get("rng")), _f(pt.get("f")), _f(view.get("ext_t")), _f(ctx.get("now_s"))
    if None in (rng, f, ext_t, now) or now <= ext_t:
        return None
    age = now - ext_t
    return {"pts_per_min": round(f * rng / age * 60.0, 1), "age_s": round(age, 0),
            "cls": "FAST" if f * rng / age * 60.0 >= FAST_PTS_MIN else "SLOW"}


def reach(ctx, opt, entry, book=None):
    """The reach card of one entry. Missing inputs give status 'unavailable' and no numbers."""
    p = getattr(book, "p", None) or {}
    e, bid = _f(entry), _f(opt.get("bid"))
    dl, gm, th = _f(opt.get("delta")), _f(opt.get("gamma")), _f(opt.get("theta_min"))
    v = _f((ctx.get("edge") or {}).get("v_min30"))
    out = {"version": VERSION, "model": "driftless_first_passage", "status": "unavailable", "p": {}, "need": {}}
    try:
        out["speed"] = pullback_speed(ctx, book)
    except Exception:
        out["speed"] = None
    if None in (e, dl, gm, th, v) or e <= 0 or v <= 0 or not 0 < abs(dl) <= 1:
        out["commentary"] = "Reach is unavailable: the entry quote, the greeks or 30 minutes of Nifty history are missing."
        return out
    bracket = bool(p.get("prem_tgt") and p.get("prem_stop") and p.get("max_hold_s"))
    stop_pct = _f(p.get("prem_stop")) or _f(p.get("prem_hard_stop")) or 10.0
    minutes = (_f(p.get("max_hold_s")) or 1800.0) / 60.0
    sig = math.sqrt(v)
    friction = max(e - bid, 0.0) if bid else 0.0
    rent = abs(th) * minutes * 0.5                      # theta paid by the middle of the hold
    b = need_points(max(stop_pct / 100.0 * e - friction - rent, 0.5), dl, gm, False)
    out.update(status=VERIFIED if bracket and abs(stop_pct - 10.0) < 1e-9 and abs(minutes - 30.0) < 1e-9 else UNVERIFIED,
               sigma_pts_root_min=round(sig, 2), one_sigma_pts=round(sig * math.sqrt(minutes), 1),
               minutes=round(minutes, 1), stop_pct=stop_pct)
    out["need"]["stop"] = round(b, 1)
    for tgt in (10, 20, 30):
        a = need_points(tgt / 100.0 * e + friction + rent, dl, gm, True)
        fp = first_passage(a, b, sig, minutes)
        if fp is None:
            continue
        out["need"][str(tgt)] = round(a, 1)
        out["p"][str(tgt)] = round(100.0 * fp[0], 1)
        if tgt == 20:
            out["p_stop_first"] = round(100.0 * fp[1], 1)
            out["p_clock"] = round(100.0 * fp[2], 1)
            out["z20"] = round(a / (sig * math.sqrt(minutes)), 2)
    if "20" not in out["p"]:
        out["status"] = "unavailable"
        out["commentary"] = "Reach is unavailable: the target distance could not be worked out."
        return out
    p20 = out["p"]["20"]
    out["cls"] = "FAST MARKET" if p20 >= 28.0 else ("SLOW MARKET" if p20 < 18.0 else "NORMAL MARKET")
    txt = (f"+20 % needs Nifty to travel {out['need']['20']:.0f} points with the trade before {out['need']['stop']:.0f} "
           f"against it, inside {minutes:.0f} minutes. Nifty has been covering about {out['one_sigma_pts']:.0f} points per "
           f"{minutes:.0f} minutes, so the target is {out['z20']:.1f} times its ordinary move. By speed alone: "
           f"+10 % {out['p'].get('10', 0):.0f} in 100, +20 % {p20:.0f} in 100, +30 % {out['p'].get('30', 0):.0f} in 100; "
           f"the -{stop_pct:.0f} % stop comes first {out['p_stop_first']:.0f} in 100. ")
    txt += ("This is the base rate for this bracket: over the year before the recording it matched what happened "
            "(22-25 predicted, 20-24 happened); in the 56 live trades to 27 Nov the book did better than it "
            "(22 predicted, 32 happened). " if out["status"] == VERIFIED else
            "This book's exits are not the bracket the numbers were checked on; read them as a guide. ")
    sp = out.get("speed")
    if sp:
        txt += (f"The pullback came back at {sp['pts_per_min']:.0f} points a minute ({sp['cls'].lower()}; fast is "
                f"{FAST_PTS_MIN:.0f} or more). Recorded for a forward check only: the year test favoured fast pullbacks, "
                "the live fills so far do not.")
    out["commentary"] = txt
    return out
