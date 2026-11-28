"""28-29 Nov (docs/116, docs/118): REACH — a base rate for the premium target, from the market's own speed.

A premium target is a distance in Nifty points (delta-gamma expansion). Nifty's recent speed (the buyer-edge gate's
v_min30: mean squared 1-minute change of spot over 30 min) says how far it travels in the holding time. The chance
of reaching the target distance before the stop distance inside the clock is a first-passage problem (two absorbing
barriers, finite time, a steady drag from time decay).

Version 3 (29 Nov, after a ten-reviewer audit of version 2; docs/118 lists every fault):
  * the sum is done differently. Version 2 added 60 terms of a series that converges like 1/n and multiplied the
    remainder by exp(drag x distance / speed^2): in a quiet market with a far stop it returned a stop chance of 40
    where the truth was 84. Now: the no-clock answer in closed form minus a fast-converging remainder, and
    one-barrier formulas where the clock is short or the drag dominates.
  * speed is put on the futures' scale. The engine measures v_min30 on the spot index; the history the card is
    compared with is futures, whose 1-minute variance is 1.25 x the index's (18 recorded days, research an13).
  * no spread term. The engine enters and exits on the last traded price, so the spread is not a cost to it, and a
    stale bid could push the card anywhere.
  * time decay: theta_min spreads a calendar day's decay over the 375 trading minutes. Measured on recorded quotes
    (an13) real premiums lose 0.8-1.0 of that inside the session on ordinary days (kept as 1.0) and 0.22 on expiry
    days (no night remains): expiry day uses the calendar share 375 / 1440.
  * the clock never runs past the book's flatten; a +20 / -10 / 30-min card needs a 20 % target as well.
  * "matched" is claimed only where the history covers the trade: not on expiry day, not for a deep strike.

What it was compared with, and how well it fits, is in docs/118 section 2. In short: on two years of futures
history with a model option the averages agree within about 5 in 100 for both live books, in-sample for the pullback
book's two constants; the recorded month and the live trades ran better than the card. It is a base rate that
orders trades, not a forecast of one trade.

This module only describes a trade. It is not a gate and changes no entry, exit or size.
"""
import math

VERSION = 3
FAST_PTS_MIN = 11.0          # a pullback that retraced at 11+ Nifty points a minute: an unconfirmed lead, recorded only
FUT_OVER_SPOT_VAR = 1.25     # futures 1-minute variance / spot-index 1-minute variance (an13: 18 days, middle half 1.14-1.40)
PB_SPEED_AFTER = 0.85        # Nifty's speed after a pullback entry / before it (an14: both years pooled; 0.82 and 0.89 apart)
PB_BOUNCE = 0.19             # early move the trade's way after a pullback entry, in sigmas (an14: 0.24 and 0.15 apart)
ORB_SPEED_AFTER = 0.87       # the same ratio after an opening-range break (an14: pooled; 0.90 and 0.83 apart)
EXPIRY_THETA_SHARE = 375.0 / 1440.0   # on expiry day no night remains: the session carries only its own share of theta
MAX_DELTA_MATCHED = 0.62     # the history used strikes near 0.52 delta; a deeper strike is a guide only
MATCHED = "first_passage_v3"                   # pullback entry on the +20 / -10 / 30-min bracket
MATCHED_SHOWN = "first_passage_v3_shown"       # opening-range book: the premium SHOWS +X % before its stop, by the flatten
GUIDE = "first_passage_v3_guide"
CHECKED = (MATCHED, MATCHED_SHOWN)
VERIFIED, VERIFIED_SHOWN, UNVERIFIED = MATCHED, MATCHED_SHOWN, GUIDE      # the version-2 names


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


def _log_phi(x):
    """log of the normal distribution function, safe far in the left tail."""
    if x > -30.0:
        return math.log(max(0.5 * math.erfc(-x / math.sqrt(2.0)), 1e-300))
    return -0.5 * x * x - math.log(-x) - 0.9189385332046727


def _touch(d, sig, minutes, mu):
    """P(a path with speed sig and push mu is ever d or more above its start within the clock) — one barrier."""
    s = sig * math.sqrt(minutes)
    p = math.exp(_log_phi((mu * minutes - d) / s))
    e = 2.0 * mu * d / (sig * sig) + _log_phi((-d - mu * minutes) / s)
    return min(p + (math.exp(e) if e < 0.0 else 1.0), 1.0)


def _ever(a, b, sig, mu):
    """P(+a is reached before -b), no clock."""
    th = 2.0 * mu / (sig * sig)
    if abs(th) * (a + b) < 1e-9:
        return b / (a + b)
    if th < 0.0:                                         # the push is against the target
        if -th * a > 700.0:
            return 0.0
        return (1.0 - math.exp(th * b)) / (math.exp(-th * a) - math.exp(th * b))
    return -math.expm1(-th * b) / -math.expm1(-th * (a + b))


def first_passage(a, b, sig, minutes, mu=0.0, terms=60):
    """A path from 0 with speed sig (points per root-minute) and push mu (points per minute); target at +a, stop at -b,
    clock `minutes`. Returns (P target first, P stop first, P the clock runs out)."""
    if not (a and b and sig) or a <= 0 or b <= 0 or sig <= 0 or minutes <= 0:
        return None
    L, s2 = a + b, sig * sig
    ever_up = _ever(a, b, sig, mu)
    spread = sig * math.sqrt(minutes) / L                # how much of the corridor the path covers inside the clock
    if spread >= 0.25 and abs(mu) * max(a, b) / s2 <= 20.0:
        # the corridor is felt as a whole: the no-clock answer minus what has not happened yet (a series whose terms
        # die like exp(-n^2), unlike the raw series of version 2)

        def late(x0, m):
            tot = 0.0
            for n in range(1, terms + 1):
                lam = 0.5 * s2 * (n * math.pi / L) ** 2 + m * m / (2.0 * s2)
                if lam * minutes > 60.0:
                    break
                c = (n * math.pi * s2 / (L * L)) * math.sin(n * math.pi * x0 / L) * (1.0 if n % 2 else -1.0)
                tot += c * math.exp(-lam * minutes) / lam
            return math.exp(m * (L - x0) / s2) * tot

        pu = ever_up - late(b, mu)
        pd = (1.0 - ever_up) - late(a, -mu)
    else:
        # a short clock or a dominant push: the two ends hardly interact. Each end's own touch chance, never more than
        # its no-clock chance of coming first.
        pu = min(_touch(a, sig, minutes, mu), ever_up)
        pd = min(_touch(b, sig, minutes, -mu), 1.0 - ever_up)
    pu, pd = min(max(pu, 0.0), 1.0), min(max(pd, 0.0), 1.0)
    if pu + pd > 1.0:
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


def _expiry_day(ctx, opt):
    """True on the option's expiry day, False on another day, None when it cannot be told."""
    try:
        return str(opt.get("expiry"))[:10] == ctx["now_dt"].date().isoformat()
    except Exception:
        return None


def reach(ctx, opt, entry, book=None):
    """The reach card of one entry. Missing inputs give status 'unavailable' and no numbers."""
    p = getattr(book, "p", None) or {}
    ctl, pos = getattr(book, "ctl", None) or {}, getattr(book, "pos", None) or {}
    e = _f(entry)
    dl, gm, th = _f(opt.get("delta")), _f(opt.get("gamma")), _f(opt.get("theta_min"))
    v = _f((ctx.get("edge") or {}).get("v_min30"))
    out = {"version": VERSION, "model": "first_passage_theta_drag", "status": "unavailable", "p": {}, "need": {}}
    try:
        out["speed"] = pullback_speed(ctx, book)
    except Exception:
        out["speed"] = None
    if None in (e, dl, gm, th, v) or e <= 0 or v <= 0 or gm <= 0 or th == 0 or not 0 < abs(dl) < 0.98:
        out["commentary"] = "Reach is unavailable: the entry price, the greeks or 30 minutes of Nifty history are missing."
        return out
    bracket = bool(p.get("prem_tgt") and p.get("prem_stop") and p.get("max_hold_s"))
    ep = ctl.get("ep_type") or pos.get("ep_type")
    is_pb = bool(ctl.get("pb_trade") or pos.get("pb")) and ep in (None, "SPOT-PULLBACK")
    orb = (ctl.get("orb_trade") or pos.get("orb")) if p.get("entry_mode") == "orb" else None
    stop_pct = _f(p.get("prem_stop")) or _f(p.get("prem_hard_stop")) or 10.0
    minutes = (_f(p.get("max_hold_s")) or 1800.0) / 60.0
    left = _minutes_to(ctx, tuple(p["pb_flatten"])) if p.get("pb_flatten") else None
    kind, edge_pts = "other", None
    if bracket and is_pb:
        kind = "pullback"
    elif orb and not bracket and left is not None and left > 1.0:
        sp, st, d = _f(ctx.get("spot")), _f(orb.get("stop")), _f(orb.get("d"))
        if sp is not None and st is not None and (sp - st) * (d or (1.0 if sp > st else -1.0)) > 0:
            kind, minutes, edge_pts = "orb", left, abs(sp - st)
    if left is not None and 1.0 < left < minutes:
        minutes = left                                    # the book is flattened then, whatever its own clock says
    c, s = {"pullback": (PB_SPEED_AFTER, PB_BOUNCE), "orb": (ORB_SPEED_AFTER, 0.0)}.get(kind, (1.0, 0.0))
    sig0 = math.sqrt(v * FUT_OVER_SPOT_VAR)               # the option follows the futures, which move more than the index
    sig = c * sig0
    dte0 = _expiry_day(ctx, opt)
    drag = abs(th) / abs(dl) * (EXPIRY_THETA_SHARE if dte0 else 1.0)     # theta, as Nifty points a minute against the trade
    b = need_points(stop_pct / 100.0 * e, dl, gm, False)
    if edge_pts is not None:
        b = min(b, edge_pts)
    covered = dte0 is False and abs(dl) <= MAX_DELTA_MATCHED
    status = GUIDE
    if covered and kind == "pullback" and abs(stop_pct - 10.0) < 1e-9 and abs(_f(p.get("prem_tgt")) - 20.0) < 1e-9 \
            and abs(_f(p.get("max_hold_s")) - 1800.0) < 1e-9:
        status = MATCHED
    elif covered and kind == "orb" and abs(stop_pct - 20.0) < 1e-9:
        status = MATCHED_SHOWN
    out.update(status=status, kind=kind, expiry_day=dte0, sigma_pts_root_min=round(sig0, 2),
               one_sigma_pts=round(sig * math.sqrt(minutes), 1), speed_after=c, bounce_pts=round(s * sig0, 1),
               theta_drag_pts_min=round(drag, 3), minutes=round(minutes, 1), stop_pct=stop_pct)
    out["need"]["stop"] = round(b, 1)
    last = 101.0
    for tgt in (10, 20, 30):
        a = need_points(tgt / 100.0 * e, dl, gm, True)
        fp = first_passage(max(a - s * sig0, 0.5), b + s * sig0, sig, minutes, mu=-drag)
        if fp is None:
            continue
        last = min(last, 100.0 * fp[0])                   # a farther target is never likelier
        out["need"][str(tgt)] = round(a, 1)
        out["p"][str(tgt)] = round(last, 1)
        if tgt == 20:
            out["p_stop_first"] = round(100.0 * fp[1], 1)
            out["p_clock"] = round(max(100.0 - last - 100.0 * fp[1], 0.0), 1)
    if "20" not in out["p"]:
        out["status"] = "unavailable"
        out["commentary"] = "Reach is unavailable: the target distance could not be worked out."
        return out
    p10, p20, p30 = out["p"].get("10", 0), out["p"]["20"], out["p"].get("30", 0)
    out["go_on_after_10"] = round(100.0 * p20 / p10, 0) if p10 >= 1.0 else None
    cover = ("" if status in CHECKED else
             " This entry is outside what the history covered (expiry day, a deep strike, or other exits): a guide only.")
    if kind == "orb":
        out["cls"] = "LOWER ODDS" if p20 < 40.0 else "HIGHER ODDS"       # history: under 40 showed it 14-17, the rest 43-50
        out["clock_text"] = f"To its stop, a level, its lock or the flatten ({minutes:.0f} min at entry)"
        out["exit_text"] = f"Stop: premium -{stop_pct:.0f} % or Nifty back through the range"
        out["headline"] = f"PREMIUM SHOWS +20 % BEFORE THE STOP {p20:.0f} IN 100, IF HELD TO THE FLATTEN"
        out["chips"] = [["SHOWS +10 %", round(p10)], ["SHOWS +20 %", round(p20)], ["STOP BEFORE +20 %", round(out["p_stop_first"])]]
        txt = (f"At entry. If held to its stop or the flatten ({minutes:.0f} minutes away), the premium shows +10 % "
               f"{p10:.0f} in 100 and +20 % {p20:.0f} in 100; the stop comes before +20 % {out['p_stop_first']:.0f} in 100. "
               f"+20 % needs {out['need']['20']:.0f} Nifty points beyond the break; the stop is {out['need']['stop']:.0f} "
               "points back. The book usually leaves earlier, at the first level ahead or on its lock, and then banks "
               "less than these numbers. Base rate from two years of history, not a forecast of this trade." + cover)
    else:
        # history supports two classes only: 28 or more reached +20 % 32 in 100 in both years, everything under it
        # 12-14 in 100 whether the card said 10 or 23
        out["cls"] = "HIGHER ODDS" if p20 >= 28.0 else "LOWER ODDS"
        out["clock_text"] = f"{minutes:.0f}-minute clock from entry"
        out["exit_text"] = (f"Fixed exits: +{_f(p.get('prem_tgt')) or 20:.0f} % target, -{stop_pct:.0f} % stop, no trail"
                            if bracket else "Exits follow the book's own rules")
        out["headline"] = f"+20 % TARGET BEFORE THE STOP: {p20:.0f} IN 100"
        out["chips"] = [["TOUCHES +10 %", round(p10)], ["+20 % TARGET FIRST", round(p20)],
                        [f"-{stop_pct:.0f} % STOP FIRST", round(out["p_stop_first"])]]
        txt = (f"At entry. +20 % needs {out['need']['20']:.0f} Nifty points with the trade before {out['need']['stop']:.0f} "
               f"against it, inside {minutes:.0f} minutes. The target comes first {p20:.0f} in 100, the stop "
               f"{out['p_stop_first']:.0f} in 100, the clock {out['p_clock']:.0f} in 100. ")
        if out["go_on_after_10"] is not None:
            txt += (f"The premium touches +10 % {p10:.0f} in 100; of those, about {out['go_on_after_10']:.0f} in 100 go on "
                    "to +20 % and the rest come back. ")
        txt += "Base rate from two years of history, not a forecast of this trade." + cover
        sp = out.get("speed")
        if sp:
            txt += f" Pullback speed {sp['pts_per_min']:.0f} points a minute (recorded for a later check; not used)."
    out["commentary"] = txt
    return out


def outcome(trade):
    """What a closed trade says about its own card: predicted and happened, or None when it carries no matched
    version-3 card. Pullback bracket: the exit reason. Opening-range book: only whether the premium showed +20 % while
    held, which reads low against the card because the book leaves early; its stop is not comparable and is left out."""
    rc = ((trade.get("conviction") or {}).get("reach")) or {}
    if rc.get("version") != VERSION or rc.get("status") not in CHECKED:
        return None
    why = str(trade.get("reason") or "")
    p = rc.get("p") or {}
    if rc["status"] == MATCHED:
        return {"kind": "pullback", "p20": p.get("20"), "hit20": why.startswith("TARGET (premium"),
                "p_stop": rc.get("p_stop_first"), "stopped": why.startswith("STOP (premium")}
    e, best = _f(trade.get("entry")), _f(trade.get("best_prem"))
    shown = 100.0 * (best / e - 1.0) if e and best else None
    return {"kind": "orb", "p20": p.get("20"), "hit20": None if shown is None else shown >= 20.0,
            "p_stop": None, "stopped": None}
