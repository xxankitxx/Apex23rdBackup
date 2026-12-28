"""Bounded snapshots for the read-only dashboard. Never writes market or trade state."""
from math import isfinite

from .. import config


# The engine reads its clock first and copies the feed table a moment later. A quote that lands in between is stamped up to a
# few thousandths of a second after `now`: it is the newest quote there is, not a missing one.
MID_STEP_S = .25


def _number(x):
    x = float(x)
    return x if isfinite(x) and x > 0 else None


def attach_quotes(state, snap, now, fid, fut_age, chain_expiry, greek_stamp=None,
                  open_epoch=None, chain_ns=None):
    """Only mutate new presentation rows. Keep quote and depth clocks separate.

    Publish the timestamp last. Without it the UI rejects incomplete enrichment.
    No additional scans of the instrument universe or exchange requests.
    """
    now = float(now)
    if not isfinite(now) or now <= 0:
        return
    if snap is None and not state["heroes"] and not state["eq"] and fid is None:
        state.update(fut_age=None, published_s=now)
        return

    received, depth, printed = snap["recv_ns"], snap["depth_ns"], snap["ltt"]
    bid, ask, ltp = snap["bid"], snap["ask"], snap["ltp"]
    bqty, aqty, bpx, bq = snap["bqty"], snap["aqty"], snap["bpx"], snap["bq"]

    def age(column, i):
        stamp = int(column[i])
        if stamp <= 0:
            return None
        dt = now - stamp / 1e9
        if dt < -MID_STEP_S:
            return None
        seconds = round(dt, 4)
        return seconds if seconds > 0 else 0

    def trade_age(i):
        # A reordered quote refreshes recv_ns while leaving the last print unchanged.
        stamp = _number(printed[i])
        # Feed storage tolerates jitter. A dashboard return must still have
        # two causal prints from this session. A fast exchange clock can
        # qualify on the next publication without discarding the packet.
        if not stamp or stamp > now or (open_epoch and stamp < open_epoch):
            return None
        return round(now - stamp, 3)

    for row in state["heroes"]:
        i = row["id"]
        stamp = _number(printed[i])
        prior_session = open_epoch and stamp and stamp < open_epoch
        row.update(age_s=None if prior_session else age(received, i), depth_age_s=age(depth, i),
                   bid=_number(bid[i]), ask=_number(ask[i]), bqty=_number(bqty[i]), aqty=_number(aqty[i]),
                   depth_bid=_number(bpx[i, 0]), depth_bqty=_number(bq[i, 0]))
    for row in state["eq"]:
        i = row["id"]
        quote, trade = age(received, i), trade_age(i)
        if quote is None or trade is None:
            age_s = None
        else:
            age_s = trade if trade > quote else quote
        row.update(age_s=age_s, ltp=_number(ltp[i]))
    if fid is not None:
        state.update(fut_bid=_number(bid[fid]), fut_ask=_number(ask[fid]),
                     fut_trade_age_s=trade_age(fid), fut_trade_stamp_s=_number(printed[fid]),
                     fut_depth_age_s=age(depth, fid))
    state.update(fut_age=max(0., fut_age) if fid is not None and fut_age is not None and isfinite(fut_age) and fut_age >= -MID_STEP_S else None,
                 greek_age_s=round(now - greek_stamp, 4) if greek_stamp and 0 < greek_stamp <= now else None,
                 chain_stamp_s=chain_ns / 1e9 if chain_ns and chain_ns > 0 else None,
                 chain_expiry=chain_expiry, lot_size=config.LOT_SIZE, published_s=now)
