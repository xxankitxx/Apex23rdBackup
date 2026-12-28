"""Summit entry feasibility, v1. No closed trades, outcome labels or file reads.

The only hard decision is whether to decline an otherwise admissible trigger.
The reference, sizing, owner priority and exits remain in the Conductor.
"""
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from numbers import Integral
import math
import statistics

from .. import config


HORIZON = 180
STEP = 15
HISTORY = 90 * 60
MIN_PATHS = 6
TARGET = .03
VERSION = "entry-v1.2"


def finite(x):
    return isinstance(x, (float, int)) and not isinstance(x, bool) and math.isfinite(x)


def fresh(o):
    return (o and finite(o.get("age")) and 0 <= o["age"] <= 5 and
            finite(o.get("ask")) and finite(o.get("bid")) and 0 < o["bid"] <= o["ask"])


def fees(q, value, buy, day=None):
    # Illustrative brokerage and rates, dated whole-lot slicing.
    services = 20 * config.slices(q, day) + value * .0003563
    return 1.18 * services + value * (.00003 if buy else .0015)


def required_points(cost, delta, gamma):
    """Stable positive root of |delta| x + gamma x²/2 = premium shortfall."""
    if not all(finite(x) for x in (cost, delta, gamma)) or abs(delta) > 1 or gamma < 0:
        return None
    if cost <= 0:
        return 0.
    d = abs(delta)
    if not d and not gamma:
        return None
    if gamma:
        cap = (1 - d) / gamma
        gain = cap * (1 + d) / 2
        if cost >= gain:
            return cap + (cost - gain)
    return 2 * cost / (d + math.sqrt(d*d + 2*gamma*cost))


def sweep(snap, i, q, buy, top):
    if not finite(top) or top <= 0 or not math.isfinite(q) or q <= 0 or q != int(q) or i < 0:
        return None
    px, sz = ("apx", "aq") if buy else ("bpx", "bq")
    try:
        sizes = snap["aqty" if buy else "bqty"]
    except (KeyError, ValueError):  # older depth-only snapshots
        sizes = None
    limit = None if sizes is None else float(sizes[i])
    left, total, last = q, 0., None
    for p, n in zip(snap[px][i][:5], snap[sz][i][:5]):
        p, n = float(p), float(n)
        if not (math.isfinite(p) and p > 0 and math.isfinite(n) and n >= 1 and n.is_integer()):
            return None
        if last is None:
            if abs(p-top) > .011:
                return None
            if limit is not None:
                if not math.isfinite(limit) or limit <= 0 or not limit.is_integer():
                    return None
                n = min(n, limit)
        elif (buy and p <= last) or (not buy and p >= last):
            return None
        take = min(left, int(n))
        total += take * p
        left -= take
        if not left:
            return total/q
        last = p
    return None


def visible_fill(ctx, opt, qty, *, buy=False, earliest=None):
    """All units at aligned, fresh, distinct bid levels. No last-price substitution."""
    try:
        i, now = opt["id"], ctx["now_s"]
        if not fresh(opt) or i is None or i < 0:
            return None
        snap = ctx.get("entry_snap")
        if snap is None:
            snap = ctx["_m"].snap
        stamp = int(snap["depth_ns"][i])
        if stamp <= 0 or not 0 <= now - stamp / 1e9 <= 5:
            return None
        if earliest is not None and (now - opt["age"] < earliest or stamp < round(earliest * 1e9)):
            return None
        return sweep(snap, i, qty, buy, opt["ask" if buy else "bid"])
    except (KeyError, AttributeError, IndexError, TypeError, ValueError, OverflowError):
        return None


def visible_bid(ctx, opt, qty, earliest=None):
    return visible_fill(ctx, opt, qty, earliest=earliest)


def funded_buy(o, snap, cash, day):
    """Maximum fee-funded whole lots. Missing depth is never a reason to downsize.

    First solve affordability at the best offer. Require depth for that ceiling
    before allowing an affordability reduction due to more expensive levels.
    Both searches are monotone and bounded, even for a one-tick option.
    """
    lot, top, i = config.LOT_SIZE, o["ask"], o["id"]
    if not finite(cash) or cash <= 0 or not finite(top) or top <= 0:
        return None
    hi = config.all_in_lots(cash, top)
    if hi < 1:
        return None

    def fits(lots, px):
        q = lots * lot
        return q * px + fees(q, q * px, True, day) <= cash + 1e-8

    if not fits(hi, top):
        lo = 0
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if fits(mid, top):
                lo = mid
            else:
                hi = mid
        hi = lo
    if not hi:
        return None
    ask = sweep(snap, i, hi * lot, True, top)
    if ask is None:
        return None
    if not fits(hi, ask):
        lo = 0
        while hi - lo > 1:
            mid = (lo + hi) // 2
            px = sweep(snap, i, mid * lot, True, top)
            if px is None:
                return None
            if fits(mid, px):
                lo, ask = mid, px
            else:
                hi = mid
        hi = lo
    if not hi:
        return None
    q = hi * lot
    return q, ask, fees(q, q * ask, True, day)


def friction(o, snap, now, cash):
    """Estimate both legs for the whole indicative ask quantity. Never trim for depth."""
    day = datetime.fromtimestamp(now, config.IST).date().isoformat()
    i = o["id"]
    age = now - float(snap["depth_ns"][i])*1e-9
    if not 0 <= age <= 5 or int(snap["depth_ns"][i]) <= 0:
        return None
    order = funded_buy(o, snap, cash, day)
    if order is None:
        return None
    q, ask, buy_fee = order
    bid = sweep(snap, i, q, False, o["bid"])
    if bid is None:
        return None
    charge = (buy_fee + fees(q, q*bid, False, day))/q
    return dict(units=q, buy=ask, sell=bid, depth_age=age, fee_pts=charge, fee_day=day,
                friction=ask-bid+charge)


@dataclass(frozen=True, slots=True)
class Frame:
    t: float
    future: float
    # key -> (bid, ask, IV in percentage points)
    quotes: dict


def frame(ctx, snap, fid):
    age = ctx.get("fut_age")
    if fid is None or not finite(age) or not 0 <= age <= 5 or (ctx.get("blackout") or {}).get("on"):
        return None
    b, a = float(snap["bid"][fid]), float(snap["ask"][fid])
    if not 0 < b <= a or not math.isfinite(a) or a-b > config.FUT_MID_MAX_SPREAD:
        return None
    quotes = {o["key"]: (o["bid"], o["ask"], o["iv"]) for o in ctx["options"]
              if fresh(o) and finite(o.get("iv")) and o["iv"] > 0}
    return Frame(ctx["now_s"], (a+b)/2, quotes)


class EntryTape:
    """Shared read-only-at-decision market history. Never forward-fill a missing second."""
    def __init__(self):
        self.frames = {}
        self.times = deque()
        self.last = None

    def checkpoint(self):
        # Completed Frame objects and their quote mappings are never mutated.
        # Copy only the two rolling indexes before handing them to the saver.
        clone = EntryTape()
        clone.last, clone.times, clone.frames = self.last, self.times.copy(), self.frames.copy()
        return clone

    def update(self, ctx, snap, fid):
        sec = int(ctx["now_s"])
        if self.last is None or sec > self.last:
            z = frame(ctx, snap, fid)
            for old in range(max(sec-HISTORY, (self.last or sec)-64), sec-64):
                if old % STEP:
                    self.frames.pop(old, None)
            self.last = sec
            if z is not None:
                self.frames[sec] = z
                self.times.append(sec)
            while self.times:
                t = self.times[0]
                # Keep all recent seconds and every fifteenth older second.
                if t >= sec-HISTORY:
                    break
                self.times.popleft()
                self.frames.pop(t, None)
        return self

    def analogues(self, now, key, sign, drift):
        """Completed disjoint 3-minute paths. Prefer matching prior one-minute direction."""
        end = (int(now)-60)//STEP*STEP
        all_paths, matched = [], []
        for j in range(end, end-HISTORY, -HORIZON):
            first = j-HORIZON
            if first < now-HISTORY:
                break
            path = [self.frames.get(i) for i in range(first, j+1, STEP)]
            if any(f is None or key not in f.quotes or f.t > now-59 for f in path):
                continue
            start = path[0]
            # Historical changes, anchored at the current option's Greeks.
            seq = [(sign*(z.future-start.future), z.quotes[key][2]-start.quotes[key][2],
                    (z.t-start.t)/60) for z in path[1:]]
            all_paths.append(seq)
            prev = self.frames.get(first-60)
            if prev is not None and (sign*(start.future-prev.future) >= 0) == (drift >= 0):
                matched.append(seq)
        return (matched, "direction") if len(matched) >= MIN_PATHS else (all_paths, "both")


def scenario_stats(paths, delta, gamma, theta, vega, cost, premium):
    """Compare a 3% favorable bid move and cost recovery with a 3% adverse move.

    Non-overlap avoids counting a single push many times. These are scenario
    counts, never calibrated trade win odds. No future trigger labels enter.
    """
    reach = clear = 0
    favorable, iv_changes = [], []
    for path in paths:
        recovered = False
        high = 0.
        iv_changes.append(path[-1][1])
        for dx, div, minutes in path:
            # A quadratic extrapolated far against a long option would turn
            # upwards again. Stop at zero local delta and cap it at one.
            d = abs(delta)
            u = max(-d/gamma, min((1-d)/gamma, dx)) if gamma else dx
            underlying = d*u + .5*gamma*u*u + (dx-u if dx > u else 0)
            pnl = underlying + vega*div + theta*minutes - cost
            if pnl <= -TARGET * premium:
                break
            high = max(high, dx)
            if pnl >= 0:
                recovered = True
            if pnl >= TARGET * premium:
                reach += 1
                break
        favorable.append(high)
        clear += int(recovered)
    n = len(paths)
    # Infinite-horizon driftless barrier comparison only, never an entry vote.
    barrier = TARGET * premium
    reference = max(0., min(1., 1-cost/barrier)) if barrier > 0 else None
    return dict(paths=n, reached=reach, cleared=clear, reach_rate=reach/n,
                driftless_recovery_reference=reference, driftless_target_reference=reference/2 if reference is not None else None,
                clear_rate=clear/n, median_favorable=statistics.median(favorable),
                iv_quartiles=statistics.quantiles(iv_changes, n=4, method="inclusive"))


def decision(ctx, key, cash):
    """Snapshot only. A missing or stale input cannot create a new veto."""
    now = ctx["now_s"]
    facts = dict(version=VERSION, at=now, veto=False, action="fallback")

    def answer(why, action="fallback"):
        return dict(facts, action=action, veto=action=="decline", why=why)

    tape = ctx.get("entry_tape")
    o = ctx.get("by_key", {}).get(key)
    if tape is None or not fresh(o) or o.get("rr") not in ("CE", "PE"):
        return answer("missing tape or stale candidate quote")
    sign = 1 if o["rr"] == "CE" else -1
    mate = key.rsplit("|", 1)[0] + ("|PE" if sign == 1 else "|CE")
    other = ctx["by_key"].get(mate)
    if not fresh(other):
        return answer("missing opposite quote")
    delta, gamma, theta, iv = (o.get(k) for k in ("delta", "gamma", "theta_min", "iv"))
    vega = ctx["entry_greeks"].get(o["id"], {}).get("vega")
    if not (all(finite(x) for x in (delta, gamma, theta, vega, iv)) and
            0 < sign*delta <= 1 and gamma >= 0 and theta <= 0 and vega > 0 and iv > 0):
        return answer("missing or invalid option sensitivities")
    snap = ctx["entry_snap"]
    live = frame(dict(ctx, options=()), snap, ctx["entry_fid"])
    if live is None:
        return answer("untrusted future")
    # These paths advance in wall-clock minutes. Other engine rules intentionally
    # quote a calendar day's theta spread over 375 continuous trading minutes.
    session_theta = theta
    theta = session_theta * (375.0 / 1440.0)
    facts.update(delta=delta, gamma=gamma, theta_min=theta, theta_session_min=session_theta,
                 theta_clock="calendar", vega=vega, iv=iv,
                 future=live.future, bid=o["bid"], ask=o["ask"], opposite=mate)
    pricing = friction(o, snap, now, cash)
    if pricing is None:
        return answer("cannot verify both sides for the full quantity")
    facts.update(pricing)
    cost = pricing["friction"]
    premium = pricing["buy"]
    facts.update(break_even_points=required_points(cost-3*theta, delta, gamma),
                 target_points=required_points(cost+TARGET*premium-3*theta, delta, gamma))
    peers = ctx.get("summit_peers") or {}
    votes = {k: sign*peers[k] for k in ("bank", "fin", "basket")
             if finite(peers.get(k)) and (k != "basket" or (peers.get("coverage") or 0) >= .70)}
    against = sum(x < 0 for x in votes.values())
    backing = sum(x > 0 for x in votes.values())
    facts.update(peer_returns=votes, against=against, backing=backing)
    if len(votes) < 2:
        return answer("insufficient fresh peer coverage")
    for lag in (15, 60):
        h = tape.frames.get(int(now)-lag)
        if (h is None or abs(now-h.t-lag) > 1 or key not in h.quotes or mate not in h.quotes):
            return answer(f"missing matched {lag}s prices")
        b, a, old_iv = h.quotes[key]
        ob, oa, _ = h.quotes[mate]
        facts[str(lag)] = dict(t=h.t, push=sign*(live.future-h.future),
            own=o["bid"]-a, sold=o["ask"]-b, opposite=other["bid"]-oa,
            cover=other["ask"]-ob, iv_change=iv-old_iv)
    short, minute = facts["15"], facts["60"]
    # Protect current participation, including a premium that is already
    # outpacing the forward, and a retreat across the opposing spread.
    protected = (backing >= 2 or any(x["own"] > 0 or (x["cover"] < 0 and x["push"] > 0)
                                     for x in (short, minute)))
    facts["protected"] = protected
    paths, group = tape.analogues(now, key, sign, minute["push"])
    facts.update(paths=len(paths), group=group)
    if len(paths) < MIN_PATHS:
        return answer("insufficient completed three-minute paths")
    stats = scenario_stats(paths, delta, gamma, theta, vega, cost, premium)
    facts.update(stats)
    facts["points_by_iv"] = [required_points(cost+TARGET*premium-3*theta-vega*change,
                                              delta, gamma) for change in stats["iv_quartiles"]]
    # Two ways a push can fail: the other side is gaining while the future
    # turns, or a favorable move is absorbed without reaching the option bid.
    reversal = short["push"] < 0 and short["opposite"] > 0 and short["sold"] < 0
    for lag, x in ((15, short), (60, minute)):
        x["break_even_points"] = required_points(cost-theta*lag/60, delta, gamma)
    absorbed = any(x["push"] >= x["break_even_points"] and x["own"] <= 0
                   for x in (short, minute))
    weak = 3 * stats["reached"] <= stats["paths"] and 2 * stats["cleared"] <= stats["paths"]
    facts.update(reversal=reversal, absorbed=absorbed, weak=weak)
    # Log the blocked case too, to distinguish "safeguard fired" from
    # "safeguard actually changed a decision". No change to the veto rule.
    would_decline = weak and against >= 2 and (reversal or absorbed)
    facts["protected_override"] = bool(protected and would_decline)
    if protected:
        return answer("runner safeguard: premium expansion, opposing retreat or peer support", "keep")
    if would_decline:
        return answer("weak paths, adverse peers and " +
                      ("opposing premium expansion" if reversal else "poor bid response"), "decline")
    return answer("insufficient joint evidence to reject", "keep")


def evidence_row(quote, key):
    """Verify the current contract for reports. Its row may move on reconnect."""
    if not key or not quote or quote.get("key") != key:
        return None
    i = quote.get("id")
    # Negative indices and Boolean values can silently select a different row.
    return i if isinstance(i, Integral) and not isinstance(i, bool) and i >= 0 else None


def markout(ctx, key, reading, due):
    """An as-of snapshot, not necessarily a new quote after the horizon."""
    now, o, snap = ctx["now_s"], ctx.get("by_key", {}).get(key), ctx.get("entry_snap")
    info = dict(due=due, measured_at=now, post_horizon=False)
    if (snap is None or not fresh(o) or not 0 <= now-due <= 1
            or (ctx.get("blackout") or {}).get("on")):
        return dict(info, issue="quote unavailable on time")
    q, i = reading["units"], evidence_row(o, key)
    if i is None:
        return dict(info, issue="quote identity unavailable")
    try:
        receipts = snap["recv_ns"]
    except (KeyError, ValueError):
        receipts = None
    stamp, tick = int(snap["depth_ns"][i]), now - o["age"]
    received = int(receipts[i]) if receipts is not None else None
    info.update(quote_at=tick, depth_ns=stamp, recv_ns=received)
    if (stamp <= 0 or not 0 <= now - stamp/1e9 <= 5 or
            (received is not None and (received <= 0 or not 0 <= now - received/1e9 <= 5))):
        return dict(info, issue="sell depth or receipt unavailable")
    px = sweep(snap, i, q, False, o["bid"])
    if px is None:
        return dict(info, issue="sell depth unavailable")
    info["post_horizon"] = (tick >= due and received is not None
                            and min(stamp, received) >= round(due*1e9))
    info["basis"] = "post_horizon" if info["post_horizon"] else "as_of"
    value = q * reading["buy"]
    live = frame(dict(ctx, options=()), snap, ctx["entry_fid"])
    return dict(info, units=q, sell=px, future=live.future if live else None,
                net=q*px-value-fees(q, value, True, reading.get("fee_day"))-fees(q, q*px, False, reading.get("fee_day")))
