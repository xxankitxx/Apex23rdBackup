"""13 Dec (owner: "Yes, build it", after report 131): the open-interest MONEY MAP, a picture for the dashboard.

Once a minute, from the broker's whole-chain open interest and the option quotes the engine already holds:
rupees standing at each strike, the part already in the money, the average price that open interest was put on at
(an average-cost book kept per strike and side through the expiry week), the writers' running gain or loss, the
level where option holders are paid least (max pain) and the rupees the writers lose for each point the index
settles higher.

DISPLAY ONLY. Nothing reads this for a decision, and nothing should without new proof: on 37 taped sessions this
money followed the index by 1 to 30 minutes and never led it, and no entry rule built from it removed losing trades
without removing winning ones (docs/131). The view says so on its face.

Measured: open interest (whole chain), quotes of the strikes on the feed. Not modelled: a strike with no quote shows
its open interest and in-the-money rupees only, no premium worth and no cost.
Limits carried over from the study: the exchange publishes open interest about once a minute; a change is net, so
openings and closings inside a minute cancel; the cost book starts when a strike is first seen (book_from) and
assumes a writer who holds naked, which the feed cannot confirm.
"""
import json
import os
from bisect import bisect_left
from collections import deque

import numpy as np

CR = 1e7
NEAR = 400.0          # points either side of the forward that count as "near the money" (always quoted on the feed)
SPAN = 500.0          # strikes shown in the table
BOOK_FILE = "money_map.json"


def pain_curve(K, oc, op, step=10.0):
    """rupees all option holders are paid if the index settles at X, on a grid of X; (X, pain)."""
    K = np.asarray(K, float)
    X = np.arange(K[0], K[-1] + step * 0.5, step)
    oc, op = np.asarray(oc, float), np.asarray(op, float)
    if K.ndim == 1 and oc.shape == op.shape == K.shape:
        # One private grid, keeping both full strike reductions in their
        # original order. Reversing the subtraction still matters at zero.
        grid = X[:, None] - K[None, :]
        np.maximum(grid, 0, out=grid)
        np.multiply(oc[None, :], grid, out=grid)
        p = grid.sum(1)
        np.subtract(K[None, :], X[:, None], out=grid)
        np.maximum(grid, 0, out=grid)
        np.multiply(op[None, :], grid, out=grid)
        return X, p + grid.sum(1)
    p = (oc[None, :] * np.maximum(X[:, None] - K[None, :], 0)).sum(1) + \
        (op[None, :] * np.maximum(K[None, :] - X[:, None], 0)).sum(1)
    return X, p


def book_step(st, oi, px):
    """one strike and side of the average-cost book: st = [open interest, cost per unit] or None. New open interest
    comes in at the price of the minute; open interest that goes away leaves at the average cost. Returns st."""
    if not (oi == oi and px == px) or oi < 0 or px <= 0:
        return st
    if st is None or st[0] <= 0 or not st[1] == st[1]:
        return [float(oi), float(px)]
    if oi > st[0]:
        st[1] = (st[1] * st[0] + (oi - st[0]) * px) / oi
    st[0] = float(oi)
    return st


def load_book(path, expiry):
    """the saved book of this expiry, or an empty one (another expiry's book is not carried over)."""
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        if d.get("expiry") == expiry and isinstance(d.get("book"), dict):
            return {k: [float(v[0]), float(v[1])] for k, v in d["book"].items()}, d.get("from")
    except (OSError, ValueError, TypeError, IndexError):
        pass
    return {}, None


class Live:
    def __init__(self, day, expiry, book=None, book_from=None):
        self.day, self.expiry = day, expiry
        self.book = book or {}
        self.book_from = book_from or day
        self.oi0 = None                          # the first chain of the session: {strike: (call, put)}
        self.hist = deque(maxlen=45)             # (minute, near call OI, near put OI, forward)
        self.v = {"ok": False, "day": day, "why": "waiting for the first open-interest chain"}
        self.err = None

    def saved(self):
        return {"expiry": self.expiry, "day": self.day, "from": self.book_from, "book": self.book}

    def minute(self, m, F, chain, quotes, chain_age=None, oi_feed=None):
        """m = minutes from 09:15 of the minute just closed; F = the forward; chain = {strike: {"call": oi, "put": oi}}
        (the broker's whole chain); quotes = {(strike, "CE" | "PE"): mid price} for the strikes on the feed;
        oi_feed = {(strike, "CE" | "PE"): open interest} from the feed itself, which wins over the chain where it has
        a strike (the chain is polled every 90 s and can stop; the feed's own figure is the same number, fresher)."""
        if not chain or not (F == F) or F <= 0:
            return self.v
        ks = sorted(int(float(k)) for k in chain)
        K = np.array(ks, float)
        # Pressure replaces the entire chain on refresh. Both sides read
        # the same rows of this minute's snapshot in the original strike order.
        rows = [chain.get(str(k)) or chain.get(k) or chain.get(float(k)) or {} for k in ks]
        oc = np.array([float(row.get("call") or 0.0) for row in rows])
        op = np.array([float(row.get("put") or 0.0) for row in rows])
        n_feed = 0
        for (k, rr), o in (oi_feed or {}).items():
            # The feed supplies integer strikes. Search the ordered list directly,
            # keeping the first occurrence when several keys cover a strike.
            j = bisect_left(ks, k) if type(k) is int and -2**53 < k < 2**53 else int(K.searchsorted(k))
            if j < len(ks) and ks[j] == k and o == o and o >= 0:
                (oc if rr == "CE" else op)[j] = o
                n_feed += 1
        if self.oi0 is None:
            self.oi0 = {k: (oc[j], op[j]) for j, k in enumerate(ks)}
        pc = np.array([quotes.get((k, "CE"), np.nan) for k in ks], float)
        pp = np.array([quotes.get((k, "PE"), np.nan) for k in ks], float)
        cost = np.full((len(ks), 2), np.nan)
        sides = ((0, "CE", oc, pc), (1, "PE", op, pp))
        for j, k in enumerate(ks):
            for s, rr, oi, px in sides:
                key = f"{k}|{rr}"
                st = book_step(self.book.get(key), oi[j], px[j])
                if st is not None:
                    self.book[key] = st
                    cost[j, s] = st[1]
        X, p = pain_curve(K, oc, op)
        mp = float(X[int(np.argmin(p))])
        below = K < F
        slope = float((oc * below).sum() - (op * ~below).sum())          # rupees a point, + = writers lose if higher
        ic, ip_ = oc * np.maximum(F - K, 0), op * np.maximum(K - F, 0)
        near = np.abs(K - F) <= NEAR
        wc = np.where(np.isfinite(pc), oc * pc, np.nan)
        wp = np.where(np.isfinite(pp), op * pp, np.nan)
        plc, plp = oc * (cost[:, 0] - pc), op * (cost[:, 1] - pp)        # writers' gain (+) or loss (-)
        nc, npv = float(oc[near].sum()), float(op[near].sum())
        self.hist.append((int(m), nc, npv, float(F)))
        old = next((h for h in self.hist if h[0] >= m - 30), None)
        chg = lambda now, then: (100.0 * (now - then) / then) if then and then > 0 else None
        side = lambda w, i, pl, o, col, o30: {
            "oi": float(o.sum()), "near_oi": float(o[near].sum()), "worth_cr": float(np.nansum(w)) / CR,
            "itm_cr": float(i.sum()) / CR, "tv_cr": float(np.nansum(w[near] - i[near])) / CR,
            "pnl_cr": float(np.nansum(pl[near])) / CR,
            "collected_cr": float(np.nansum((o * cost[:, col])[near])) / CR, "near_oi_chg30": o30}
        c = side(wc, ic, plc, oc, 0, chg(nc, old[1]) if old and old[0] < m else None)
        p_ = side(wp, ip_, plp, op, 1, chg(npv, old[2]) if old and old[0] < m else None)
        under = None
        if c["pnl_cr"] < 0 or p_["pnl_cr"] < 0:
            under = "call" if c["pnl_cr"] < p_["pnl_cr"] else "put"
        jc = np.where(K >= F, oc, -1.0)
        jp = np.where(K <= F, op, -1.0)
        a, b = int(jc.argmax()), int(jp.argmax())
        rows, top = [], max(float(oc[np.abs(K - F) <= SPAN].max(initial=0)), float(op[np.abs(K - F) <= SPAN].max(initial=0)), 1.0)
        atm = int(np.abs(K - F).argmin())
        for j, k in enumerate(ks):
            if abs(k - F) > SPAN:
                continue
            o0 = self.oi0.get(k, (None, None))
            one = lambda s, o, px, w, i, pl, o_then, be: {
                "oi": float(o), "bar": float(o) / top, "d_oi": (float(o) - o_then) if o_then is not None else None,
                "px": float(px), "worth_cr": float(w) / CR, "itm_cr": float(i) / CR, "cost": float(cost[j, s]),
                "be": float(be), "pnl_cr": float(pl) / CR}
            rows.append({"k": k, "atm": j == atm, "cwall": bool(j == a and jc[a] > 0), "pwall": bool(j == b and jp[b] > 0),
                         "c": one(0, oc[j], pc[j], wc[j], ic[j], plc[j], o0[0], k + cost[j, 0]),
                         "p": one(1, op[j], pp[j], wp[j], ip_[j], plp[j], o0[1], k - cost[j, 1])})
        mm = 9 * 60 + 15 + int(m) + 1
        self.v = {"ok": True, "day": self.day, "expiry": self.expiry, "m": int(m), "t": f"{mm // 60:02d}:{mm % 60:02d}",
                  "F": float(F), "maxpain": mp, "gap": float(F) - mp, "slope_cr_100": slope * 100.0 / CR,
                  "step_cr_100": float(np.interp(F + 100.0, X, p) - np.interp(F, X, p)) / CR,
                  "ref_min": (int(m) - old[0]) if old and old[0] < m else None,
                  "call": c, "put": p_, "under": under,
                  "cwall": {"k": ks[a], "oi": float(oc[a]), "dist": ks[a] - float(F)} if jc[a] > 0 else None,
                  "pwall": {"k": ks[b], "oi": float(op[b]), "dist": float(F) - ks[b]} if jp[b] > 0 else None,
                  "f30": (float(F) - old[3]) if old and old[0] < m else None,
                  "chain_age": chain_age, "n_feed": n_feed, "n_strikes": len(ks), "n_quoted": int(np.isfinite(pc).sum()),
                  "book_from": self.book_from, "rows": rows[::-1]}
        return self.v

    def view(self):
        return self.v


def snapshot_of(L):
    """Copy one council row for the minute worker, before dispatch."""
    i = int(L.i)
    if i < 0 or not L.col:
        return {}, {}
    arrays = getattr(L, "bid", None), getattr(L, "ask", None), getattr(L, "oi", None)
    # LiveDay uses bounded float32 matrices. Convert one row at a time to
    # Python floats, preserving the scalar midpoint's double arithmetic.
    if not all(type(x) is np.ndarray and x.ndim == 2 and x.dtype.kind == "f"
               and x.dtype.itemsize in (4, 8) and x.shape[1] <= max(96, 2 * len(L.col)) for x in arrays):
        return quotes_of(L), oi_of(L)
    bids, asks, oi = (x[i].tolist() for x in arrays)
    quotes, interest = {}, {}
    for key, c in L.col.items():
        if type(c) is not int or type(key) is not tuple or len(key) != 2 or type(key[0]) is not int:
            return quotes_of(L), oi_of(L)
        b, a, o = bids[c], asks[c], oi[c]
        if b > 0 and a >= b:
            quotes[key] = 0.5 * (b + a)
        if o > 0:
            interest[key] = o
    return quotes, interest


def quotes_of(L, i=None):
    """mid of every option column of the council's shared day at second i (default: its last written second)."""
    i = int(L.i if i is None else i)
    out = {}
    if i < 0:
        return out
    for (k, rr), c in L.col.items():
        b, a = float(L.bid[i, c]), float(L.ask[i, c])
        if b > 0 and a >= b:
            out[(int(k), rr)] = 0.5 * (b + a)
    return out


def oi_of(L, i=None):
    """the feed's own open interest of every option column at second i (nan and zero-before-first-packet left out)."""
    i = int(L.i if i is None else i)
    oi = getattr(L, "oi", None)
    out = {}
    if i < 0 or oi is None:
        return out
    for (k, rr), c in L.col.items():
        o = float(oi[i, c])
        if o > 0:
            out[(int(k), rr)] = o
    return out


def book_path(learn_dir):
    return os.path.join(learn_dir, BOOK_FILE)
