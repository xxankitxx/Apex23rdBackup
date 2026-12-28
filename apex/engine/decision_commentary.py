"""Read-only prose from the account's actual published decision, never a second strategy."""
import math
import re

from .. import book_names


def summit_commentary(out, position, ctx, conductor):
    """The lead account's actual action is independent of the directional panel."""
    out["summit"] = True
    h, mode = out.get("hold") or {}, out.get("mode")
    if position:
        # A stale bid must not restore an obsolete source directive or ladder.
        out["lines"] = [s for s in out.get("lines", []) if not s.startswith(
            ("Directive:", "Target probabilities", "My floor is above", "Nothing says sell",
             "An exit rule has fired", "I sell at the first"))]
    if mode in ("OFF", "PAUSED", "STOOD_DOWN", "PENDING"):
        out["commentary"] = " ".join(out.get("lines") or [])
        if mode == "PENDING":
            out["commentary"] += " The account remains flat until a qualifying print fills the order."
        return
    if position:
        policy = {"premium": "the premium exit plan", "structure": "the expiry structure exit plan"}.get(
            position.get("exit_plan"), "the source book’s exit rules")
        parts = [f"Summit is managing this trade under {policy}."]
        reading = position.get("entry_model") or {}
        if reading.get("protected_override"):
            parts.append("The runner safeguard overrode a model decline at the trigger. It does not predict a runner.")
        elif reading.get("action") in ("error", "fallback"):
            parts.append("The underlying entry stood because the extra entry check lacked usable evidence.")
        elif reading.get("action") == "keep" and reading.get("why"):
            parts.append("Entry check kept the signal because " + str(reading["why"]).rstrip(".") + ".")
        if h.get("stale"):
            parts.append("No fresh, valid quote is available for a current return.")
        elif h.get("ret_pct") is not None:
            parts.append("The displayed return uses the top bid. Full-size proceeds can differ.")
        if position.get("unresolved"):
            parts.append("The source position is unresolved. A recovery adjustment is separate from a normal exit.")
        elif h.get("exit_pending") or h.get("exit_requested") or mode == "EXITING":
            parts.append("An exit is pending. The closing price is still unknown.")
        elif position.get("pressure_at") is not None:
            parts.append("Pressure is armed. A qualifying bid for the full position must arrive one to five seconds after the signal.")
        elif h.get("turn_status") == "busy":
            parts.append("The reversal book already holds a trade. It cannot supply another new reversal while occupied.")
        elif h.get("turn_status") == "unavailable":
            parts.append("The reversal book is unavailable. There is no fresh pressure confirmation.")
        else:
            parts.append("A new opposite reversal can arm an early exit while the bid is below the entry ask and at least two of Bank Nifty, Fin Nifty and the heavyweight basket move against this trade.")
        if h.get("earned_floor_pct") is not None:
            parts.append(f"The active floor is {h['earned_floor_pct']:+.1f}%. The fill can be worse.")
    else:
        parts = []
        if mode == "WAITING" and "Waiting for an eligible" in out.get("headline", ""):
            out["headline"] = "No eligible entry yet. Summit is monitoring the source books."
        peer = ctx.get("summit_peers")
        if not isinstance(peer, dict):
            peer = {}
        def finite(value):
            return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
        coverage = peer.get("coverage")
        moves = [f"{name} {peer[k]*100:+.2f}%" for k,name in
                 (("bank","Bank Nifty"),("fin","Fin Nifty"),("basket","heavyweights"))
                 if finite(peer.get(k)) and (k != "basket" or finite(coverage) and .70 <= coverage <= 1)]
        if moves:
            parts.append("One-minute moves show " + ", ".join(moves) + ".")
        if len(moves)<2:
            parts.append("Fewer than two peer readings are available. The extra entry check cannot veto on peer opposition.")
        else:
            parts.append("Declining an eligible signal requires a weak response or opposing reversal, at least two adverse peers and weak historical paths. A runner safeguard can still preserve it.")
        parts.append("Missing option history or full-size quotes leave the underlying entry decision intact.")
        counts = getattr(conductor, "_ui_activity", {})
        if counts.get("entry_model"):
            parts.append(f"Since launch, {counts.get('entry_eligible', 0)} triggers reached the extra check, "
                         f"{counts.get('entry_blocked', 0)} were blocked upstream and "
                         f"{counts.get('entry_displaced', 0)} bypassed evaluation. "
                         f"The extra check declined {counts.get('entry_declined', 0)} eligible triggers.")
        recent = list(getattr(conductor, "refused", ()) or ())
        if recent:
            r = recent[-1]
            parts.append(f"The last skipped signal came from {book_names.short(r.get('book'))} at {r.get('time')} because {r.get('why')}.")
        out["lines"] = [s for s in out.get("lines", []) if s != "flat: no eligible trigger"]
    out["commentary"] = " ".join(parts)


def paragraph(v, account_reason=None):
    mode = v.get('mode', 'OFF')
    h, tr = v.get('hold') or {}, v.get('trigger') or {}
    if mode in ('OFF', 'PAUSED') or h.get('stale') or tr.get('no_forward'):
        return ('The current action cannot be assessed from a fully current account and price feed. '
                + str(v.get('headline') or 'The account is unavailable.') + ' '
                + ' '.join(v.get('lines') or []) + ' '
                'Any displayed levels must be read with their data-age warning. A pending exit is an intention, '
                'not a confirmed fill. The Forecast Lab is display-only and cannot authorize an entry or exit.')
    parts = [str(v.get('headline') or 'Waiting for an account decision.')]
    if h:
        src = h.get('src') or v.get('lead')
        src = book_names.short(src) if src else 'the owning book'
        parts.append(f'The account is following {src}; that book owns the entry and the active exit rules.')
        held = h.get('held_s')
        if isinstance(held, (int, float)) and math.isfinite(held):
            parts.append(f'This position has been held for {held / 60:.1f} minutes.')
        earned = h.get('earned_floor_pct')
        if isinstance(earned, (int, float)) and math.isfinite(earned):
            parts.append(f'The earned exit threshold is {earned:+.1f} %. It will not be lowered during this position; the eventual fill may be below it.')
        stall = h.get('stall_s')
        if isinstance(stall, (int, float)) and math.isfinite(stall) and stall > 0:
            parts.append(f'Stall timer: {int(stall)} s elapsed since peak.')
        if h.get('exit_pending') or h.get('exit_requested'):
            parts.append('An exit condition has fired and a sale order is pending execution fill.')
        parts.extend(v.get('lines') or [])
        if h.get('nearest'):
            parts.append(f'The nearest displayed exit condition is {h["nearest"]}; distance alone does not mean it has fired.')
        parts.append('Time in the trade is not, by itself, a new exit instruction. A modest gain is not secured '
                     'unless an active exit rule protects it and the sale actually fills.')
    elif mode == 'PENDING':
        parts.extend(v.get('lines') or [])
        parts.append('The trigger has been accepted but the position is not yet confirmed. The next action is to '
                     'wait for the eligible fill; a lapse, blackout, kill switch or rejected order can leave the account flat.')
    else:
        parts.extend(v.get('lines') or [])
        vetoes = [str(b.get('veto')) for b in v.get('books', []) if b.get('veto')]
        if vetoes:
            parts.append('Current book-specific objections: ' + '; '.join(dict.fromkeys(vetoes)) + '.')
        if account_reason:
            parts.append('Account status: ' + str(account_reason).rstrip('.') + '.')
        parts.append('The trigger and book-readiness indicators show which conditions are still missing. '
                     'A market move without an eligible pool trigger does not become an order, and a ready setup '
                     'still needs a valid contract and an eligible fill.')
    parts.append('The Forecast Lab describes a separate market view; the live Conductor does not read it. '
                 'Heavyweight, sister-index and Greek observations are not additional entry permissions unless '
                 'the owning book or its admitted rule explicitly uses them. No probability of profit is implied by this commentary.')
    return ' '.join(p.strip() for p in parts if p and p.strip())


# ── 24 Dec 2026: the pair account (conductor.PairConductor, policy "pair") ───────────────────────────────────────────
# It follows Pullback (apex_edge) and Opening range (spot_orb45), refuses nothing and leaves when the source book
# leaves. Short plain sentences, at most four. Every number is read from the position, the step's own data or
# config.VARIANTS; what a flat book waits for is the answer of its OWN entry rule (paper.evaluate_entry), asked on a
# throw-away copy so that nothing here can change a book. Display only.

def is_pair(conductor):
    return getattr(conductor, "policy", None) == "pair"


def pair_name(book):
    """The short name: these are running sentences, and a complete name can hold a comma."""
    return book_names.short(book) if book else "its book"


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _lv(x):
    """a Nifty level or a strike: 25,500 or 25,380.2"""
    return f"{x:,.1f}".removesuffix(".0")


def _clock(t):
    return "%02d:%02d" % tuple(t)


def _signed(x, nd=1):
    return f"{'−' if x < 0 else '+'}{abs(x):.{nd}f} %"


def _span(s):
    s = max(0, int(s))
    if s < 60:
        return f"{s} second{'' if s == 1 else 's'}"
    m = s // 60
    return f"{m} minute{'' if m == 1 else 's'}" if m < 60 else f"{m // 60} h {m % 60} min"


def _contract(strike, rr):
    word = "call" if rr == "CE" else "put" if rr == "PE" else str(rr)
    return f"{_lv(float(strike))} {word}"


def pair_reason(reason):
    """A closed or closing trade's reason in plain words; an unknown one is shown as it was written."""
    r = str(reason or "").strip()
    if r.startswith("TARGET"):
        return "it reached its target"
    if r.startswith("STOP (back through the opening range"):
        return "Nifty went back through the opening range"
    if r.startswith("STOP (futures"):
        return "it hit its stop on the future, because the Nifty price had stopped coming"
    if r.startswith("STOP"):
        return "it hit its stop"
    if r.startswith("BOOK at"):
        level = re.search(r"([\d.]+)(?: \(locked .*)?$", r)
        return f"Nifty reached its level{' ' + _lv(float(level.group(1))) if level else ''}"
    if r.startswith("LOCK"):
        return "it fell back from its best price, so the lock sold it"
    if r.startswith("TRAIL"):
        return "it fell back from its best point"
    if r.startswith("TIME (max hold") or r.startswith("TIME (expiry day, max hold"):
        return "its time was up"
    if r.startswith("TIME"):
        return "it was the closing time for trades"
    if r.startswith("RECOVERY"):
        return "its book lost track of the trade"
    return r or "no reason was recorded"


def pair_ladder(ctx, pos, now):
    """(clock facts, price levels) of the source book's real exits, from its own settings (voice._paper_ladder)."""
    from .. import config
    from .voice import Voice
    return Voice._paper_ladder(ctx, pos, now, config.VARIANTS[pos["src"]])


def _pair_exit_words(ctx, pos, now):
    """Where the source book sells: one or two sentences."""
    from .. import config
    rules, levels = pair_ladder(ctx, pos, now)
    p, e = config.VARIANTS[pos["src"]], float(pos["entry"])
    lv = {x["kind"]: x["px"] for x in levels}
    call = pos.get("rr") == "CE"

    def pct(px):
        return f"{_signed(100 * (px / e - 1), 0)} ({px:.2f})"

    ways = []
    if "TARGET" in lv:
        ways.append("at " + pct(lv["TARGET"]))
    if "SPOT_TARGET" in lv:
        ways.append(f"if Nifty reaches {_lv(lv['SPOT_TARGET'])}")
    if "SPOT_STOP" in lv:
        ways.append(f"if Nifty goes {'down' if call else 'up'} to {_lv(lv['SPOT_STOP'])}")
    if "SL" in lv:
        ways.append("at " + pct(lv["SL"]))
    if "LOCK" in lv:
        ways.append(f"at {lv['LOCK']:.2f}, {p['lock_trail_pct']:g} % under its best price")
    ways.append(f"at {rules['flat_at']}")
    if _num(rules.get("clock_left_s")):
        ways[-1] = f"after {_span(rules['clock_left_s'])} more, and never later than {rules['flat_at']}"
    out = ["It sells at the first of these: " + "; ".join(ways) + "."]
    if "LOCK_ARM" in lv:
        out.append(f"Once the option is up {p['lock_pct']:g} % ({lv['LOCK_ARM']:.2f}), it also sells after a "
                   f"{p['lock_trail_pct']:g} % fall from its best price.")
    return out


def _pair_holding(out, pos, ctx, now):
    from .. import config
    h = out.get("hold") or {}
    name = pair_name(pos.get("src"))
    out["headline"] = f"Holding {pos.get('lots')} lots of the {_contract(pos['strike'], pos.get('rr'))}, from {name}."
    say = [f"This is {name}'s trade, held for {_span(now - float(pos['t_in']))}."]
    stale = h.get("stale")
    if stale:
        why = {"gap": "Market data is interrupted", "no_bid": "There is no valid price for the option",
               "old": f"The option's last price is {int(h.get('quote_age_s') or 0)} seconds old"}.get(
            stale, "The option's price is not current")
        say.append(why + ", so the result right now is not known.")
    elif _num(h.get("acct_ret_pct")) and _num(h.get("ret_pct")):
        say.append(f"The account is at {_signed(h['acct_ret_pct'])} before charges; by the rule's price it is "
                   f"{_signed(h['ret_pct'])}.")
    elif _num(h.get("ret_pct")):
        say.append(f"By the rule's price it is at {_signed(h['ret_pct'])}.")
    pend = pos.get("pending")
    if pos.get("unresolved"):
        say.append(f"{name} no longer shows this trade, so the account sells at the first fresh price.")
    elif pend:
        out["mode"] = "EXITING"
        out["headline"] = f"Selling the {_contract(pos['strike'], pos.get('rr'))}, from {name}."
        say.append(f"It is being sold: {pair_reason(pend.get('reason'))}.")
        say.append("The sale waits for a fresh price, so the final result is not known yet.")
    else:
        say += _pair_exit_words(ctx, pos, now)
        # paper.check_exit takes no decision on price while its reference price is old; the clock still sells
        p = config.VARIANTS[pos["src"]]
        age = ctx.get("fut_age")
        if p.get("spot_trail"):
            age = ctx.get("spot_age", age)
        if _num(age) and age > config.EXIT_FUT_STALE_S:
            # 25 Dec: from config.LIVE_FIXES_FROM a spot book's own target, stop and lock sell without the index
            # (paper.check_exit, `prem`); only its sales at a Nifty level still wait for a fresh Nifty price.
            day = ctx.get("now_dt")
            own = bool(p.get("spot_trail")) and day is not None and config.live_fixes(day.date().isoformat())
            at_nifty = own and any(x.get("price_basis") == "spot" for x in pair_ladder(ctx, pos, now)[1])
            what = "Nifty" if p.get("spot_trail") else "Nifty future"
            # the engine gives 9e9 for an index price it does not trust (engine_main._spot_age): a state, not an age
            if age > 86400:
                head, back, till = "Nifty's price is not trusted.", "is", f"Until a trusted {what} price comes"
            else:
                head, back = "Nifty's price is old.", "returns"
                till = f"The last {what} price is {int(age)} seconds old. Until a fresh one comes"
            if at_nifty and not stale:
                out["headline"] = head + " The option's own stop still sells this trade."
                say.insert(1, till + ", only a sale at a Nifty level has to wait.")
            elif at_nifty or not own:                 # every sale on price waits, or the option's own price is old too
                out["headline"] = head + f" Only the clock can sell this trade until it {back}."
                say.insert(1, till + ", no target or stop can sell.")
        if stale and len(say) < 4:
            say.append("A sale on price waits for a fresh price.")
    return say


def _pair_last(trades):
    """The last closed trade in one sentence, or None."""
    if not trades:
        return None
    t = trades[-1]
    at = str(t.get("time_out") or "")[:5]
    net = t.get("net_rs")
    if t.get("true_fill"):
        res = (f"{'about ' if t.get('unpriced') else ''}{'−' if net < 0 else '+'}₹{abs(net):,.0f} after charges"
               if _num(net) else "account result not known")
    else:
        res = f"{_signed(t['ret_pct'])} by the rule's price" if _num(t.get("ret_pct")) else "result not known"
    return f"Last trade: {pair_name(t.get('src'))}, sold at {at}, {res}; {pair_reason(t.get('reason'))}."


def _ask_book(book, ctx):
    """(fires, reason, its control notes) from the book's own entry rule, on a copy: the book is never touched."""
    from types import SimpleNamespace
    from . import paper
    ctl = {k: (list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v) for k, v in book.ctl.items()}
    twin = SimpleNamespace(name=book.name, p=book.p, pos=None, ctl=ctl, trades=book.trades, capital=book.capital,
                           last_exit_s=getattr(book, "last_exit_s", None), blocked="", fired_episodes=())
    notes = {k: (list(v) if isinstance(v, list) else v) for k, v in ctl.items()}
    fire, why = paper.evaluate_entry(twin, ctx, ())
    return fire, str(why or ""), notes


# Each rule reader below answers (state, words, sides). sides, for the page's distance bars, lists what the book still
# needs as (side, points, kind): side "CE", "PE" or None when Nifty has not chosen one; points of Nifty, 0 when it is
# there; kind "zone" (to the buying zone), "level" (to a price that gives the signal), "break" (expiry day: to the edge
# of the range, the first of two steps) or "move" (points the last move is still short). points None = not measurable.
def _pullback_wait(why, p, ctx, ctl):
    sp, v = ctx.get("spot"), ctx.get("pb") or {}
    if why.startswith("range mode"):
        return "waiting", "resting until Nifty makes a new high or low for the day", ()
    if why.startswith(("45-min spot window", "spot range warming")):
        return "waiting", "still collecting enough Nifty prices to start", ()
    if why.startswith("no impulse: "):
        return "waiting", (f"waiting for Nifty to move {p['pb_min_range']:.0f} points within 45 minutes "
                           f"(now {v['rng']:.0f})"), ((None, p["pb_min_range"] - v["rng"], "move"),)
    if why.startswith("no impulse direction"):
        return "waiting", "waiting for Nifty to pick a direction", ()
    if "already traded" in why:
        return "waiting", "this move has already given its signal; waiting for a new move", ()
    if "impulse spent" in why:
        return "waiting", "Nifty gave back too much of its last move; waiting for a new move", ()
    if "still extending" in why or "waiting for a pullback into" in why:
        d, rng = v["d"], v["rng"]
        ext = v["hi"] if d > 0 else v["lo"]
        a, b = sorted((ext - d * p["pb_zone_lo"] * rng, ext - d * p["pb_zone_hi"] * rng))
        need = (("CE" if d > 0 else "PE", max(a - sp, sp - b, 0.0), "zone"),)
        if "still extending" in why:
            return "waiting", f"Nifty is still running {'up' if d > 0 else 'down'}; waiting for it to pause", need
        near = (ext - sp) * d / rng >= p["pb_zone_lo"] - 0.05
        return ("near" if near else "waiting"), (
            f"Nifty {'rose' if d > 0 else 'fell'} {rng:.0f} points; it looks to buy a {'call' if d > 0 else 'put'} when Nifty "
            f"comes back to between {_lv(a)} and {_lv(b)} (now {_lv(sp)})"), need
    # expiry day: the book trades the break of a short range instead (config "dte0_retest")
    if "inside its" in why:
        return "waiting", (f"expiry day: waiting for Nifty to leave {_lv(ctx['spot_lo'])} to {_lv(ctx['spot_hi'])} "
                           f"(now {_lv(sp)})"), (("CE", ctx["spot_hi"] - sp, "break"), ("PE", sp - ctx["spot_lo"], "break"))
    if " armed: " in why:
        rt = ctl.get("rt") or {}
        side = "call" if why.startswith("CE") else "put"
        at = f" to {_lv(rt['L'])}" if _num(rt.get("L")) else ""
        # it buys within retest_tol points of the level it broke; before it has run on there is no distance to give
        gap = (sp - rt["L"]) * rt["d"] - (p.get("retest_tol") or 0.0) if _num(rt.get("L")) and rt.get("ext") else None
        return ("near", f"Nifty broke out of its range; it looks to buy a {side} after Nifty runs on and comes back{at}",
                (("CE" if side == "call" else "PE", None if gap is None else max(gap, 0.0), "level"),))
    if why.startswith("same swing"):
        return "waiting", "waiting for Nifty to go past the best level of its last trade", ()
    return None


def _opening_range_wait(why, p, ctx, ctl):
    from .. import config
    dv, used = ctx.get("day") or {}, set(ctl.get("orb_done") or ())
    if used >= {1, -1}:
        return "done", "both of its trades for today are used", (("CE", None, "used"), ("PE", None, "used"))
    if why.startswith("opening range forming"):
        now_dt, end = ctx.get("now_dt"), config.mins(config.MARKET_OPEN) + config.OR_WINDOW_S // 60
        if now_dt is not None and not dv.get("or_done") and (dv.get("or_late") or config.hm(now_dt) > end + 1):
            return "off", "the high and low of the first minutes were not recorded today, so it cannot trade", ()
        m = config.mins(config.MARKET_OPEN) + config.OR_WINDOW_S // 60
        return "waiting", (f"starts at {_clock(divmod(m, 60))}, when the high and low of the first "
                           f"{config.OR_WINDOW_S // 60} minutes are known"), ()
    if "inside the opening range" in why or "already taken today" in why:
        ways = [t for d, t in ((1, f"a call above {_lv(dv['or_hi'])}"), (-1, f"a put below {_lv(dv['or_lo'])}"))
                if d not in used]
        gone = f"; its {'call' if 1 in used else 'put'} for today is used" if used else ""
        sp = ctx["spot"]
        need = [("CE" if d > 0 else "PE", None, "used") if d in used else
                ("CE" if d > 0 else "PE", max((lv - sp) * d, 0.0), "level") for d, lv in ((1, dv["or_hi"]), (-1, dv["or_lo"]))]
        return "waiting", f"looks to buy {' or '.join(ways)} (Nifty now {_lv(sp)}){gone}", need
    return None


def pair_waiting(name, book, ctx):
    """(state, line) of pair_need, without the distances."""
    return pair_need(name, book, ctx)[:2]


def pair_need(name, book, ctx):
    """(state, line, sides) for one source book while the account is flat. state: waiting | near | busy | done | off | blind | unknown.
    A fault in here costs this line only."""
    from .. import config
    who = pair_name(name)
    try:
        if book is None:
            return "off", f"{who}: not running.", ()
        if book.pos:
            return "busy", (f"{who}: in its own trade since {str(book.pos.get('time_in') or '')[:5]}, which the account did "
                            f"not take; the account waits for its next signal."), ()
        if book.ctl.get("pending_entry"):
            return "busy", f"{who}: waiting for a price on a signal the account is not part of.", ()
        now_dt = ctx["now_dt"]
        if str(ctx.get("w0")) == now_dt.date().isoformat() and not config.ZERO_DTE_USE_NEXTWEEK \
                and config.hm(now_dt) >= config.mins(config.ZERO_DTE_NO_ENTRY):
            return "done", f"{who}: no new trades after {_clock(config.ZERO_DTE_NO_ENTRY)}.", ()
        if ctx.get("spot") is None and config.hm(now_dt) > config.mins(config.MARKET_OPEN):
            return "blind", f"{who}: no trusted Nifty price, so it cannot trade.", ()
        fire, why, ctl = _ask_book(book, ctx)
        if fire:
            return "near", f"{who}: its signal is on; it buys only if a suitable option is on offer.", ()
        if "no new entries after" in why:
            return "done", f"{who}: no new trades after {_clock(book.p['pb_entry_end'])}.", ()
        if why.startswith(("DAILY STOP", "pause:")):
            return "done", f"{who}: stopped for now by its daily limit.", ()
        if why.startswith("spot quote"):
            return "waiting", f"{who}: waiting for a fresh Nifty price.", ()
        rule = _opening_range_wait if book.p.get("entry_mode") == "orb" else _pullback_wait
        got = rule(why, book.p, ctx, ctl)
        if got:
            return got[0], f"{who}: {got[1]}.", got[2]
        return "waiting", f"{who}: no signal now.", ()
    except Exception:
        return "unknown", f"{who}: what it is waiting for cannot be read right now.", ()


def pair_waits(rows):
    """What the page draws for a flat account: one row for each side a book can still take, or one row for the book when
    no side is known. rows = [(book, state, line, sides)]."""
    out = []
    for b, state, line, sides in rows:
        words = line.split(": ", 1)[-1]
        for side, points, kind in sides or ((None, None, None),):
            used = kind == "used"
            out.append(dict(src=b, side=side, kind=None if used else kind, state=state, used=used, text=words,
                            points=round(float(points), 1) if _num(points) else None))
    return out


def pair_next(book, waits):
    """One line's worth of pair_waits for a book: its nearest open side. points only where they are the way to a signal
    (not the points a move is short, nor the edge of an expiry day's range); used = the one side already spent."""
    mine = [w for w in waits if w["src"] == book]
    near = [w for w in mine if w["kind"] in ("zone", "level") and w["points"] is not None]
    best = min(near, key=lambda w: w["points"]) if near else None
    spent = [w["side"] for w in mine if w["used"]]
    return dict(side=best["side"] if best else None, points=best["points"] if best else None,
                used=spent[0] if len(spent) == 1 else None)


def pair_buys_until(conductor, now_dt, w0=None):
    """"14:45": the time from which none of the account's books buys any more today, from the books' own settings."""
    from .. import config
    if now_dt is None:
        return None
    limit = min(config.mins(config.last_entry(now_dt)), config.mins(config.ZERO_DTE_NO_ENTRY)
                if str(w0) == now_dt.date().isoformat() and not config.ZERO_DTE_USE_NEXTWEEK else 24 * 60)
    ends = [(config.VARIANTS.get(m["book"]) or {}).get("pb_entry_end") for m in conductor.members]
    if not ends:
        return None
    return _clock(divmod(min(limit, max(config.mins(tuple(e)) if e else limit for e in ends)), 60))


def _pair_flat(out, eng, cb, ctx, conductor):
    from .. import config
    mode, last = out.get("mode"), _pair_last(cb.trades)
    now_dt = ctx.get("now_dt") or getattr(eng, "now_dt", None)
    minute = config.hm(now_dt) if now_dt is not None else None
    if mode == "PENDING":
        own = cb.ctl["owner"]
        name, (strike, rr) = pair_name(own.get("book")), str(own["key"]).split("|")[-2:]
        out["headline"] = f"Buying the {_contract(strike, rr)}, from {name}."
        return [f"{name} gave a signal at {own.get('time') or 'an unknown time'}.",
                "The account buys at the next traded price, so it holds nothing yet.",
                f"If no new price comes within about {config.ENTRY_FILL_MAX_S:g} seconds, nothing is bought."]
    if minute is not None and minute < config.mins(config.MARKET_OPEN):
        out["mode"], out["headline"] = "WAITING", "The market is not open yet."
        return [f"The account follows {' and '.join(pair_name(m['book']) for m in conductor.members)}.",
                f"It buys nothing before {_clock(config.SUPPRESS_UNTIL)}."]
    if mode == "PAUSED":
        # why nothing can be bought comes from the headline; a waiting line here would promise a trade
        out["headline"] = ("The kill switch is on. The account buys nothing." if ctx.get("kill") and not (ctx.get("blackout") or {}).get("on")
                           else "Market data is interrupted. The account buys nothing until it is clean.")
        return ["No trade is open.", last]
    if mode == "STOOD_DOWN" and not (minute is not None and minute < config.mins(config.SUPPRESS_UNTIL)):
        out["headline"] = "Done for today. No trade is open."
        return [last or "The account made no trade today."]
    out["mode"] = "WAITING"
    step = dict(ctx)
    step.pop("_step_cache", None)                       # the engine's own per-step notes are not written from here
    needs = [(m["book"],) + pair_need(m["book"], eng.books.get(m["book"]), step) for m in conductor.members]
    rows = [r[:3] for r in needs]
    out["waits"] = pair_waits(needs)
    out["books"] = [dict(book=b, ready=s in ("waiting", "near"), veto=None, text=line,
                         state={"near": "close to a signal", "busy": "own trade", "done": "done today", "off": "not running",
                                "blind": "no Nifty price", "unknown": "unknown"}.get(s, "waiting"), **pair_next(b, out["waits"])) for b, s, line in rows]
    if minute is not None and minute < config.mins(config.SUPPRESS_UNTIL):
        out["headline"] = f"No trade is open. The account buys nothing before {_clock(config.SUPPRESS_UNTIL)}."
        return [line for _, _, line in rows]
    states = {s for _, s, _ in rows}
    if "blind" in states:
        out["headline"] = "No trade is open. Nothing can be bought without a trusted Nifty price."
    elif states <= {"done", "off"}:
        out["mode"], out["headline"] = "STOOD_DOWN", "Done for today. No trade is open."
    else:
        if "near" in states:
            out["mode"] = "ARMED"
        out["headline"] = "No trade is open. Waiting for a signal."
    return [line for _, _, line in rows] + [last]


def pair_commentary(out, eng, ctx, cb, conductor, now):
    """Rewrite the card's headline, lines and commentary for the pair account, from its actual state."""
    out["waits"] = []
    out["buys_until"] = pair_buys_until(conductor, ctx.get("now_dt") or getattr(eng, "now_dt", None), ctx.get("w0"))
    say = _pair_holding(out, cb.pos, ctx, now) if cb.pos else _pair_flat(out, eng, cb, ctx, conductor)
    out["lines"] = []                                   # the exits are the ladder's rows; the prose is said once
    out["commentary"] = " ".join(s for s in say if s)


def pair_plain(eng):
    """The card when the words above could not be made: only what the account's own book says. Never raises."""
    head = "The account is not running."
    mode = "OFF"
    try:
        from .conductor import BOOK
        cb = (getattr(eng, "books", None) or {}).get(BOOK)
        if cb is not None and cb.pos:
            mode, head = "HOLDING", f"The account holds a trade from {pair_name(cb.pos.get('src'))}."
        elif cb is not None and cb.ctl.get("owner"):
            mode, head = "PENDING", "The account has a signal and is waiting for a price."
        elif cb is not None:
            mode, head = "WAITING", "No trade is open."
    except Exception:
        head = "The account's state cannot be read right now."
    more = "" if mode == "OFF" else " The details cannot be shown right now."
    return {"v": 1, "mode": mode, "headline": head, "lines": [], "commentary": head + more}
