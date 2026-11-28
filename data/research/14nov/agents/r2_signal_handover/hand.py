"""r2_signal_handover: a one-position account in which entry families HAND the position to each other.

Round 1's crowd-out: with one all-in position, a 45-60 minute fade blocks the champion's trend trades and a champion
hold blocks the fades. Here an opposite signal from another family may close the open trade and take the new one in
the same second (sold at the bid of row s+1, bought at the ask of row s+1, s = the new signal's decision second):

  A  trend (champion) open, an opposite FADE fires    -> the fade is the trend trade's take-profit and the fade's entry
  B  fade open, an opposite fresh CHAMPION signal     -> closes a flat or losing fade (bid / entry - 1 <= B_th at row s)
                                                         and enters the trend
  C  fade open, an opposite fade of another family    -> optional, same flat-or-losing test
  S  momentum scalp open, its own (or any) opposite fade -> always hands over (the two-leg version)

Pricing and exits are arena's exactly: arena.pick_strike, arena._price (real IV where the minute history exists,
the model option on normal days without it), fastlab.exit_ladder with each family's own exits; a handed-over trade is
the same ladder with its clock cut at the handover second (so every exit rule before it is unchanged). Every decision
reads rows <= s only: the signals (each family's own causal generator) and the open trade's bid at row s.

Baselines on the SAME signals: arena.pool (champion first on a tie, first come first served, no pause), the
event-driven first-come account (rules all 'never'), and the champion-priority pool (the champion's own trades are
never blocked; a fade is sold the second a champion trade fills, as r2_harness_fix's pool_priority)."""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
from apex import fastlab as FL
import fam as FAM

N = FL.N
HALF = arena.HALF
KEYS = ("sl", "trail", "hold", "floor", "ptrail", "tp", "dt", "cool")
HERE = os.path.dirname(os.path.abspath(__file__))
THEME = "r2_signal_handover"
AG = r"D:\ApexOptions\data\research\14nov\agents"
SRC = {
    "champ": r"D:\ApexOptions\data\research\14nov\work\gen_champion.py",
    "calm": AG + r"\regime\gen_hmm_fadecalm.py",
    "orb": AG + r"\opening\gen_orb_late.py",
    "xfade": AG + r"\squeeze\gen_xfade.py",
    "f3tp": AG + r"\exits_fade\gen_fade3_tp20.py",
}
KIND = {"champ": "trend", "calm": "fade", "orb": "fade", "xfade": "fade", "f3tp": "fade",
        "dxscalp": "scalp", "dxleg2": "fade", "dxfade0": "fade", "xfscalp": "scalp", "xfleg2": "fade"}
PRIO = {"champ": 0, "calm": 1, "orb": 2, "xfade": 3, "f3tp": 4, "xfscalp": 5, "xfleg2": 6, "dxscalp": 7, "dxleg2": 8, "dxfade0": 9}
XF_EX = {"sl": 0.10, "trail": 25.0, "hold": 1200}          # gen_xfade.py's own exits
NO = 999.0
_G = {}


def gens():
    if not _G:
        for k, p in SRC.items():
            _G[k] = arena.load_gen(p)
    return _G


def norm_sigs(L):
    out = []
    for s in L or []:
        ex = dict(s[3]) if len(s) > 3 and s[3] else {}
        out.append((int(s[0]), s[1], s[2], ex))
    return out


def two_leg(base, H1, scalp_name, leg_name, fade_ex):
    """base = [(i, break_side)] -> momentum scalp WITH the break at i (hold H1 s, 15 % stop, no trail / floor)
    and the fade leg AGAINST it at decision second i + H1 (fade_ex exits)."""
    sc, lg = [], []
    for i, side in base:
        opp = "PE" if side == "CE" else "CE"
        sc.append((int(i), side, scalp_name, {"hold": int(H1), "trail": NO, "floor": None}))
        if i + H1 < N - 60:
            lg.append((int(i + H1), opp, leg_name, dict(fade_ex)))
    return sc, lg


def family_signals(ctx, H1s=(300, 120)):
    """every family's signals for the session: {name: [(i, side, tag, exits)]}."""
    G = gens(); D, X = ctx["D"], ctx["X"]
    S = {}
    for k, g in G.items():
        try:
            S[k] = norm_sigs(g(ctx))
        except Exception as e:
            print("GEN FAIL", k, ctx["day"], type(e).__name__, e, flush=True)
            S[k] = []
    if not D["dte0"]:
        dx = [(i, side) for (i, side, _) in FAM.sig_dayx(D, X)]           # exits_trend's day high / low break
        xb = [(i, "PE" if side == "CE" else "CE") for (i, side, _, _) in S["xfade"]]   # xfade's break side
        for H1 in H1s:
            S[f"dxscalp{H1}"], S[f"dxleg2{H1}"] = two_leg(dx, H1, f"dxscalp{H1}", f"dxleg2{H1}", XF_EX)
            S[f"xfscalp{H1}"], S[f"xfleg2{H1}"] = two_leg(xb, H1, f"xfscalp{H1}", f"xfleg2{H1}", None or {})
            # the xfade leg keeps each event's own exits
            S[f"xfleg2{H1}"] = [(i + H1, side, f"xfleg2{H1}", dict(ex)) for (i, side, _, ex) in S["xfade"] if i + H1 < N - 60]
        S["dxfade0"] = [(int(i), "PE" if side == "CE" else "CE", "dxfade0", dict(XF_EX)) for i, side in dx]
    return S


def kind_of(f):
    for k in sorted(KIND, key=len, reverse=True):
        if f.startswith(k):
            return KIND[k]
    raise KeyError(f)


def prio_of(f):
    for k in sorted(PRIO, key=len, reverse=True):
        if f.startswith(k):
            return PRIO[k]
    return 99


def _exkey(ex):
    return tuple(sorted((k, str(v)) for k, v in ex.items()))


class Pricer:
    """arena.run_day's pricing for one session, every contract priced once."""

    def __init__(self, ctx):
        self.ctx = ctx; self.D = D = ctx["D"]; self.day = ctx["day"]
        self.mode = "realiv" if arena.has_wx(self.day) else ("model" if not D["dte0"] else None)
        self.base = arena.EXP if D["dte0"] else arena.NORM
        self.cc = {}; self.memo = {}

    def P(self, ex):
        P = dict(self.base, **{k: v for k, v in ex.items() if k in KEYS})
        P["dt"] = max(float(P.get("dt", self.base["dt"])), 0.52)
        return P

    def contract(self, i, side, P):
        K = arena.pick_strike(self.D, i, side, P["dt"])
        if K is None:
            return None
        key = (K, side)
        if key not in self.cc:
            px, how = arena._price(self.D, K, side, self.mode)
            if px is None:
                self.cc[key] = None
            else:
                o = np.full((N, 1, 2, 2), np.nan, np.float32)
                c = 0 if side == "CE" else 1
                o[:, 0, c, 0] = px * (1 - HALF); o[:, 0, c, 1] = px * (1 + HALF)
                Dm = FL.Day(dict(self.D)); Dm["opt"] = o; Dm["K"] = np.array([K])
                self.cc[key] = (Dm, how)
        return self.cc[key]

    def trade(self, i, side, ex, cut=None):
        """the arena trade of signal (i, side, ex); cut = the decision second at which it is sold if still open."""
        key = (i, side, _exkey(ex), cut)
        if key not in self.memo:
            P = self.P(ex)
            if cut is not None:
                P["hold"] = int(min(int(P["hold"]), cut - (i + 1)))
            t = None
            got = self.contract(i, side, P)
            if got is not None and P["hold"] >= 1:
                Dm, how = got
                ext = FAM.stall(*ex["stall"]) if ex.get("stall") else None
                t = FL.exit_ladder(Dm, i, side, 0, P, ext)
                if t is not None:
                    t.update(day=self.day, dte=self.D["dte"], price=how, minute=i // 60, i_sig=i)
            self.memo[key] = t
        t = self.memo[key]
        return dict(t) if t else None

    def ret_now(self, pos, row):
        """the open trade's bid at row (known at row) over its entry, minus 1."""
        P = self.P(pos["ex"])
        Dm, _ = self.contract(pos["i"], pos["side"], P)
        c = 0 if pos["side"] == "CE" else 1
        b = Dm["opt"][pos["t"]["i_in"]:row + 1, 0, c, 0].astype(float)
        w = np.flatnonzero(np.isfinite(b))
        if not len(w):
            return 0.0
        return float(b[w[-1]]) / pos["t"]["e"] - 1.0


def isolated(pr, sigs):
    """arena.run_day: one family alone, its own cooldown."""
    out = []; free = pr.base["t0"]
    for (i, side, tag, ex) in sorted(sigs, key=lambda x: x[0]):
        if i < free or i < pr.base["t0"] or i > pr.base["t1"] or side not in ("CE", "PE"):
            continue
        t = pr.trade(i, side, ex)
        if t is None:
            continue
        t["tag"] = tag
        out.append(t)
        free = t["i_out"] + int(pr.P(ex).get("cool", 60))
    return out


def _decide(R, pos, kn, side, ret):
    pk = pos["k"]
    if side == pos["side"]:
        return "hand" if (R.get("B_same") and pk == "fade" and kn == "trend") else None
    if pk == "trend" and kn == "fade":
        A = R.get("A", "never")
        if A == "always":
            return "hand"
        if A == "profit":
            return "hand" if ret > R.get("A_th", 0.0) else None
        if A == "exit":
            return "exit"
        if A == "loss":
            return "hand" if ret <= R.get("A_th", 0.0) else None
        return None
    if pk == "scalp" and kn == "fade":
        return "hand" if R.get("S", "always") == "always" else None
    if pk == "fade" and kn == "trend":
        B = R.get("B", "never")
        if B == "always":
            return "hand"
        if B == "flat":
            return "hand" if ret <= R.get("B_th", 0.02) else None
        return None
    if pk == "fade" and kn == "fade":
        C = R.get("C", "never")
        if C == "flat":
            return "hand" if ret <= R.get("C_th", 0.02) else None
        if C == "always":
            return "hand"
    return None


def account(pr, S, R):
    """the one-position handover account on families S = {name: [(i, side, tag, ex)]} under rules R."""
    base = pr.base
    ev = []
    for f, L in S.items():
        for (i, side, tag, ex) in L:
            ev.append((int(i), prio_of(f), f, side, tag, ex))
    ev.sort(key=lambda x: (x[0], x[1]))
    out = []; pos = None; nxt = {}
    for (i, _, f, side, tag, ex) in ev:
        if i < base["t0"] or i > base["t1"] or side not in ("CE", "PE"):
            continue
        if pos is not None and i >= pos["t"]["i_out"]:
            out.append(pos["t"]); pos = None
        if i < nxt.get(f, -1):
            continue
        if pos is None:
            t = pr.trade(i, side, ex)
            if t is None:
                continue
            t.update(tag=tag, fam=f, via="flat")
            pos = dict(t=t, f=f, k=kind_of(f), side=side, i=i, ex=ex, tag=tag)
            nxt[f] = t["i_out"] + int(pr.P(ex).get("cool", 60))
            continue
        if f == pos["f"]:
            continue
        if i < pos["t"]["i_in"] + 1:                      # cannot sell before one second in the trade
            continue
        act = _decide(R, pos, kind_of(f), side, pr.ret_now(pos, i))
        if not act:
            continue
        tn = None
        if act == "hand":
            tn = pr.trade(i, side, ex)
            if tn is None:
                continue
        tc = pr.trade(pos["i"], pos["side"], pos["ex"], cut=i)
        if tc is None:
            continue
        if tc["i_out"] == i + 1:
            tc["why"] = "HAND_" + kind_of(f).upper()
        tc.update(tag=pos["tag"], fam=pos["f"], via=pos["t"].get("via", "flat"),
                  nat_ret=pos["t"]["ret"], nat_why=pos["t"]["why"], nat_i_out=pos["t"]["i_out"], by=f)
        out.append(tc)
        nxt[pos["f"]] = tc["i_out"] + int(pr.P(pos["ex"]).get("cool", 60))
        pos = None
        if tn is not None:
            tn.update(tag=tag, fam=f, via="hand")
            pos = dict(t=tn, f=f, k=kind_of(f), side=side, i=i, ex=ex, tag=tag)
            nxt[f] = tn["i_out"] + int(pr.P(ex).get("cool", 60))
    if pos is not None:
        out.append(pos["t"])
    return out


def as_signals(trades, S):
    """an account's trades as arena signals (forced clock for handed-over trades, cooldown -1 so the next trade of the
    account may start the second this one is sold): arena.run_day then reproduces the account exactly."""
    exs = {}
    for f, L in S.items():
        for (i, side, tag, ex) in L:
            exs[(f, i, side)] = ex
    out = []
    for t in sorted(trades, key=lambda t: t["i_in"]):
        i = int(t["i_sig"]); ex = dict(exs[(t["fam"], i, t["side"])])
        if str(t["why"]).startswith("HAND") or t.get("cut"):
            ex["hold"] = int(t["i_out"] - 1 - t["i_in"])
        ex["cool"] = -1
        out.append((i, t["side"], f"{t['fam']}:{t['tag']}", ex))
    return out


# ── scoring ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def day_lists(split):
    days = arena.sessions(split)
    out = {"normal": [], "expiry": []}
    for d in days:
        if d not in lab1s.meta():
            continue
        e = arena.is_expiry(d)
        if e and not arena.has_wx(d):
            continue
        if not (d in arena.REC or os.path.exists(arena._fut_path(d))):
            continue
        out["expiry" if e else "normal"].append(d)
    return out


def daily(T, days):
    if T is None or not len(T):
        return pd.Series(0.0, index=days)
    T = T[T.day.isin(days)]
    return T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(days).fillna(0.0)


def paired_t(a, b):
    d = (a - b).to_numpy()
    sd = d.std(ddof=1)
    return round(float(d.mean() / (sd / np.sqrt(len(d)))), 2) if sd > 0 else float("nan")
