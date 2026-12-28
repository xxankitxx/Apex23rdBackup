"""10 Dec 2026 (owner: "whenever a trade is provided ... show me which book gave the trade and what all other books and
shadow books are also agreeing with the trade, which books are disagreeing and which books are silent ... show me how
the win probability is changing. This probability calculation should be different from the other[s]").

A book's VIEW at a moment: the side (CE / PE) of the position it holds, or of its last entry if that entry was made
within RECENT_S seconds. No such entry: the book is SILENT. Against a trade on side X another book AGREES (view X) or
DISAGREES (view the other side). Accounts that only copy books (names starting "conductor") and the control books are
not counted: they are not opinions of their own.

The chance: a COUNT, nothing fitted. Past trades of the account and of its books (data/paper/<day>.json, the live
paper days) are sorted by how many books agreed and disagreed at a set time after entry (HORIZONS); the chance shown
is the share of the trades in the same group that ended in profit, pulled towards the plain average while the group
is small (PRIOR_N). It is read again every few seconds while the trade is open, with the group of the time elapsed,
so it moves as books join or leave. This module decides nothing: it is a display.
"""
import glob
import json
import os
import time

RECENT_S = 600.0                    # an entry this recent is still the book's view after it has sold
HORIZONS = (0, 60, 180, 300, 600)   # seconds after entry at which the past trades were looked at
PRIOR_N = 20.0                      # weight of the plain average in a group's chance
SUBJECTS = ("conductor", "ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "c20_9y")
NOT_A_VOICE = ("futures_only", "random_entry", "premium_momentum", "RAW", "edge_clock", "summit_turn")
BUCKETS = ("against", "few", "some", "many", "most")
LABEL = {"against": "as many or more books against it as with it", "few": "1 to 9 more books with it than against",
         "some": "10 to 29 more books with it than against", "many": "30 to 44 more books with it than against",
         "most": "45 or more books with it than against"}


def is_voice(name):
    return not (name.startswith(("conductor", "trial_")) or name in NOT_A_VOICE or name.endswith("#cf"))


def bucket(a, d):
    n = a - d
    return "against" if n <= 0 else "few" if n <= 9 else "some" if n <= 29 else "many" if n <= 44 else "most"


def view_of(pos, trades, now_s):
    """(side, how) for one book: ("CE", "holding"), ("PE", "sold 3 min ago") or (None, None)."""
    if pos and pos.get("rr"):
        return pos["rr"], "holding"
    for t in reversed(trades or ()):
        ti = t.get("t_in")
        if ti is None or ti > now_s:
            continue
        if now_s - ti <= RECENT_S:
            return t.get("rr"), "sold"
        break
    return None, None


def _view_hist(trades, when):
    """the same view from a finished day's trade list, as it stood at `when`."""
    best = None
    for t in trades:
        ti, to = t.get("t_in"), t.get("t_out")
        if ti is None or ti > when:
            continue
        if to is None or to > when:
            return t.get("rr")
        if when - ti <= RECENT_S and (best is None or ti > best[0]):
            best = (ti, t.get("rr"))
    return best[1] if best else None


def history(paper_dir, before=None, only=None):
    """every subject trade of the saved days with the count of books agreeing / disagreeing at each horizon."""
    rows = []
    for f in sorted(glob.glob(os.path.join(paper_dir, "20??-??-??.json"))):
        day = os.path.basename(f)[:10]
        if (before and day >= before) or (only and day != only):
            continue
        try:
            with open(f, encoding="utf-8") as fh:
                J = json.load(fh)
        except (OSError, ValueError):
            continue
        books = {k: (v.get("trades") or []) for k, v in J.items() if isinstance(v, dict)}
        voices = {k: v for k, v in books.items() if is_voice(k)}
        if len(voices) < 60:                     # the early days had too few books for the count to mean the same
            continue
        seen = set()
        for s in SUBJECTS:
            for t in books.get(s) or ():
                if t.get("t_in") is None or t.get("t_out") is None or t.get("ret_pct") is None or not t.get("rr"):
                    continue
                key = (t.get("key"), round(t["t_in"]))
                if key in seen:
                    continue
                seen.add(key)
                src = t.get("src") or s
                at = {}
                for h in HORIZONS:
                    w = t["t_in"] + h + (2.0 if h == 0 else 0.0)
                    if h and w >= t["t_out"]:
                        continue
                    a = d = 0
                    for k, tr in voices.items():
                        if k in (s, src):
                            continue
                        v = _view_hist(tr, w)
                        if v == t["rr"]:
                            a += 1
                        elif v:
                            d += 1
                    at[h] = (a, d)
                rows.append({"day": day, "book": src, "rr": t["rr"], "win": int(t["ret_pct"] > 0), "ret": float(t["ret_pct"]), "at": at})
    return rows


def table(rows):
    """{"base": [n, won], "h": {horizon: {bucket: [n, won]}}, "days": n, "from": day, "to": day}"""
    out = {"base": [len(rows), sum(r["win"] for r in rows)], "h": {}, "days": len({r["day"] for r in rows}),
           "from": min((r["day"] for r in rows), default=None), "to": max((r["day"] for r in rows), default=None),
           "made": time.strftime("%Y-%m-%d %H:%M")}
    for h in HORIZONS:
        g = {}
        for r in rows:
            x = r["at"].get(h)
            if x is None:
                continue
            c = g.setdefault(bucket(*x), [0, 0])
            c[0] += 1
            c[1] += r["win"]
        out["h"][str(h)] = g
    return out


def chance(tbl, a, d, held_s):
    """the counted chance for a agreeing / d disagreeing books, held_s seconds into the trade; None without a table."""
    if not tbl or not (tbl.get("base") or [0])[0]:
        return None
    h = max((x for x in HORIZONS if x <= max(held_s, 0)), default=0)
    k = bucket(a, d)
    n, w = (tbl["h"].get(str(h)) or {}).get(k) or (0, 0)
    bn, bw = tbl["base"]
    base = bw / bn
    return {"p": round(100.0 * (w + PRIOR_N * base) / (n + PRIOR_N), 1), "n": n, "won": w, "lost": n - w, "group": LABEL[k],
            "after_s": h, "base": round(100.0 * base, 1), "base_n": bn}


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


# ── the saved count (data/learning/agree.json) ───────────────────────────────────────────────────────────────────────
def update(paper_dir, path, upto=None):
    """Add the saved days not yet counted (one 18 MB file is about a second) and rewrite the table. Run after the close
    (engine_main end of day) or by hand: py -3.13 -m apex.engine.agree. `upto`: count days <= this one only."""
    from .. import fsutil
    J = load(path) or {}
    days = J.get("days") or {}
    have = set(days)
    for f in sorted(glob.glob(os.path.join(paper_dir, "20??-??-??.json"))):
        day = os.path.basename(f)[:10]
        if day in have or (upto and day > upto):
            continue
        rows = _one_day(f, day)
        if rows is not None:
            days[day] = rows
    rows = [dict(day=d, book=r[0], rr=r[1], win=r[2], ret=r[3], at={int(k): tuple(v) for k, v in r[4].items()})
            for d, rs in days.items() for r in rs]
    out = {"days": days, "table": table(rows)}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(out, fh, separators=(",", ":"))
    fsutil.replace(tmp, path)
    return out


def _one_day(f, day):
    d = os.path.dirname(f)
    rows = [r for r in history(d, only=day)]
    return [[r["book"], r["rr"], r["win"], round(r["ret"], 3), {str(k): list(v) for k, v in r["at"].items()}] for r in rows]


# ── the live view ────────────────────────────────────────────────────────────────────────────────────────────────────
class Live:
    """What the dashboard shows beside the account's trade. step() is called every couple of seconds by the engine with
    its books; it reads them and returns the view (or None when nothing changed since the last call)."""

    def __init__(self, day, tbl, account_books=()):
        self.day, self.tbl, self.acct = str(day), tbl, tuple(account_books)
        self.key = None             # the trade being followed: (contract, t_in)
        self.path = []              # how the count and the chance moved during it
        self.first = None
        self.sig = None

    def _snap(self, books, account, rr, src, now_s):
        ag, dis, sil = [], [], []
        for name, b in books.items():
            if name == account or name == src or not is_voice(name):
                continue
            side, how = view_of(getattr(b, "pos", None), getattr(b, "trades", None), now_s)
            if side is None:
                sil.append(name)
                continue
            if how == "holding":
                p = b.pos
                txt = "holding %s %s since %s" % (int(p.get("strike") or 0), p.get("rr"), p.get("time_in") or "?")
            else:
                t = next((t for t in reversed(b.trades) if t.get("t_in") is not None and t["t_in"] <= now_s), {})
                txt = "bought %s %s at %s, sold %s (%+.1f %%)" % (int(t.get("strike") or 0), t.get("rr"), t.get("time_in") or "?",
                                                                 t.get("time_out") or "?", float(t.get("ret_pct") or 0.0))
            (ag if side == rr else dis).append({"book": name, "how": txt, "held": how == "holding", "acct": name in self.acct})
        key = lambda x: (not x["acct"], not x["held"], x["book"])   # noqa: E731
        return sorted(ag, key=key), sorted(dis, key=key), sorted(sil)

    def step(self, books, account, now_s, clock):
        ab = books.get(account)
        if ab is None:
            return None
        pos = getattr(ab, "pos", None)
        closed = None
        if pos is None:
            closed = next((t for t in reversed(getattr(ab, "trades", None) or ()) if t.get("t_out") is not None), None)
            if closed is None:
                v = {"ok": True, "day": self.day, "t": clock, "trade": None, "table": self._tbl_note()}
                sig = ("none",)
                if sig == self.sig:
                    return None
                self.sig = sig
                return v
        t = pos or closed
        key = (t.get("key"), t.get("t_in"))
        if key != self.key:
            self.key, self.path, self.first = key, [], None
        rr, src = t.get("rr"), t.get("src") or account
        tr = {"book": src, "key": t.get("key"), "t_in": t.get("t_in"),
              "rr": rr, "strike": int(t.get("strike") or 0), "time_in": t.get("time_in"), "entry": t.get("entry"),
              "why": t.get("why"), "open": pos is not None, "acct_book": src in self.acct}
        if closed is not None:
            tr.update(time_out=closed.get("time_out"), ret_pct=closed.get("ret_pct"), reason=closed.get("reason"),
                      net_rs=closed.get("net_rs"), true_fill=bool(closed.get("true_fill")))   # docs/184: display only
            v = {"ok": True, "day": self.day, "t": clock, "trade": tr, "first": self.first, "path": self.path,
                 "last": self.path[-1] if self.path else None, "table": self._tbl_note()}
            sig = ("closed", key)
            if sig == self.sig:
                return None
            self.sig = sig
            return v
        ag, dis, sil = self._snap(books, account, rr, src, now_s)
        held = max(0.0, now_s - float(t.get("t_in") or now_s))
        ch = chance(self.tbl, len(ag), len(dis), held)
        pt = {"t": clock, "a": len(ag), "d": len(dis), "s": len(sil), "p": ch["p"] if ch else None,
              "after_s": ch["after_s"] if ch else None}
        last = self.path[-1] if self.path else None
        if last is None or (last["a"], last["d"], last["p"]) != (pt["a"], pt["d"], pt["p"]):
            self.path.append(pt)
            del self.path[:-240]
        if self.first is None:
            self.first = dict(pt, chance=ch)
        sig = ("open", key, tuple((x["book"], x["held"]) for x in ag), tuple((x["book"], x["held"]) for x in dis), pt["p"])
        if sig == self.sig:
            return None
        self.sig = sig
        return {"ok": True, "day": self.day, "t": clock, "trade": tr, "agree": ag, "disagree": dis, "silent": sil,
                "chance": ch, "first": self.first, "path": self.path, "held_s": int(held), "table": self._tbl_note(),
                "recent_s": int(RECENT_S)}

    def _tbl_note(self):
        t = self.tbl
        if not t:
            return None
        return {"n": t["base"][0], "won": t["base"][1], "days": t.get("days"), "from": t.get("from"), "to": t.get("to")}


if __name__ == "__main__":
    from .. import config
    o = update(os.path.join(config.DATA_DIR, "paper"), os.path.join(config.LEARN_DIR, "agree.json"))
    print(json.dumps(o["table"], indent=1))
