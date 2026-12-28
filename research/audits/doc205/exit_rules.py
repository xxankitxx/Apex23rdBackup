"""Doc 205 A/E, offline only. The caller owns one state per account position.

The source book closes first. These are additional opportunities to leave, never
vetoes of native exits. A decision uses the current visible *whole* bid after
fees. A sale needs a different, subsequent quote and depth publication. There
is no interpolation, top-quote fallback, reduction in quantity or LTP sale here.
"""

from apex.engine.summit_entry import fees, finite, fresh
from apex.engine.summit_net import depth_mark

MAX_DELAY = 5.0
BROKEN_BY = 3.0  # index points, the existing retest failure tolerance
EARLY = 60
STALL = 300
SMALL = 3.0     # percentage points of paid premium, after charges
ARM = 10.0
RUNNER = 20.0


def _fresh_index(price, age):
    return finite(price) and price > 0 and finite(age) and 0 <= age <= MAX_DELAY


def _other(key):
    head, sep, side = key.rpartition("|")
    if not sep or side not in ("PE", "CE"):
        return None
    return head + ("|PE" if side == "CE" else "|CE")


def _opposite(ctx, key):
    o = (ctx.get("by_key") or {}).get(key)
    return o if o and o.get("key") == key and fresh(o) else None


def initialize(book, pe, ctx):
    """Snapshot at trigger. No references to shared engine dictionaries retained."""
    key = pe.get("key") or ""
    mirror = _other(key)
    opp = _opposite(ctx, mirror) if mirror else None
    spot = ctx.get("spot")
    return {"book": book, "key": key, "other": mirror,
            "opp_start": opp["ask"] if opp else None,
            "signal_spot": spot if _fresh_index(spot, ctx.get("spot_age")) else None}


def _anchor(state, pos, d):
    # Both records are frozen on the source position at entry. Retest books
    # publish their exact armed level only in prose, so label the proxy honestly.
    orb = pos.get("orb") or {}
    pb = pos.get("pb") or {}
    for name, value in (("opening boundary", orb.get("or_hi" if d > 0 else "or_lo")),
                        ("pullback extreme", pb.get("pbx")),
                        ("trigger spot proxy", state.get("signal_spot")),
                        ("fill spot proxy", pos.get("spot_in"))):
        if finite(value) and value > 0:
            return name, value
    return "unknown", None


def _breadth_against(ctx, d):
    """Breadth in Regime.view is agreement with the *future*, not with CE."""
    r = ctx.get("regime") or {}
    b, orient = r.get("breadth"), r.get("dir")
    if (r.get("state") in (None, "WARMING") or orient not in (-1, 1)
            or not finite(b) or not 0 <= b <= 1):
        return None
    return b if orient == -d else 1 - b


def _blank(label):
    return {"state": label, "exit_a": None, "exit_e": None, "bid": None}


def _reset(state):
    # Do not allow confirmation, a peak, or a stall count to span a bad feed.
    for key in ("intent", "candidate", "peak", "peak_fut", "peak_ask", "opp_start",
                "samples", "wins", "sample_t", "sample_rx", "sample_depth"):
        state.pop(key, None)


def _mark(pos, ctx, after):
    """Require both exchange-adapter receipts strictly later than 'after'."""
    quote = (ctx.get("by_key") or {}).get(pos["key"])
    if not quote or quote.get("key") != pos["key"] or not fresh(quote):
        return None
    try:
        snap = ctx["entry_snap"]
        ix = quote["id"]
        received = int(snap["recv_ns"][ix])
        depth = int(snap["depth_ns"][ix])
    except (KeyError, IndexError, TypeError, ValueError, OverflowError):
        return None
    if min(received, depth) <= round(after * 1e9) or ctx["now_s"] - quote["age"] <= after:
        return None
    last = quote.get("ltp")
    if finite(last) and last > 0 and quote["bid"] < last / 2:
        return None
    price = depth_mark(ctx, quote, pos, buy=False)
    if not finite(price) or price <= 0:
        return None
    return float(price), received, depth


def _route(state, label, now, diagnostics, mark):
    request = state.get("intent")
    if request is None:
        return _blank(label)
    if mark is None:
        return _blank("awaiting fresh depth")
    state.pop("intent")
    diagnostics.update(trigger_t=request["time"], bid=mark[0], state=request["label"],
                       exit_a=request["a"], exit_e=request["e"], delay_s=round(now-request["time"], 4))
    return diagnostics


def evaluate(state, pos, ctx):
    """Called after native follow on every step. Configure state['enabled'] to A, E or AE.

    No order if inputs are absent. An exit indication has a finite trigger_t and
    a later full-size bid. Use exit_basis='visible_bid_vwap' with close_trade.
    """
    now = ctx.get("now_s")
    if (not pos or pos.get("pending") or pos.get("unresolved") or pos.get("stale_exit")
            or ctx.get("risk_only") or (ctx.get("blackout") or {}).get("on")):
        _reset(state)
        return _blank("source or feed guard")
    opened = pos.get("t_in")
    if not finite(now) or not finite(opened) or now <= opened:
        return _blank("awaiting first mark")
    key = pos.get("key")
    if not key or state.get("key") not in (None, "", key) or state.get("opened", opened) != opened:
        return _blank("position mismatch")
    if "opened" not in state:
        d = pos.get("dir")
        paid, qty, charge = pos.get("fill_entry"), pos.get("qty"), pos.get("buy_fee")
        if (d not in (-1, 1) or pos.get("rr") != ("CE" if d == 1 else "PE")
                or not finite(paid) or paid <= 0 or not finite(qty) or qty < 1 or int(qty) != qty
                or not finite(charge) or charge < 0 or pos.get("fill_in") == "ltp"):
            return _blank("invalid opening data")
        state.update(opened=opened, key=key, other=_other(key), anchor=_anchor(state, pos, d))
    prev = state.get("last_t", now)
    state["last_t"] = now
    if now < prev or now-prev > MAX_DELAY:
        _reset(state)
        return _blank("sampling gap")
    req = state.get("intent")
    if req is not None:
        if now-req["time"] <= MAX_DELAY:
            return _route(state, "awaiting fresh depth", now, req["details"],
                          _mark(pos, ctx, req["time"]))
        state.pop("intent")
        state["expired"] = state.get("expired", 0) + 1
        return _blank("unfilled exit expired")

    # At most one decision observation per elapsed second. Retry a missing
    # initial snapshot next second. Pending orders are checked every 100 ms.
    elapsed = now - opened
    slot = int(elapsed)
    if slot <= state.get("slot", 0):
        return _blank("between samples")
    state["slot"] = slot
    fut = ctx.get("fut_mid")
    spot = ctx.get("spot")
    if not (_fresh_index(fut, ctx.get("fut_age")) and _fresh_index(spot, ctx.get("spot_age"))):
        state.pop("candidate", None)
        return _blank("stale underlying")
    mark = _mark(pos, ctx, opened)
    if not mark:
        state.pop("candidate", None)
        return _blank("no whole bid")
    bid, rx, depth = mark
    if rx <= state.get("sample_rx", 0) or depth <= state.get("sample_depth", 0):
        return _blank("unchanged quote or depth")
    state.update(sample_rx=rx, sample_depth=depth)
    qty, paid, d = pos["qty"], pos["fill_entry"], pos["dir"]
    charge = pos["buy_fee"] + fees(qty, qty*bid, False, ctx["now_dt"].date())
    net = round(qty*(bid-paid)-charge, 2)
    pct = net * 100.0 / (qty*paid)
    other = _opposite(ctx, state["other"]) if state["other"] else None
    if pct > state.get("peak", float("-inf")):
        state.update(peak=pct, peak_fut=fut, peak_ask=other["ask"] if other else None)
    state["samples"] = state.get("samples", 0) + 1
    state["wins"] = state.get("wins", 0) + int(net > 0)
    peak = state["peak"]
    from_peak = peak >= SMALL
    anchor_name, level = state["anchor"]
    lost = level is not None and (spot-level)*d <= -BROKEN_BY
    f0 = state["peak_fut"] if from_peak else pos.get("fut_in")
    adverse = finite(f0) and f0 > 0 and (fut-f0)*d <= -BROKEN_BY
    ask0 = state.get("peak_ask") if from_peak else state.get("opp_start")
    # Demand a bid above the previous ASK, not merely a widening offered price.
    opp = bool(other and ask0 and other["bid"] > ask0)
    against = _breadth_against(ctx, d)
    breadth = against is not None and against >= .60
    confirmed = lost and adverse and (opp or breadth)
    runner = peak >= RUNNER
    stall = (elapsed >= STALL and pct <= 0 and peak < SMALL and state["samples"] >= .8*slot
             and state["wins"] <= .2*state["samples"])
    early = elapsed <= EARLY and peak < SMALL and pct <= -5
    giveback = from_peak and pct <= 0
    label = ("runner" if runner else "giveback" if giveback else "early failure" if early
             else "stall" if stall else "profitable" if pct > 0 else "developing")
    # A requires a lost setup at a substantial retreat. E distinguishes
    # failures at inception, stalls and reversals. Runners also need BOTH
    # confirmations and must have surrendered three quarters of their gain.
    a = e = None
    enabled = state.get("enabled", "AE")
    if confirmed:
        if "A" in enabled and peak >= ARM and pct <= peak/2:
            a = "A premise lost"
        if "E" in enabled:
            if runner:
                if pct <= peak/4 and opp and breadth:
                    e = "E runner failed"
                elif "A" in enabled:
                    a = None
            elif early or stall or giveback:
                e = "E " + label
    details = dict(net_pct=round(pct, 4), peak_pct=round(peak, 4), position_s=round(elapsed, 2),
                   level=level, anchor=anchor_name, lost=lost, adverse=adverse, opposing=opp,
                   breadth_against=against, samples=state["samples"], trigger_bid=bid)
    # Two distinct one-second observations guard against a single torn bar.
    prior = state.pop("candidate", None)
    if a or e:
        if prior and now-prior[0] <= 2.01:
            aa = a if prior[1] == a else None
            ee = e if prior[2] == e else None
            if aa or ee:
                state["intent"] = dict(time=now, a=aa, e=ee, label=label, details=details)
                return dict(_blank("awaiting fresh depth"), **details)
        state["candidate"] = (now, a, e)
    return dict(_blank(label), **details)
