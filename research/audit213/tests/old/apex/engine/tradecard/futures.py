# 13 Dec: the futures desk of the live trade panel, copied unchanged from research/oiregime13dec/futures/card.py (report 131,
# section 15). Display only. The counted record beside each reading is in records.json, recounted by the lead.
"""13 Dec: the futures / index-move desk's block of the live trade panel (brief: research/oiregime13dec/CARD.md).

What it shows for a trade: is the buy with or against what the forward has just done (30 minutes, 5 minutes), has
the forward already run far the trade's way (a buy that chases), and which side's open option contracts grew or
shrank while it moved (15 minutes).

NOT a decision input. Report 131: this money follows the index and no entry rule built from it removed losers
without removing winners. The block states the picture and prints the counted record of past trades in the same state.

Pure Python + numpy, no file reads, no look-ahead: only `view` (the money map view of the last closed minute),
`prev` ({5, 15, 30: {"F", "co", "po", ...}} the same minute that long ago) and `trade`.
Every cut point below was chosen on the DISCOVERY trades only (day <= 2026-11-20) and is frozen:
  30-minute move, in the trade's direction, points: -5 / +15 / +45   (about the quarters of the 125 discovery trades
      that had a reading: 30 / 31 / 32 / 32)
  5-minute move, in the trade's direction, points: -10 / +10         (53 / 39 / 64 of 156)
  open contracts within 400 points of the forward, 15 minutes: grew (>= 0) or shrank (< 0), each side
      (both grew 41, yours only 35, other only 53, both shrank 9, of 138)
"""
import numpy as np

DESK = "futures"
TITLE = "The move before the buy"

M30_AGAINST, M30_WITH, M30_FAR = -5.0, 15.0, 45.0
M5_AGAINST, M5_WITH = -10.0, 10.0

# the bins of each reading, in display order: (bin id, label on the panel). card_count.py reads this.
META = [
    {"id": "move30", "title": "Forward, last 30 minutes",
     "how": "The change of the forward (the index level the options are priced off) over the 30 minutes before the "
            "buy, counted as plus when it went the way the option needs (up for a call, down for a put).",
     "bins": [("against", "went against the trade (5 points or more)"),
              ("little", "moved little (between 5 against and 15 with)"),
              ("with", "went with the trade (15 to 45 points)"),
              ("far", "already ran far with the trade (more than 45 points)"),
              ("none", "no reading yet (first 30 minutes of the session)")]},
    {"id": "move5", "title": "Forward, last 5 minutes",
     "how": "The same count over the 5 minutes before the buy: plus when the forward went the way the option needs.",
     "bins": [("against", "pulling back against the trade (10 points or more)"),
              ("flat", "flat (inside 10 points either way)"),
              ("with", "pushing with the trade (10 points or more)"),
              ("none", "no reading yet")]},
    {"id": "oi15", "title": "Open contracts, last 15 minutes",
     "how": "Open option contracts within 400 points of the forward, now against 15 minutes ago, for the side "
            "bought (calls for a call, puts for a put) and for the other side: did each grow or shrink.",
     "bins": [("other_up", "other side grew, the side bought shrank"),
              ("both_up", "both sides grew"),
              ("own_up", "the side bought grew, other side shrank"),
              ("both_down", "both sides shrank"),
              ("none", "no reading yet (first 15 minutes of the session)")]},
]


def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if np.isfinite(x) else None


def _get(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def _prev(prev, h):
    if not isinstance(prev, dict):
        return None
    p = prev.get(h)
    if p is None:
        p = prev.get(str(h))
    return p if isinstance(p, dict) else None


def _side(trade):
    s = str((trade or {}).get("side") or "").upper() if isinstance(trade, dict) else ""
    return s if s in ("CE", "PE") else None


def _move(view, prev, trade, h):
    """(points the forward moved the trade's way over h minutes, raw change) or (None, None)."""
    s = _side(trade)
    f1, f0 = _num(_get(view, "F")), _num(_get(_prev(prev, h), "F"))
    if s is None or f1 is None or f0 is None:
        return None, None
    raw = f1 - f0
    return (raw if s == "CE" else -raw), raw


def _pts(x):
    return f"{abs(x):.0f} point" + ("" if round(abs(x)) == 1 else "s")


def _dirn(raw):
    return "rose" if raw > 0 else "fell"


def _r_move30(view, prev, trade):
    out = {"id": "move30", "title": "Forward, last 30 minutes", "bin": None, "value": "no reading yet",
           "says": "The session is not 30 minutes old on the money map yet, so there is no 30-minute move to show."}
    w, raw = _move(view, prev, trade, 30)
    if w is None:
        return out
    name = "call" if _side(trade) == "CE" else "put"
    moved = f"the forward {_dirn(raw)} {_pts(raw)}"
    if w <= M30_AGAINST:
        out.update(bin="against", value=f"{abs(w):.0f} pts against you",
                   says=f"Over the last 30 minutes {moved}, which is against this {name}: it is bought before any move its way.")
    elif w <= M30_WITH:
        out.update(bin="little", value=f"{w:+.0f} pts, little moved",
                   says=f"Over the last 30 minutes {moved}, which is little either way for this {name}.")
    elif w <= M30_FAR:
        out.update(bin="with", value=f"{w:.0f} pts your way",
                   says=f"Over the last 30 minutes {moved}, which is with this {name}: part of the move is already behind it.")
    else:
        out.update(bin="far", value=f"{w:.0f} pts your way already",
                   says=f"Over the last 30 minutes {moved}, all of it with this {name}: this buy comes after a long run, not before one.")
    return out


def _r_move5(view, prev, trade):
    out = {"id": "move5", "title": "Forward, last 5 minutes", "bin": None, "value": "no reading yet",
           "says": "There is no money map from 5 minutes ago yet, so the last push cannot be shown."}
    w, raw = _move(view, prev, trade, 5)
    if w is None:
        return out
    name = "call" if _side(trade) == "CE" else "put"
    if w <= M5_AGAINST:
        out.update(bin="against", value=f"{abs(w):.0f} pts against you",
                   says=f"In the last 5 minutes the forward {_dirn(raw)} {_pts(raw)} against this {name}: it is bought on a pullback.")
    elif w < M5_WITH:
        out.update(bin="flat", value=f"{w:+.0f} pts, flat",
                   says=f"In the last 5 minutes the forward has hardly moved ({raw:+.0f} points): this {name} is bought in a pause.")
    else:
        out.update(bin="with", value=f"{w:.0f} pts your way",
                   says=f"In the last 5 minutes the forward {_dirn(raw)} {_pts(raw)} with this {name}: it is bought into a push that is under way.")
    return out


def _r_oi15(view, prev, trade):
    out = {"id": "oi15", "title": "Open contracts, last 15 minutes", "bin": None, "value": "no reading yet",
           "says": "There is no money map from 15 minutes ago yet, so the change in open contracts cannot be shown."}
    s, p = _side(trade), _prev(prev, 15)
    if s is None or p is None:
        return out
    own, opp = ("call", "put") if s == "CE" else ("put", "call")
    now_own, now_opp = _num(_get(view, own, "near_oi")), _num(_get(view, opp, "near_oi"))
    was_own, was_opp = _num(p.get("co" if own == "call" else "po")), _num(p.get("po" if own == "call" else "co"))
    if None in (now_own, now_opp, was_own, was_opp) or was_own <= 0 or was_opp <= 0:
        return out
    a, b = 100.0 * (now_own - was_own) / was_own, 100.0 * (now_opp - was_opp) / was_opp
    w, raw = _move(view, prev, trade, 15)
    mv = f" while the forward {_dirn(raw)} {_pts(raw)}" if raw is not None and abs(raw) >= 1 else ""
    out["value"] = f"{own}s {a:+.1f} %, {opp}s {b:+.1f} %"
    head = f"In the last 15 minutes{mv}, open {own} contracts near the money "
    if a >= 0 and b >= 0:
        out.update(bin="both_up", says=head + f"grew {a:.1f} % and open {opp} contracts grew {b:.1f} %: new positions are going on on both sides.")
    elif a >= 0:
        out.update(bin="own_up", says=head + f"grew {a:.1f} % while open {opp} contracts shrank {abs(b):.1f} %: "
                                          f"the new positions are in {own}s, the side you are buying.")
    elif b >= 0:
        out.update(bin="other_up", says=head + f"shrank {abs(a):.1f} % while open {opp} contracts grew {b:.1f} %: "
                                            f"{own} positions are being closed and new ones are going on in {opp}s.")
    else:
        out.update(bin="both_down", says=head + f"shrank {abs(a):.1f} % and open {opp} contracts shrank {abs(b):.1f} %: positions are being closed on both sides.")
    return out


def readings(view, prev, trade):
    """view: money map view dict; prev: {5:..,15:..,30:..} or {}; trade: {"side","strike","entry","book"}.
    Returns a list of dicts, one per reading, in display order:
    {"id", "title", "bin" (None when it cannot be read), "value", "says"}. Never raises."""
    out = []
    for f, meta in ((_r_move30, META[0]), (_r_move5, META[1]), (_r_oi15, META[2])):
        try:
            out.append(f(view, prev, trade))
        except Exception:
            out.append({"id": meta["id"], "title": meta["title"], "bin": None, "value": "no reading yet",
                        "says": "This reading could not be worked out from the money map of this minute."})
    return out
