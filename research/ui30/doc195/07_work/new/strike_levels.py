"""27 Oct (owner: "are you keeping a track of the supports and resistances of each strike price, which can help in
decision making when such resistances/supports are breached?").

Support and resistance of every option's OWN premium (not Nifty's): per contract key, from fresh prints at 1 Hz:
  day high / day low        the premium's extremes so far today
  range so far high / low   the premium's range while 09:15-09:30 is still running: it moves with every new extreme
  OR high / OR low          the same range once it is complete (from 09:30)
  swing highs / lows        1-minute pivots: a bar whose high (low) beats the two bars on each side
  prior high / low / close  yesterday's values for the same contract (data/learning/strike_levels.json)

A BREAK is the premium going 1 % beyond a level that has stood for at least 5 minutes (the day high / low that had stood
that long, also when the premium slides through it; the opening range and yesterday's levels have no age rule).
25 Dec (docs/195 section 5.1):
  one price is ONE event for each side a day, with one `id` and all its `names` (`label` is the first of them); it can
  break again (id ...|2) only when the premium has turned at that price again since
  `made` is when the price was printed, `known` when it could first be used (a swing two bars later, the opening range
  at 09:30); `was` is its first role, `kind` its role when it broke
  while the opening range is running nothing can break it: a jump of more than 1 % past it is ev "range grows"
Breaks of near-ATM strikes go to the tape paper/strikes_<day>.jsonl; what became of each within 5 minutes (came back
through the level, stayed beyond, not seen) to breaks_after_<day>.jsonl; the trade records carry the levels at entry
(sr_in) and the breaks of the held contract during the trade (sr_breaks).
Three yardsticks, three names: LISTED (0.1 % away, view), BROKEN (1 %, here), and the screen's own zones, not here.

EVIDENCE ONLY: nothing here gates or exits a trade. On the six days 19-27 Oct (recorded premiums, near-ATM) a premium that
broke its day low fell a further 4.5 % over 10 min (6 of 6 days). It has NOT held: on the 40 sessions 28 Oct to 24 Dec it
fell 1.2 % (25 of 40 days), a random near-ATM premium 0.4 %, and one that had fallen as fast away from its low 1.0 %.
Breaks of the day high: +1 %, up on 19 days, down on 20. Of 22,127 breaks in those sessions (one a minute for each contract
and side) 84 % came back to the level within 5 minutes, half of them within 20 s; an ordinary price after the same move:
82 %. Used directly as a stop in October's replay, a support stop LOST against a plain -10 % premium stop (pullback entries
dip under a recent low before they work).
It earns a role in a decision only when it holds on new days.
"""
import json
import os

from .. import fsutil
from .. import config

BRK_PCT = 1.0          # a break is 1 % beyond the level
LEVEL_AGE_S = 300      # ... of a level that has stood this long; a break that lasts as long has stayed
PIV_N = 2              # a swing pivot beats this many 1-min bars on each side
KEEP_PIVOTS = 6
OR_END_HM = 9 * 60 + 30
GAP_S = 60             # no print of the contract for this long: nobody saw what happened in between
STATE_V = 1            # raise it when the fields of a contract's state change: load() refuses any other

#        extreme, set at, last one that stood, pivots, opening range, set at, names, first role
UPPER = ("hi", "hi_t", "hi_old", "piv_hi", "or_hi", "or_hi_t",
         "day high", "swing high", "OR high", "range so far high", "resistance")
LOWER = ("lo", "lo_t", "lo_old", "piv_lo", "or_lo", "or_lo_t",
         "day low", "swing low", "OR low", "range so far low", "support")
RUNNING = ("range so far high", "range so far low")
PRIOR = (("hi", "prior high", "resistance"), ("lo", "prior low", "support"), ("close", "prior close", None))


def path():
    return os.path.join(config.LEARN_DIR, "strike_levels.json")


def load_prior(day):
    """Yesterday's (hi, lo, close) per contract key, or {} — only a file from an EARLIER day counts."""
    try:
        d = json.load(open(path(), encoding="utf-8"))
        if d.get("day") and d["day"] < day:
            return d.get("levels") or {}
    except Exception:
        pass
    return {}


def _one(rows):
    """Several names of one price: (names, role of the oldest name, made, known). made None = on an earlier day."""
    was = min((r for r in rows if r[1]), key=lambda r: r[2], default=(None, None))[1]
    return list(dict.fromkeys(r[0] for r in rows)), was, int(min(r[2] for r in rows)) or None, int(min(r[3] for r in rows))


class StrikeLevels:
    def __init__(self, day, prior=None):
        self.day = day
        self.prior = prior or {}
        self.s = {}          # key -> state
        self.after = []      # what became of the followed breaks, until take_after()

    # ── updates ──────────────────────────────────────────────────────────
    def add(self, t, key, px, hm):
        """One fresh print (t epoch s, px premium, hm minutes since midnight IST). Returns a list of break events."""
        if not px or px <= 0:
            return []
        st = self.s.get(key)
        if st is None:
            st = self.s[key] = {"hi": px, "hi_t": t, "lo": px, "lo_t": t, "or_hi": None, "or_lo": None,
                                "bar": None, "bars": [], "piv_hi": [], "piv_lo": [], "done": {}, "last": px,
                                "t0": t, "last_t": t, "hi_old": None, "lo_old": None, "or_hi_t": None, "or_lo_t": None,
                                "or_end": None, "open": []}
        if hm >= OR_END_HM and st["or_end"] is None:
            st["or_end"] = t                                  # the opening range is complete, and known, from here
        if st["open"]:
            self._follow(st, t, px)
        ev = self._breaks(st, key, t, px) if px != st["last"] else []
        if px > st["hi"]:
            if t - st["hi_t"] >= LEVEL_AGE_S:
                st["hi_old"] = (st["hi"], st["hi_t"])
            st["hi"], st["hi_t"] = px, t
        if px < st["lo"]:
            if t - st["lo_t"] >= LEVEL_AGE_S:
                st["lo_old"] = (st["lo"], st["lo_t"])
            st["lo"], st["lo_t"] = px, t
        if hm < OR_END_HM:
            if st["or_hi"] is None or px > st["or_hi"]:
                st["or_hi"], st["or_hi_t"] = px, t
            if st["or_lo"] is None or px < st["or_lo"]:
                st["or_lo"], st["or_lo_t"] = px, t
        m = int(t // 60)
        b = st["bar"]
        if b is None or b[0] != m:
            if b is not None:
                st["bars"].append(b)
                del st["bars"][:-(2 * PIV_N + 1)]
                self._pivots(st, t)
            st["bar"] = [m, px, px, t, t]
        else:
            if px > b[1]:
                b[1], b[3] = px, t
            if px < b[2]:
                b[2], b[4] = px, t
        st["last"], st["last_t"] = px, t
        return ev

    def _pivots(self, st, t):
        bs = st["bars"]
        if len(bs) < 2 * PIV_N + 1:
            return
        c = bs[PIV_N]
        side = bs[:PIV_N] + bs[PIV_N + 1:]
        if all(c[1] > x[1] for x in side):                    # (price, bar end: its age counts from here, made, known)
            st["piv_hi"] = (st["piv_hi"] + [(round(c[1], 2), c[0] * 60 + 60, c[3], t)])[-KEEP_PIVOTS:]
        if all(c[2] < x[2] for x in side):
            st["piv_lo"] = (st["piv_lo"] + [(round(c[2], 2), c[0] * 60 + 60, c[4], t)])[-KEEP_PIVOTS:]

    def _levels(self, st, key, t=None, up=None):
        """[(level, name, first role, made, known)]: all of them, or with t and up only those old enough to be broken at
        t by a rise (up) or a fall. Yesterday's levels can be broken either way."""
        out = []
        for ext, ext_t, old, piv, rng, rng_t, day, swing, done, running, role in (
                (UPPER, LOWER) if up is None else (UPPER,) if up else (LOWER,)):
            stood = t is None or t - st[ext_t] >= LEVEL_AGE_S
            if stood:
                out.append((st[ext], day, role, st[ext_t], st[ext_t]))
            for lv, end, made, known in st[piv]:
                if t is None or t - end >= LEVEL_AGE_S:
                    out.append((lv, swing, role, made, known))
            if st[rng] is not None:
                e = st["or_end"]
                out.append((st[rng], done if e else running, role, st[rng_t], e or st[rng_t]))
            if not stood and st[old] is not None:             # it stood 5 minutes and is being passed right now, by a slide
                out.append((st[old][0], day, role, st[old][1], st[old][1]))
        pr = self.prior.get(key)
        if pr:
            out += [(float(pr[k]), name, role, 0, st["t0"]) for k, name, role in PRIOR if pr.get(k)]
        return out

    def _breaks(self, st, key, t, px):
        last, up, by = st["last"], px > st["last"], {}
        f = 1 + BRK_PCT / 100 if up else 1 - BRK_PCT / 100
        for lv, name, was, made, known in self._levels(st, key, t, up):
            if (last <= lv * f < px) if up else (last >= lv * f > px):
                by.setdefault(round(lv, 2), []).append((name, was, made, known))
        ev, d = [], "UP" if up else "DOWN"
        for p, rows in by.items():
            names, was, made, known = _one(rows)
            runs, eid = all(n in RUNNING for n in names), f"{key.split('|', 2)[-1]}|{p:.2f}|{d}"
            if runs:                                          # only the running range: it grew, nothing was broken
                eid += "|grows"
            else:
                b4 = st["done"].get((p, d))
                if b4:                                        # broken already: only if the premium turned there again since
                    rows = [r for r in rows if r[2] > b4[0]]
                    if not rows:
                        continue
                    made, known = _one(rows)[2:]
                    eid += f"|{b4[2] + 1}"
                st["done"][p, d] = [int(t), None, b4[2] + 1 if b4 else 1]
            e = {"t": t, "key": key, "dir": d, "level": p, "label": names[0],
                 "px": round(px, 2), "kind": "resistance" if up else "support",
                 "ev": "range grows" if runs else "break", "id": eid,
                 "names": names, "was": was, "made": made, "known": known}
            if t - st["last_t"] > GAP_S:
                e["gap_s"] = int(t - st["last_t"])            # it was already beyond when the premium was seen again
            ev.append(e)
        return ev

    # ── after a break ────────────────────────────────────────────────────
    def follow(self, e):
        """Watch a break that was written down. Its end is one row in take_after(); none = still open when the day ended."""
        if e["ev"] == "break":
            self.s[e["key"]]["open"].append([e["t"], e["dir"], e["level"], e["id"], e["px"]])

    def _follow(self, st, t, px):
        keep = []
        for w in st["open"]:
            t0, d, lv, eid, far = w
            up = d == "UP"
            back = px <= lv if up else px >= lv
            if not back:
                w[4] = max(far, px) if up else min(far, px)
            res = ("came back" if back else "not seen" if t - st["last_t"] > GAP_S
                   else "stayed beyond" if t - t0 >= LEVEL_AGE_S else None)
            if res is None:
                keep.append(w)
                continue
            st["done"][lv, d][1] = res
            role = None if res == "not seen" else "resistance" if up == back else "support"
            self.after.append({"t": t, "id": eid, "after": res, "s": int(t - t0), "px": round(px, 2),
                               "far_pct": round(100 * abs(w[4] / lv - 1), 2), "role": role})
        st["open"] = keep

    def take_after(self):
        out, self.after = self.after, []
        return out

    # ── views ────────────────────────────────────────────────────────────
    def view(self, key, px=None, t=None):
        """Resistances above and supports below the premium, nearest first, with the room in %. One entry per NAME, as
        always, so one price can stand here two or three times (rows() has one row per PRICE). or_so_far: "OR" here is
        the range so far, 09:30 has not come. Every order's photograph waits for this function: nothing else was touched."""
        st = self.s.get(key)
        if st is None:
            return {}
        px = px or st["last"]
        t = t if t is not None else (st["bar"][0] * 60 + 60 if st["bar"] else 0)
        lv = [(st["hi"], "day high"), (st["lo"], "day low")]
        lv += [(a[0], "swing high") for a in st["piv_hi"]] + [(a[0], "swing low") for a in st["piv_lo"]]
        if st["or_hi"] is not None:
            lv += [(st["or_hi"], "OR high"), (st["or_lo"], "OR low")]
        pr = self.prior.get(key) or {}
        lv += [(float(pr[k]), lab) for k, lab in (("hi", "prior high"), ("lo", "prior low"), ("close", "prior close"))
               if pr.get(k)]
        res = sorted({(round(a, 2), b) for a, b in lv if a > px * 1.001})
        sup = sorted({(round(a, 2), b) for a, b in lv if a < px * 0.999}, reverse=True)
        v = {"px": round(px, 2), "res": [list(x) for x in res[:4]], "sup": [list(x) for x in sup[:4]],
             "room_up_pct": round(100 * (res[0][0] / px - 1), 2) if res else None,
             "room_dn_pct": round(100 * (1 - sup[0][0] / px), 2) if sup else None}
        if st["or_end"] is None and st["or_hi"] is not None:
            v["or_so_far"] = True
        return v

    def rows(self, key, px=None, n=4):
        """The n nearest prices on each side, one row each: names, first role (was) and present role (now), when it was
        made and when it was known, and its last break if any: [side, when, what became of it]. For a screen or a study:
        nothing on a trade's path calls it."""
        st = self.s.get(key)
        if st is None:
            return []
        px, by = px or st["last"], {}
        for lv, *r in self._levels(st, key):
            by.setdefault(round(lv, 2), []).append(r)
        out = []
        for now, ps in (
                ("resistance", sorted(p for p in by if p > px * 1.001)),
                ("support", sorted((p for p in by if p < px * 0.999), reverse=True))):
            for p in ps[:n]:
                names, was, made, known = _one(by[p])
                row = {"p": p, "names": names, "was": was, "now": now, "made": made, "known": known}
                b = max(((v[0], d, v[1]) for d in ("UP", "DOWN") for v in [st["done"].get((p, d))] if v), default=None)
                if b:
                    row["broke"] = [b[1], b[0], b[2]]         # which way, when, and what became of it
                out.append(row)
        return out

    def dump(self):
        """For the engine's warm file: a restart inside the day must not forget the morning's highs and lows."""
        return {"day": self.day, "v": STATE_V, "s": self.s}

    def load(self, st):
        if st and st.get("day") == self.day and st.get("v") == STATE_V:
            self.s = st["s"]

    def dump_day(self):
        """End of day: hi / lo / close per contract, tomorrow's prior levels."""
        return {"day": self.day, "levels": {k: {"hi": round(s["hi"], 2), "lo": round(s["lo"], 2),
                                                "close": round(s["last"], 2)} for k, s in self.s.items()}}


def save_day(sl):
    if sl is None or not sl.s:
        return
    p = path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(sl.dump_day(), f)
    fsutil.replace(tmp, p)
