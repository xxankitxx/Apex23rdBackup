"""16 Dec 2026 (owner, 15 Dec: "Add conductor_summit as my live account. Move all the others to shadow accounts").

conductor_summit = the account's four books (ts_c20_9y the Leader, spot_orb45 the Opening range, apex_edge the
Pullback, noise_brk the Breakout) + spot_pb45 as a filler, under the account's own admission (conductor.regime_admit)
and then the rules below (docs/142, 145, 146). conductor_alpha is the first six rules alone (docs/142).

The rules are PURE: refuse(book, side, strike, now_s, closed, env, rules) reads only its arguments. The live engine
gives it a LiveEnv (this step's chain, the day's future tape, every book's closed trades); the research check gives it
an env built from a recorded day (research/summit16dec/parity.py), so one piece of code decides in both places.

A rule whose reading is missing (no quote, no tape yet) does NOT refuse: it is skipped and named in the "missing"
list of the account's log row. That is what the study did (a trade with no volatility reading was not refused).

Evidence and limits (docs/145, 146): every rule was chosen in hindsight on the 36 taped days 21 Oct to 11 Dec 2026;
14 and 15 Dec are the only days they had not seen. Off: config.SUMMIT_FROM = "9999-12-31" (the account trades as
conductor_four again from the next start)."""
import collections
import json
import math
import time
import os

import numpy as np

from .. import config, fsutil

FROM = config.SUMMIT_FROM
LEAD, ORB, PULL, BRK, FILL = "ts_c20_9y", "spot_orb45", "apex_edge", "noise_brk", "spot_pb45"
BOOKS = (LEAD, ORB, PULL, BRK, FILL)
N = 6 * 3600 + 15 * 60 + 1            # one row a second, 09:15:00 .. 15:30:00 (apex/fastlab.py N)
YEAR_S = 365.0 * 86400.0
IST_S = 19800

# The "other books" of the two crowd rules: the 115 books whose trades the study counted (the 120 books of the 36
# taped days less the account's five). FROZEN: the lines below ("10 or more", "22 or more") are counts of these
# books' trades, so a book added to the system later must not change the reading.
CROWD_BOOKS = tuple("""
adv_expand c20_8x c20_9e c20_9h c20_9s c20_9t c20_9v c20_9x c20_9x_r002 c20_9x_r004 c20_9y ch_break edge_bracket_only
edge_breakout edge_gate_only edge_gate_trail fade20 fade3x fade60 fade60x fade_switch fade_switch_r002 fr_c20_9y
fx_c20_9y gap3_s0.4 gap3_s0.4_r002 gap3_s0.4_r003 gap5_s0.4 itm_vw lvl_trail lvl_trail_be lvl_trail_re lvl_trail_rx
lvl_trail_rx_be lvl_trail_rx_c10 lw_c20_9y m1.5_s0.4 m1.5_s0.4_r002 m1.5_s0.4_r003 m1.5_s0.5 m1.5_s0.6 m2.0_s0.4
m2.0_s0.5 m2.0_s0.5_bookexit m2.0_s0.5_d20 m2.0_s0.5_ivinterp m2.0_s0.5_novol m2.0_s0.5_trend m2.0_s0.5_tvfast
m2.0_s0.6 m2.5_s0.4 m2.5_s0.5 m2.5_s0.6 n01_absorb n01_ctl_flow n01_ctl_price n01_ctl_price_ind n01_release
n02_ctl_mr n02_relax n06_ctl_breadth n06_lead orbfade p02_clock p02_ctl_mom p02_top1 p05_adaptive pgb_c20_9y
pm_c20_9y rev_fbreak rx_c20_9y s01_ctl_cash s01_ctl_sfut s01_transmit s03_recruit spot_dc12_t12 spot_dc12_t12_1130
spot_dc12_t12_first spot_dc12_t12_first_r003 spot_dc12_t12_nolock spot_dc12_t12_r002 spot_dual spot_dual_lvl
spot_dual_rg spot_ft_prem10 spot_orb45_r002 spot_orb45_r003 spot_orb45_r005 spot_pb45_r002 sq_expand st15_c20_9y
straddle_spike t28_all t28_bidpile t28_cheap t28_cheapK t28_core t28_core_fill t28_d46 t28_d46_fill t28_dur20
t28_fill t28_fwd t28_gap t28_gap_ts t28_ivfall t28_mh15 t28_nohigh t28_req t28_st20 t28_ts t28_tt8 thr_hw thr_sis
tp_c20_9y""".split())

# rule names, in the order they are asked (the order changes only which reason is printed, never the yes/no)
ALPHA_RULES = ("filler", "rest_all", "rest_lead", "iv_line", "rest_any", "or_open")
SUMMIT_RULES = ALPHA_RULES + ("crowd_won", "crowd_lost", "quiet_start", "jump", "cheaper", "against", "late_put",
                              "high_call")
# 17 Dec evening (owner: "Make that conductor live which has the least number of loss trades and least number of losing
# days but maximum profits"; docs/147, research/rest17dec/pick.py, 150 accounts on 40 taped days): from
# config.SUMMIT_RULES_ON the LIVE account also has "rest_brk": the Breakout book gives the account no trade for 60
# minutes after the account lost in a Breakout trade; and its level-rejection check works for every book
# (config.SUMMIT_LEVEL_ALL_FROM; conductor._summit_admit). The volatility rule stays off (config.SUMMIT_RULES_OFF).
# "s17" = the live account exactly as it traded on 17 Dec, kept as the shadow conductor_s17, so the two changes are
# measured on live days. Resting every book, and stand-ins, did worse and are not built.
ADDED_RULES = ("rest_brk",)             # rules that join the live account on a date (config.SUMMIT_RULES_ON)
EXIT_RULES = {"summit": ("late_take",), "alpha": (), "s17": ("late_take",)}
POLICIES = {"summit": SUMMIT_RULES, "alpha": ALPHA_RULES, "s17": SUMMIT_RULES}
LIVE_LIKE = ("summit", "s17")       # both follow the owner's rule switch (SUMMIT_RULES_OFF)
NAMES = {"summit": "CONDUCTOR_SUMMIT", "alpha": "conductor_alpha", "s17": "conductor_s17 (shadow: the live account as it traded on 17 Dec)"}


def rules_for(policy, day):
    """the rules in force for an account on a session day: the policy's list, less the rules the owner has switched
    off for the live summit account from their day (config.SUMMIT_RULES_OFF). alpha is a record and keeps its six."""
    rules = POLICIES[policy]
    if policy not in LIVE_LIKE:
        return rules
    if policy == "summit":
        on = getattr(config, "SUMMIT_RULES_ON", None) or {}
        rules = rules + tuple(r for r in ADDED_RULES if r in on and str(day) >= str(on[r]))
    off = getattr(config, "SUMMIT_RULES_OFF", None) or {}
    return tuple(r for r in rules if not (r in off and str(day) >= str(off[r])))


def exit_rules_for(policy, day):
    """17 Dec: the account's own exit rules in force on a day. The switch used to act on entry rules only, so
    "late_take" in config.SUMMIT_RULES_OFF did nothing and nothing said so."""
    rules = EXIT_RULES.get(policy, ())
    if policy not in LIVE_LIKE:
        return rules
    off = getattr(config, "SUMMIT_RULES_OFF", None) or {}
    return tuple(r for r in rules if not (r in off and str(day) >= str(off[r])))


def unknown_off():
    """names in config.SUMMIT_RULES_OFF that are no rule of the summit account (a typing slip switches nothing off)."""
    off = getattr(config, "SUMMIT_RULES_OFF", None) or {}
    return sorted(r for r in off if r not in SUMMIT_RULES + ADDED_RULES + EXIT_RULES["summit"])

P = {
    "filler_min": 60.0,        # the filler trades only this long after a losing Leader trade, on that side
    "rest_all_min": 30.0,      # one family lost twice running: every book rests
    "rest_lead_min": 60.0,     # the Leader rests on the side it lost
    "iv_line": 15.0,           # the Leader is refused when its option's volatility (per cent) is under this
    "rest_any_min": 45.0,      # the Leader rests on a side any book of the account lost on
    "rest_brk_min": 60.0,      # live from config.SUMMIT_RULES_ON: the Breakout book rests after its own loss for the account, either side
    "crowd_won_min": 60.0, "crowd_won_n": 10, "crowd_won_share": 2.0 / 3.0,
    "crowd_lost_min": 15.0, "crowd_lost_n": 22,
    "quiet_from_h": 9.75, "quiet_share": 0.5, "quiet_first_s": 1800, "quiet_days": 5,
    "jump_pts": 9.0, "jump_short_pts": 27.0, "jump_s": 60, "window_s": 900,
    "against_pts": 25.0,
    "late_put_h": 14.0,
    "high_call_pos": 0.9,
    "take_from_h": 14.0, "take_after_s": 300.0, "take_pct": 3.0,
}
TAPE_FILE = "tape.npz"
HOLE_MIN_S = 30            # an engine outage longer than this, filled flat after a restart, is a hole in the tape
HOLE_DAY_MAX_S = 300       # a day with more outage than this does not count towards the quiet-start average
FUT_MAX_AGE_S = 5.0                # a future quote older than this is not fed to the tape (the study's tape: 5 s)
OPEN_GRACE_S = 120                # the tape knows the day's open only if its first price came by 09:17
FULL_DAY_I = 6 * 3600            # a day's range is used by the quiet-start rule only if its tape reached 15:15


def fam(b):
    """the book's family, as the study grouped them (research/safe15dec/lab.py fam)."""
    b = str(b or "")
    if "c20_9" in b:
        return "Leader"
    if b == "apex_edge" or b.startswith("edge_"):
        return "Pullback"
    if b.startswith("spot_orb"):
        return "Opening range"
    if b.startswith("fade") or b.startswith("orbfade"):
        return "Fade"
    if b.startswith(("p02_", "p05_")):
        return "Forecast"
    if b.startswith("t28_"):
        return "t28"
    if "_ctl" in b:
        return "Control"
    return b


def loss(x):
    return (x.get("pnl_rs") or 0) <= 0


def tod_s(t):
    """seconds since midnight IST of an epoch second."""
    return (float(t) + IST_S) % 86400.0


def open_epoch(day):
    """epoch second of 09:15:00 IST on a session day 'YYYY-MM-DD'."""
    y, m, d = (int(x) for x in str(day)[:10].split("-"))
    days = (_dt(y, m, d) - _dt(1970, 1, 1)).days
    return days * 86400 + 9 * 3600 + 15 * 60 - IST_S


def expiry_epoch(expiry):
    """epoch second of 15:30:00 IST on the contract's expiry day (the study's clock: apex/fastlab._expiry_s)."""
    y, m, d = (int(x) for x in str(expiry)[:10].split("-"))
    return (_dt(y, m, d) - _dt(1970, 1, 1)).days * 86400 + 15 * 3600 + 30 * 60 - IST_S


def _dt(y, m, d):
    import datetime
    return datetime.date(y, m, d)


# ── the day's future tape ────────────────────────────────────────────────────────────────────────────────────────────
class Tape:
    """The future's mid price, one value a second from 09:15:00, forward-filled as it arrives. Seconds before the
    first price read as the first price; a second with no price reads as the last one before it."""

    def __init__(self, day):
        self.day = str(day)
        self.t_open = open_epoch(day)
        self.ff = np.full(N, np.nan)
        self.k = -1                    # the last second that has a value
        self.first = None              # the first second that had a price
        # 16 Dec (review): after a restart the seconds the engine was down are filled with the last saved price, so a
        # rule that looks back across them would read a move that did not happen (or miss one that did). Those seconds
        # are kept here as holes: a rule whose look-back touches one is skipped and says so, as for any missing reading.
        self.holes = []                # [first second, last second] of each outage filled flat
        self.carried_seconds, self.last_carry, self.carry_cause = 0, None, None
        self._resumed = False          # set by load(): the next price closes the outage

    def add(self, now_s, mid):
        """one price at an epoch second. Out-of-hours seconds, older seconds and bad prices are ignored."""
        try:
            mid = float(mid)
            i = math.floor(float(now_s) - self.t_open)      # floor: 09:14:59.6 is before the open, not second 0
        except (TypeError, ValueError):
            return False
        if not (math.isfinite(mid) and mid > 0) or i < 0 or i >= N or i < self.k:
            return False
        if self.k < 0:
            self.ff[:i] = mid
            self.first = i
        elif i > self.k + 1:
            # Evidence only. Do not change hole thresholds or any rule input.
            self.carried_seconds += i - self.k - 1
            self.last_carry = (self.k + 1, i - 1)
            self.carry_cause = "restart" if self._resumed else "within_session"
            if self._resumed and i - self.k - 1 > HOLE_MIN_S:
                self.holes.append([int(self.k + 1), int(i - 1)])
            self.ff[self.k + 1:i] = self.ff[self.k]
        self._resumed = False
        self.ff[i] = mid
        self.k = i
        return True

    def known(self, now_s, back_s):
        """Policy check for restart holes. Carried seconds can still appear within the window."""
        i = self.idx(now_s)
        lo = i - int(back_s)
        if self.first is not None and self.first > OPEN_GRACE_S and lo < self.first:
            return False                                # 17 Dec: a tape that began late has no real price before its
        return not any(a <= i and b >= lo for a, b in self.holes)   # first one (those seconds are filled with it)

    def whole(self):
        """True when the tape has no outage at all (the day's high and low so far are known)."""
        return not self.holes

    def hole_s(self):
        return int(sum(b - a + 1 for a, b in self.holes))

    def snapshot(self):
        """a copy for the saving thread: the engine goes on adding to this one."""
        t = Tape.__new__(Tape)
        t.day, t.t_open, t.k, t.first = self.day, self.t_open, self.k, self.first
        t.ff = self.ff.copy()
        t.holes, t._resumed = [list(h) for h in self.holes], False
        t.carried_seconds, t.last_carry = self.carried_seconds, self.last_carry
        t.carry_cause = self.carry_cause
        return t

    @classmethod
    def from_array(cls, day, raw):
        """a tape from a recorded day's one-a-second array (NaN where there was no fresh quote)."""
        t = cls(day)
        a = np.asarray(raw, float)
        for i in np.flatnonzero(np.isfinite(a) & (a > 0)):
            if i < N:
                t.add(t.t_open + int(i), a[i])
        return t

    def idx(self, now_s):
        return int(min(max(float(now_s) - self.t_open, 0), N - 1))

    def _i(self, now_s):
        return min(self.idx(now_s), self.k)

    def ok(self):
        return self.k >= 0

    def from_open(self):
        """True when the tape began with the session (a price within OPEN_GRACE_S of 09:15): only then are the day's
        open and the day's range so far known. An engine started late, with no saved tape, does not know them."""
        return self.first is not None and self.first <= OPEN_GRACE_S

    def at(self, now_s, back_s=0):
        """the price `back_s` seconds before now (never a later one)."""
        return float(self.ff[min(max(self.idx(now_s) - int(back_s), 0), self.k)])

    def vs_open(self, now_s):
        return float(self.ff[self._i(now_s)] - self.ff[0])

    def window(self, now_s, back_s):
        """(high, low) of the last back_s seconds up to now."""
        i = self.idx(now_s)
        w = self.ff[min(max(i - int(back_s), 0), self.k):self._i(now_s) + 1]
        return float(w.max()), float(w.min())

    def day_pos(self, now_s):
        """where the price sits in the day's range so far: 0 = at the low, 1 = at the high."""
        w = self.ff[:self._i(now_s) + 1]
        h, lo = float(w.max()), float(w.min())
        return (float(w[-1]) - lo) / max(h - lo, 1e-9)

    def first_range(self, secs):
        """high minus low of the day's first `secs` seconds, or None when no price arrived in them."""
        if self.first is None or self.first >= secs:
            return None
        w = self.ff[:min(int(secs), self.k + 1)]
        return float(w.max() - w.min())

    def day_range(self):
        if self.k < 0:
            return None
        w = self.ff[:self.k + 1]
        return float(w.max() - w.min())

    # ── keeping it across a restart, and the day ranges the quiet-start rule reads ──
    def save(self, folder):
        """today's tape and today's line of ranges.json, each by an atomic swap. Never raises."""
        if self.k < 0:
            return False
        try:
            os.makedirs(folder, exist_ok=True)
            tmp = os.path.join(folder, "tape.tmp.npz")          # ONE file, today's: no pile of old tapes
            np.savez(tmp, ff=self.ff[:self.k + 1], first=np.array(self.first if self.first is not None else -1),
                     day=np.array(self.day), holes=np.array(self.holes, dtype=np.int64).reshape(-1, 2))
            ok = fsutil.replace(tmp, os.path.join(folder, TAPE_FILE), fsutil.SNAPSHOT_BUDGET_S, must=False)
            rows = read_ranges(folder, strict=True)
            if rows is None:                                # the file is there but could not be read just now (a lock):
                return False                                # never write back a file without the earlier days
            self.saved_prior = tuple(_prior_values(rows, self.day))
            rows[self.day] = {"range": self.day_range(), "first30": self.first_range(P["quiet_first_s"]), "upto": int(self.k),
                              "from_open": self.from_open(), "hole_s": self.hole_s()}
            tmp = os.path.join(folder, "ranges.tmp.json")
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(rows, fh, indent=0, sort_keys=True)
            return bool(fsutil.replace(tmp, os.path.join(folder, "ranges.json"), fsutil.SNAPSHOT_BUDGET_S, must=False) and ok)
        except Exception:                                   # noqa: BLE001  a file problem never stops the engine
            return False

    def load(self, folder):
        """today's saved tape, after a restart. True when one was read."""
        p = os.path.join(folder, TAPE_FILE)
        self.load_error = None                              # why a file that IS there could not be read (a lock, damage)
        try:
            if not os.path.exists(p):
                return False
            with np.load(p) as z:
                if str(z["day"]) != self.day:                   # yesterday's file is not today's tape
                    return False
                ff, first = np.asarray(z["ff"], float), int(z["first"])
                holes = [[int(a), int(b)] for a, b in np.asarray(z["holes"]).reshape(-1, 2)] if "holes" in z.files else []
            ff = np.asarray(ff, float)
            if not (0 < len(ff) <= N and np.isfinite(ff).all() and 0 <= first < len(ff)):
                return False
            self.ff[:len(ff)] = ff
            self.k, self.first = len(ff) - 1, first
            self.holes, self._resumed = holes, True
            return True
        except Exception as e:                              # noqa: BLE001
            self.load_error = f"{type(e).__name__}: {e}"
            return False


def read_ranges(folder, strict=False):
    """{day: {range, first30, upto, from_open}}. strict (the writer): None when the file exists but cannot be read
    or is damaged, so that a locked read never ends in the earlier days being written away."""
    p = os.path.join(folder, "ranges.json")
    for attempt in (0, 1, 2):                           # the file is swapped by the saving thread every two minutes:
        try:                                            # a read that lands on the swap is tried again, 20 ms later
            with open(p, encoding="utf-8") as fh:
                rows = json.load(fh)
            return rows if isinstance(rows, dict) else (None if strict else {})
        except FileNotFoundError:
            return {}
        except (OSError, ValueError):
            if attempt < 2:
                time.sleep(0.02)
    return None if strict else {}


def prev_ranges(folder, day, n=None):
    """the full-day range of the last n session days before `day` whose tape ran from the open to 15:15, oldest first."""
    return _prior_values(read_ranges(folder), day, n)


def _prior_values(rows, day, n=None):
    n = int(P["quiet_days"] if n is None else n)
    out = []
    for d, r in sorted(rows.items()):
        try:
            if (d < str(day) and r.get("from_open") is True and int(r.get("upto") or 0) >= FULL_DAY_I and float(r["range"]) > 0
                    and int(r.get("hole_s") or 0) <= HOLE_DAY_MAX_S):
                out.append(float(r["range"]))
        except (TypeError, ValueError, KeyError, AttributeError):
            continue
    return out[-n:]


def folder():
    """where the tape and the day ranges live. APEX_SUMMIT_DIR: a replay (which never writes them) can be pointed at
    a folder that holds the earlier days' ranges."""
    return os.environ.get("APEX_SUMMIT_DIR") or os.path.join(config.DATA_DIR, "summit")


# ── the option's volatility, as the study read it ────────────────────────────────────────────────────────────────────
def _ncdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _b76(F, K, T, s, call):
    sq = s * math.sqrt(T)
    d1 = (math.log(F / K) + 0.5 * sq * sq) / sq
    c = F * _ncdf(d1) - K * _ncdf(d1 - sq)
    return c if call else c - F + K


def iv_pct(F, K, T, px, call):
    """Black-76 implied volatility in per cent (apex/fastlab.iv_of, one option), or None when the price is at or
    under its intrinsic value or a number is missing."""
    try:
        F, K, T, px = float(F), float(K), float(T), float(px)
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(F) and math.isfinite(px) and F > 0 and K > 0 and T > 0):
        return None
    if not px > (max(F - K, 0.0) if call else max(K - F, 0.0)) + 1e-6:
        return None
    lo, hi = 0.01, 6.0
    for _ in range(42):
        mid = 0.5 * (lo + hi)
        if _b76(F, K, T, mid, call) < px:
            lo = mid
        else:
            hi = mid
    return 100.0 * 0.5 * (lo + hi)


def parity_forward(pairs):
    """the forward from call and put mids: the median of strike + call - put over the strikes within 150 points of
    its rough value (apex/fastlab._build). pairs: [(strike, call mid, put mid)]. None when there is no pair."""
    syn = np.array([k + c - p for k, c, p in pairs], float)
    ks = np.array([k for k, _, _ in pairs], float)
    ok = np.isfinite(syn)
    if not ok.any():
        return None
    rough = float(np.median(syn[ok]))
    near = ok & (np.abs(ks - rough) <= 150.0)
    return float(np.median(syn[near])) if near.any() else None


# ── the rules ────────────────────────────────────────────────────────────────────────────────────────────────────────
def refuse(book, side, strike, now_s, closed, env, rules=SUMMIT_RULES, facts=None):
    """None when the account may take this signal, else the refusal text.
    book: the signalling book. side: "CE" or "PE". strike: the option's strike. now_s: the signal's epoch second.
    closed: the account's own finished trades today, oldest first (src, rr, strike, t_out, entry, exit, pnl_rs).
    env: tape (a Tape or None), iv() -> per cent or None, price() -> the option's price now or None,
         crowd(side, since_s, until_s) -> [won?] for the other books' trades on that side that finished in the window,
         prev_ranges() -> the last days' ranges.
    facts: a dict that receives the readings used and the names of rules skipped for want of a reading."""
    facts = {} if facts is None else facts
    miss = facts.setdefault("missing", [])
    now = float(now_s)
    f = fam(book)
    tape = getattr(env, "tape", None)
    if tape is not None and not tape.ok():
        tape = None
    if tape is not None and getattr(tape, "carried_seconds", 0):
        facts["carried_seconds_since_start"] = tape.carried_seconds
        facts["last_carry"] = tape.last_carry
        facts["last_carry_cause"] = tape.carry_cause
    sgn = 1.0 if side == "CE" else -1.0
    within = lambda x, mins: float(x["t_out"]) <= now < float(x["t_out"]) + 60.0 * mins
    for r in rules:
        if r == "filler":
            if book == FILL and not any(loss(x) and fam(x.get("src")) == "Leader" and x.get("rr") == side
                                        and within(x, P["filler_min"]) for x in closed):
                return "summit: the filler trades only within 60 min after a losing Leader trade on that side"
        elif r == "rest_all":
            if len(closed) >= 2 and loss(closed[-1]) and loss(closed[-2]) \
                    and fam(closed[-1].get("src")) == fam(closed[-2].get("src")) \
                    and now < float(closed[-1]["t_out"]) + 60.0 * P["rest_all_min"]:
                return f"summit: {fam(closed[-1].get('src'))} lost twice running, every book rests 30 min"
        elif r == "rest_lead":
            if f == "Leader" and any(loss(x) and fam(x.get("src")) == "Leader" and x.get("rr") == side
                                     and within(x, P["rest_lead_min"]) for x in closed):
                return f"summit: the Leader rests 60 min on the side it lost ({side})"
        elif r == "iv_line":
            if book == LEAD:
                iv = env.iv()
                facts["iv"] = None if iv is None else round(iv, 3)
                if iv is None or not math.isfinite(iv):
                    miss.append(r)
                elif iv < P["iv_line"]:
                    return f"summit: the Leader's option volatility {iv:.2f} is under {P['iv_line']:.1f}"
        elif r == "rest_brk":
            if book == BRK and any(loss(x) and x.get("src") == BRK and within(x, P["rest_brk_min"]) for x in closed):
                return "summit: the Breakout book rests 60 min after its own loss"
        elif r == "rest_any":
            if f == "Leader" and any(loss(x) and x.get("rr") == side and within(x, P["rest_any_min"]) for x in closed):
                return f"summit: the Leader rests 45 min after any book's loss on that side ({side})"
        elif r == "or_open":
            if book == ORB:
                if tape is None or not tape.from_open():
                    miss.append(r)
                else:
                    d = tape.vs_open(now)
                    facts["vs_open"] = round(d, 2)
                    if (d < 0 and side == "CE") or (d > 0 and side == "PE"):
                        return f"summit: Opening range {side} against the day's open ({d:+.1f} points)"
        elif r == "crowd_won":
            if f == "Leader" or book == BRK:
                w = env.crowd(side, now - 60.0 * P["crowd_won_min"], now)
                n, won = len(w), sum(1 for x in w if x)
                facts["crowd_60"] = [won, n]
                if n >= P["crowd_won_n"] and won / n >= P["crowd_won_share"]:
                    return f"summit: other books' {side} trades of the last hour already won ({won} of {n})"
        elif r == "crowd_lost":
            if book == PULL:
                w = env.crowd(side, now - 60.0 * P["crowd_lost_min"], now)
                lost = sum(1 for x in w if not x)
                facts["crowd_15_lost"] = lost
                if lost >= P["crowd_lost_n"]:
                    return f"summit: {lost} other books' {side} trades lost in the last 15 min"
        elif r == "quiet_start":
            if book == BRK and tod_s(now) >= P["quiet_from_h"] * 3600.0:
                prev = list(env.prev_ranges() or [])
                first = (tape.first_range(P["quiet_first_s"]) if (tape is not None and tape.from_open()
                         and tape.known(tape.t_open + P["quiet_first_s"], P["quiet_first_s"])) else None)
                facts["first30"], facts["prev_days"] = (None if first is None else round(first, 2)), len(prev)
                if not prev or first is None:
                    miss.append(r)
                elif first < P["quiet_share"] * (sum(prev) / len(prev)):
                    return (f"summit: quiet start, the first 30 min moved {first:.0f} points, under half the "
                            f"{len(prev)}-day average day range {sum(prev) / len(prev):.0f}")
        elif r == "jump":
            if book == BRK:
                if tape is None or not tape.known(now, P["window_s"]):
                    miss.append(r)
                else:
                    a = tape.at(now)
                    h, lo = tape.window(now, P["window_s"])
                    jump = sgn * (a - tape.at(now, P["jump_s"]))
                    short = (h - a) if sgn > 0 else (a - lo)
                    facts["jump"], facts["short"] = round(jump, 2), round(short, 2)
                    if jump >= P["jump_pts"] and short >= P["jump_short_pts"]:
                        return (f"summit: Breakout on a {jump:.0f}-point one-minute jump still {short:.0f} points "
                                f"short of its 15-min extreme")
        elif r == "cheaper":
            if book == BRK:
                same = [x for x in closed if x.get("rr") == side and _same_strike(x, strike)]
                if same:
                    px = env.price()
                    facts["price"], facts["last_sale"] = px, same[-1].get("exit")
                    if px is None:
                        miss.append(r)
                    elif float(px) < float(same[-1]["exit"]):
                        return (f"summit: Breakout back into a contract at {float(px):.2f}, under the "
                                f"{float(same[-1]['exit']):.2f} the account last sold it at")
        elif r == "against":
            if book == PULL:
                if tape is None or not tape.known(now, P["window_s"]):
                    miss.append(r)
                else:
                    mv = sgn * (tape.at(now) - tape.at(now, P["window_s"]))
                    facts["move_15"] = round(mv, 2)
                    if mv < -P["against_pts"]:
                        return f"summit: Pullback {side} after a {-mv:.0f}-point move against it in 15 min"
        elif r == "late_put":
            if f == "Leader" and side == "PE" and tod_s(now) >= P["late_put_h"] * 3600.0:
                return "summit: the Leader takes no put from 14:00"
        elif r == "high_call":
            if f == "Leader" and side == "CE":
                # 17 Dec: this asked for a tape with no outage at all. A restart always leaves one (16 Dec: 97 s and
                # 32 s), so after any restart the rule was silently off for the rest of the day. The day's high and
                # low are trusted up to the same outage the quiet-start average accepts (HOLE_DAY_MAX_S).
                if tape is None or not tape.from_open() or tape.hole_s() > HOLE_DAY_MAX_S:
                    miss.append(r)
                else:
                    pos = tape.day_pos(now)
                    facts["day_pos"] = round(pos, 3)
                    if pos >= P["high_call_pos"]:
                        return f"summit: Leader call in the top tenth of the day's range ({pos:.2f})"
        else:
            raise ValueError(f"unknown summit rule {r!r}")
    return None


def _same_strike(x, strike):
    try:
        return float(x.get("strike")) == float(strike)
    except (TypeError, ValueError):
        return False


def take_now(t_in, entry, now_s, bid):
    """the 14:00 exit: a trade entered from 14:00 is sold, from minute 5, the first time the bid is 3 % or more over
    its entry price."""
    try:
        return (tod_s(t_in) >= P["take_from_h"] * 3600.0 and float(now_s) - float(t_in) >= P["take_after_s"]
                and float(bid) >= float(entry) * (1.0 + P["take_pct"] / 100.0))
    except (TypeError, ValueError):
        return False


# ── what the live engine hands the rules ─────────────────────────────────────────────────────────────────────────────
QUOTE_MAX_AGE_S = 30.0     # the study's grid: a quote older than 30 s is not a price


def _mid(o):
    try:
        b, a = float(o.get("bid") or 0.0), float(o.get("ask") or 0.0)
        age = o.get("age")
        if b > 0 and a >= b and age is not None and float(age) <= QUOTE_MAX_AGE_S:
            return 0.5 * (a + b)
    except (TypeError, ValueError, AttributeError):
        pass
    return None


def chain_iv(rows, key, now_s):
    """the volatility (per cent) of option `key` from this step's chain rows, or None. The forward is the chain's own
    call-put parity over the option's expiry; the clock runs to 15:30 of the expiry day."""
    by = {o.get("key"): o for o in rows or []}
    o = by.get(key)
    if o is None:
        return None
    px = _mid(o)
    if px is None:
        return None
    exp = o.get("expiry") or (str(key).split("|")[2] if len(str(key).split("|")) >= 5 else None)
    calls, puts = {}, {}
    for r in rows:
        if (r.get("expiry") or "") != (o.get("expiry") or "") or r.get("rr") not in ("CE", "PE"):
            continue
        m = _mid(r)
        if m is not None:
            (calls if r["rr"] == "CE" else puts)[float(r["strike"])] = m
    F = parity_forward([(k, c, puts[k]) for k, c in calls.items() if k in puts])
    if F is None:
        return None
    try:
        T = max(expiry_epoch(exp) - float(now_s), 60.0) / YEAR_S
        return iv_pct(F, float(o["strike"]), T, px, o.get("rr") == "CE")
    except (TypeError, ValueError):
        return None


class ChainHist:
    """The option quotes of the last few seconds, a copy every half second. The study read the Leader's volatility
    ONE SECOND BEFORE the signal (the signal second itself already holds the jump that made the signal); on the
    recorded days the reading at the signal second falls on the other side of the line for 2 of 228 signals."""
    EVERY_S, KEEP, LAG_S, MAX_OLD_S = 0.5, 8, 1.0, 10.0

    def __init__(self):
        self.snaps = collections.deque(maxlen=self.KEEP)

    def add(self, now_s, rows):
        if rows and (not self.snaps or now_s - self.snaps[-1][0] >= self.EVERY_S or now_s < self.snaps[-1][0]):
            if self.snaps and now_s < self.snaps[-1][0]:
                self.snaps.clear()                          # the clock went back (a replay restarted): start again
            self.snaps.append((float(now_s), [{"key": o.get("key"), "strike": o.get("strike"), "rr": o.get("rr"),
                                               "expiry": o.get("expiry"), "bid": o.get("bid"), "ask": o.get("ask"),
                                               "age": o.get("age")} for o in rows]))

    def before(self, now_s):
        """(t, rows) of the newest copy at least LAG_S old and at most MAX_OLD_S old, or None."""
        for t, rows in reversed(self.snaps):
            if t <= now_s - self.LAG_S:
                return (t, rows) if now_s - t <= self.MAX_OLD_S else None
        return None


class LiveEnv:
    """the rules' readings on one engine step, for one signal."""

    def __init__(self, ctx, books, key, day, tape=None, folder_=None):
        self.ctx, self.books, self.key, self.day = ctx or {}, books or {}, key, day
        self.tape = tape if tape is not None else self.ctx.get("summit_tape")
        self.folder = folder_ or folder()

    def iv(self):
        """the volatility one second before the signal, as the study read it; with no such copy (the engine has just
        started) or no quote in it, the reading of this step. self.iv_src says which."""
        now, h, self.iv_src = self.ctx.get("now_s"), self.ctx.get("summit_chain"), "now"
        snap = h.before(now) if (h is not None and now is not None) else None
        if snap is not None:
            v = chain_iv(snap[1], self.key, snap[0])
            if v is not None:
                self.iv_src = "1s before"
                return v
        return chain_iv(self.ctx.get("options"), self.key, now)

    def price(self):
        o = (self.ctx.get("by_key") or {}).get(self.key) or {}
        try:
            if o.get("ltp") and o.get("age") is not None and float(o["age"]) <= QUOTE_MAX_AGE_S:
                return float(o["ltp"])
        except (TypeError, ValueError):
            pass
        return _mid(o)

    def crowd(self, side, since_s, until_s):
        return crowd_of({n: getattr(self.books.get(n), "trades", None) for n in CROWD_BOOKS}, side, since_s, until_s)

    def prev_ranges(self):
        """The engine snapshots a tuple per step, including an empty history.
        Standalone callers without a shared tape retain the old lazy read and retry."""
        ctx = getattr(self, "ctx", None) or {}
        if "summit_prior" in ctx:
            return ctx["summit_prior"]
        got = getattr(self, "_prev_ranges", None)
        if not got:
            got = prev_ranges(self.folder, self.day)
            if got:
                self._prev_ranges = got
        return got


def crowd_of(trades_by_book, side, since_s, until_s):
    """[won?] for every finished trade of the crowd books on `side` whose exit fell in [since_s, until_s]."""
    out = []
    for n in CROWD_BOOKS:
        for x in reversed(trades_by_book.get(n) or []):
            try:
                t_out = x.get("t_out")
                if t_out is None or x.get("exit") is None or x.get("adjustment"):
                    continue
                t_out = float(t_out)
                if since_s <= t_out <= until_s and x.get("rr") == side:
                    out.append(float(x["exit"]) > float(x["entry"]))
            except (TypeError, ValueError, AttributeError):
                continue
    return out


# ── the same readings from a recorded day (the research grid, apex/fastlab) ──────────────────────────────────────────
_GRID, _IVS, _TAPES = {}, {}, {}


def _grid(day):
    if day not in _GRID:
        from .. import fastlab
        _GRID[day] = fastlab.load_day(day)
    return _GRID[day]


def offline_tape(day):
    if day not in _TAPES:
        D = _grid(day)
        _TAPES[day] = Tape.from_array(day, D["fmid"]) if D is not None else None
    return _TAPES[day]


def _ffill(a):
    ok = np.isfinite(a) & (a > 0)
    idx = np.where(ok, np.arange(len(a)), 0)
    np.maximum.accumulate(idx, out=idx)
    b = a[idx].copy()
    b[:int(np.argmax(ok))] = np.nan
    if not ok.any():
        b[:] = np.nan
    return b


def offline_iv(day, strike, rr, trig):
    """the study's reading (research/greeks15dec/feat.py): the option's volatility, per cent, one second before the
    signal, from quotes and forward carried forward. None when the day, the strike or the reading is missing."""
    D = _grid(day)
    if D is None:
        return None
    k = (day, float(strike), rr)
    if k not in _IVS:
        from .. import fastlab
        Ks = D["K"].astype(float)
        j = int(np.argmin(np.abs(Ks - float(strike))))
        out = None
        if abs(Ks[j] - float(strike)) <= 0.5:
            c = 0 if rr == "CE" else 1
            mid = 0.5 * (_ffill(D["opt"][:, j, c, 0].astype(float)) + _ffill(D["opt"][:, j, c, 1].astype(float)))
            with np.errstate(all="ignore"):
                out = (_ffill(fastlab.iv_of(_ffill(D["fwd"].astype(float)), Ks[j], D["T"], mid, c == 0)), mid)
        _IVS[k] = out
    S = _IVS[k]
    if S is None:
        return None
    i = int(round(float(trig) - D["t_open"])) - 1
    if i < 5 or i >= N or not np.isfinite(S[0][i]) or not np.isfinite(S[1][i]):
        return None
    return 100.0 * float(S[0][i])


class OfflineEnv:
    """the rules' readings for one signal of a recorded day. trades_by_book: {book: [its paper trades of the day]}."""

    def __init__(self, day, trade, trades_by_book, folder_=None):
        self.day, self.t, self.tb = day, trade, trades_by_book or {}
        self.tape = offline_tape(day)
        self.folder = folder_ or folder()

    def iv(self):
        t = self.t
        return offline_iv(self.day, t.get("strike"), t.get("rr"), t.get("trigger_t") or t.get("t_in"))

    def price(self):
        return self.t.get("entry")

    def crowd(self, side, since_s, until_s):
        return crowd_of(self.tb, side, since_s, until_s)

    def prev_ranges(self):
        return prev_ranges(self.folder, self.day)


def describe(policy, day=None):
    """lines for the day's first log."""
    rules = POLICIES[policy] if day is None else rules_for(policy, day)
    exits = EXIT_RULES[policy] if day is None else exit_rules_for(policy, day)
    out = [f"{NAMES.get(policy, policy)}: Leader {LEAD}, {ORB}, {PULL}, {BRK} and the "
           f"filler {FILL}, under the account's own admission and {len(rules)} entry rules"
           + (" and the 14:00 exit" if exits else "") + " (docs/142, 145, 146). Chosen in hindsight on 36 taped days."]
    out.append("summit rules: " + ", ".join(rules + exits))
    new = [r for r in rules if r not in POLICIES[policy]]
    if new:
        out.append("SUMMIT: added by the owner (config.SUMMIT_RULES_ON): " + ", ".join(new))
    if policy == "summit" and day is not None and str(day) >= str(getattr(config, "SUMMIT_LEVEL_ALL_FROM", "9999-12-31")):
        out.append("SUMMIT: the level-rejection check works for every book but the Leader (config.SUMMIT_LEVEL_ALL_FROM)")
    gone = [r for r in POLICIES[policy] + EXIT_RULES[policy] if r not in rules + exits]
    if gone:
        out.append("SUMMIT: switched OFF by the owner (config.SUMMIT_RULES_OFF): " + ", ".join(gone))
    if policy == "summit" and unknown_off():
        out.append("SUMMIT WARNING: config.SUMMIT_RULES_OFF names no rule of the account and switches NOTHING off: "
                   + ", ".join(unknown_off()))
    return out
