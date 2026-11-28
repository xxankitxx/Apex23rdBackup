"""28 Nov (docs/116, docs/118): REACH — how likely is the premium target, from the market's own speed.

A premium target is a distance in Nifty points (delta-gamma expansion, after the spread). Nifty's recent speed (the
buyer-edge gate's v_min30: mean squared 1-minute change of spot over 30 min) says how far it travels in the holding
time. The chance of reaching the target distance before the stop distance inside the clock is a textbook
first-passage problem (two absorbing barriers, finite time); its answer is the eigenfunction series below.

Version 2 (28 Nov evening, docs/118) corrects three things version 1 got wrong:
  * time decay is a steady drag (|theta| / |delta| Nifty points a minute against the trade), not a lump paid up
    front. Over the opening-range book's hours-long hold the lump pushed every target out of reach.
  * after a PULLBACK entry Nifty moves at 0.82 x the speed of the 30 minutes before it (those minutes hold the
    impulse itself) and bounces 0.24 sigma the trade's way in the first minutes. Both were measured on Nifty's
    movement in the first half-year (466 entries), not on hit rates. Version 1 ignored them and so overstated the
    stop: 56-60 predicted, 45-48 happened.
  * the opening-range book has its own stop (premium -20 %, or Nifty back through the far edge of the range) and
    its own clock (the 15:00 flatten). Its numbers are the chance the premium SHOWS +X % before that stop.

Checked (research/first_passage an7-an10), chances in 100, predicted -> happened:
  pullback book, +20 / -10 / 30 min, the half-year NOT used for the two constants (410 twin trades):
      +10 %  46 -> 46      +20 %  21 -> 20      +30 %  10 -> 10      stop first  46 -> 45
  the 56 trades the book actually took 28 Oct - 27 Nov:  +20 %  22 -> 32      stop first  48 -> 29
  opening-range book, nothing fitted, two half-years (286 and 310 breaks):
      +10 %  64 -> 63, 63 -> 61      +20 %  46 -> 46, 44 -> 39      +30 %  34 -> 35, 32 -> 29
  its 28 live trades (path followed to the stop or 15:00): +20 %  45 -> 57; while the book held them: 25.
So the year fits and the recorded month ran better than the year on both books. apex/reach_score.py keeps the
running live count so that gap is watched, not assumed.

This module only describes a trade. It is not a gate and changes no entry, exit or size.
"""
import math

VERSION = 2
FAST_PTS_MIN = 11.0        # a pullback that retraced at 11+ Nifty points a minute: an unconfirmed lead, recorded only
PB_SPEED_AFTER = 0.82      # Nifty's speed after a pullback entry / its speed in the 30 minutes before (H1, 466 entries)
PB_BOUNCE = 0.24           # early move the trade's way after a pullback entry, in sigmas (points = 0.24 x sigma)
VERIFIED = "first_passage_v2"                  # pullback entry on the +20 / -10 / 30-min bracket
VERIFIED_SHOWN = "first_passage_v2_shown"      # opening-range book: the premium SHOWS +X % before its stop, by the flatten
UNVERIFIED = "first_passage_v2_unverified"
CHECKED = (VERIFIED, VERIFIED_SHOWN)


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
        ex = m * (L - x0) / s2
        if ex > 600.0:                                  # the push alone carries it there
            return 1.0
        if ex < -600.0:
            return 0.0
        tot = 0.0
        for n in range(1, terms + 1):
            lam = 0.5 * s2 * (n * math.pi / L) ** 2 + m * m / (2.0 * s2)
            c = (n * math.pi * s2 / (L * L)) * math.sin(n * math.pi * x0 / L) * (1.0 if n % 2 else -1.0)
            tot += c * (1.0 - math.exp(-lam * minutes)) / lam
        return min(max(math.exp(ex) * tot, 0.0), 1.0)

    pu, pd = upper(b, mu), upper(a, -mu)
    if pu + pd > 1.0:                                   # rounding of the series, never a real excess
        pu, pd = pu / (pu + pd), pd / (pu + pd)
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


def _minutes_to(ctx, hhmm):
    """Minutes from the engine's clock to hh:mm today, or None."""
    dt = ctx.get("now_dt")
    try:
        return hhmm[0] * 60 + hhmm[1] - (dt.hour * 60 + dt.minute + dt.second / 60.0)
    except Exception:
        return None


def reach(ctx, opt, entry, book=None):
    """The reach card of one entry. Missing inputs give status 'unavailable' and no numbers."""
    p = getattr(book, "p", None) or {}
    ctl, pos = getattr(book, "ctl", None) or {}, getattr(book, "pos", None) or {}
    e, bid = _f(entry), _f(opt.get("bid"))
    dl, gm, th = _f(opt.get("delta")), _f(opt.get("gamma")), _f(opt.get("theta_min"))
    v = _f((ctx.get("edge") or {}).get("v_min30"))
    out = {"version": VERSION, "model": "first_passage_theta_drag", "status": "unavailable", "p": {}, "need": {}}
    try:
        out["speed"] = pullback_speed(ctx, book)
    except Exception:
        out["speed"] = None
    if None in (e, dl, gm, th, v) or e <= 0 or v <= 0 or not 0 < abs(dl) <= 1:
        out["commentary"] = "Reach is unavailable: the entry quote, the greeks or 30 minutes of Nifty history are missing."
        return out
    bracket = bool(p.get("prem_tgt") and p.get("prem_stop") and p.get("max_hold_s"))
    is_pb = bool(ctl.get("pb_trade") or pos.get("pb"))
    orb = (ctl.get("orb_trade") or pos.get("orb")) if p.get("entry_mode") == "orb" else None
    stop_pct = _f(p.get("prem_stop")) or _f(p.get("prem_hard_stop")) or 10.0
    minutes = (_f(p.get("max_hold_s")) or 1800.0) / 60.0
    kind, edge_pts = "other", None
    if bracket and is_pb:
        kind = "pullback"
    elif orb and not bracket:
        left = _minutes_to(ctx, tuple(p.get("pb_flatten") or (15, 0)))
        sp, st = _f(ctx.get("spot")), _f(orb.get("stop"))
        if left is not None and left > 1.0 and sp is not None and st is not None and abs(sp - st) > 0:
            kind, minutes, edge_pts = "orb", left, abs(sp - st)
    c, s = (PB_SPEED_AFTER, PB_BOUNCE) if kind == "pullback" else (1.0, 0.0)
    sig0 = math.sqrt(v)
    sig = c * sig0
    friction = max(e - bid, 0.0) if bid else 0.0
    drag = abs(th) / abs(dl)                              # theta, as Nifty points a minute against the trade
    b = need_points(max(stop_pct / 100.0 * e - friction, 0.5), dl, gm, False)
    if edge_pts is not None:
        b = min(b, edge_pts)
    checked = None
    if kind == "pullback" and abs(stop_pct - 10.0) < 1e-9 and abs(minutes - 30.0) < 1e-9:
        checked = VERIFIED
    elif kind == "orb" and abs(stop_pct - 20.0) < 1e-9:
        checked = VERIFIED_SHOWN
    out.update(status=checked or UNVERIFIED, kind=kind, sigma_pts_root_min=round(sig0, 2),
               one_sigma_pts=round(sig0 * math.sqrt(30.0), 1), speed_after=c, bounce_pts=round(s * sig0, 1),
               theta_drag_pts_min=round(drag, 3), minutes=round(minutes, 1), stop_pct=stop_pct)
    out["need"]["stop"] = round(b, 1)
    for tgt in (10, 20, 30):
        a = need_points(tgt / 100.0 * e + friction, dl, gm, True)
        fp = first_passage(max(a - s * sig0, 0.5), b + s * sig0, sig, minutes, mu=-drag)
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
    p10, p20, p30 = out["p"].get("10", 0), out["p"]["20"], out["p"].get("30", 0)
    if kind == "orb":                                     # in the year test only the lowest third (under 40) stood apart
        out["cls"] = "SLOW MARKET" if p20 < 40.0 else "NORMAL MARKET"
        txt = (f"For the premium to show +20 %, Nifty must travel {out['need']['20']:.0f} points beyond the break before "
               f"{out['need']['stop']:.0f} against it (the -{stop_pct:.0f} % stop or the far edge of the opening range, "
               f"whichever is nearer), by the flatten {minutes:.0f} minutes away. Nifty has been covering about "
               f"{out['one_sigma_pts']:.0f} points per 30 minutes. Chance the premium shows +10 % {p10:.0f} in 100, "
               f"+20 % {p20:.0f} in 100, +30 % {p30:.0f} in 100; the stop comes before +20 % {out['p_stop_first']:.0f} in "
               "100. Checked on a year of opening-range breaks: +20 % 44-46 predicted, 39-46 happened. These are for "
               "holding to the stop or the flatten. The book books at the first level ahead and locks gains, so it often "
               "banks less: its 28 live trades showed +20 % in 25 of 100 while held, 57 of 100 if followed to the end.")
    else:
        out["cls"] = "FAST MARKET" if p20 >= 28.0 else ("SLOW MARKET" if p20 < 18.0 else "NORMAL MARKET")
        txt = (f"+20 % needs Nifty to travel {out['need']['20']:.0f} points with the trade before {out['need']['stop']:.0f} "
               f"against it, inside {minutes:.0f} minutes. Nifty has been covering about {out['one_sigma_pts']:.0f} points "
               "per 30 minutes. ")
        if kind == "pullback":
            txt += (f"After a pullback entry it has moved at about {c:.1f} of that speed, with an early bounce of about "
                    f"{out['bounce_pts']:.0f} points the trade's way; both are counted, and time decay as a steady drag. ")
        txt += (f"Chances: +10 % {p10:.0f} in 100, +20 % {p20:.0f} in 100, +30 % {p30:.0f} in 100; the -{stop_pct:.0f} % "
                f"stop first {out['p_stop_first']:.0f} in 100; the clock {out['p_clock']:.0f} in 100. ")
        txt += ("Checked on a half-year not used to set it: +20 % 21 predicted, 20 happened; stop 46 predicted, 45 "
                "happened. The 56 live trades to 27 Nov did better than this (+20 % 32 in 100, stop 29 in 100). "
                if out["status"] == VERIFIED else
                "This entry or this book's exits are not what the numbers were checked on; read them as a guide. ")
        sp = out.get("speed")
        if sp:
            txt += (f"The pullback came back at {sp['pts_per_min']:.0f} points a minute ({sp['cls'].lower()}; fast is "
                    f"{FAST_PTS_MIN:.0f} or more). Recorded for a forward check only: the year test favoured fast pullbacks, "
                    "the live fills so far do not.")
    out["commentary"] = txt
    return out


def outcome(trade):
    """What a closed trade says about its own card: (predicted, happened) pairs in 100, or None when it carries no
    version-2 card. Pullback bracket: the exit reason. Opening-range book: only the stop and what the premium showed
    while held (a lower bound on 'shown before the stop', because the book books early)."""
    rc = ((trade.get("conviction") or {}).get("reach")) or {}
    if rc.get("version") != VERSION or rc.get("status") not in CHECKED:
        return None
    why = str(trade.get("reason") or "")
    p = rc.get("p") or {}
    if rc["status"] == VERIFIED:
        return {"kind": "pullback", "p20": p.get("20"), "hit20": why.startswith("TARGET"),
                "p_stop": rc.get("p_stop_first"), "stopped": why.startswith("STOP")}
    e, best = _f(trade.get("entry")), _f(trade.get("best_prem"))
    shown = 100.0 * (best / e - 1.0) if e and best else None
    return {"kind": "orb", "p20": p.get("20"), "hit20": None if shown is None else shown >= 20.0,
            "p_stop": rc.get("p_stop_first"), "stopped": why.startswith("STOP")}
