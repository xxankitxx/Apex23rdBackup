"""5 Dec (owner: "apply AVWAP concepts from a considerable high and a considerable low to improve the chances of
taking a better trade"; "losers drastically reduced").

AVWAP = the volume-weighted average price of the Nifty future since an anchor bar. Four anchors, one-minute bars,
bars BEFORE the entry minute only:
    day high     the bar of the session's high so far          day low      the bar of the session's low so far
    5-day high   the bar of the highest high of the last 5 sessions and today so far      5-day low  likewise
The usual reading: price above the AVWAP from the HIGH = the sellers from the top are losing (strong);
price below the AVWAP from the LOW = the buyers from the bottom are losing (weak).

RULES, WRITTEN BEFORE ANY RESULT. For a trade's side (call = up, put = down), at its entry:
    WITH      price is on the trade's side of BOTH AVWAPs (call: above both; put: below both)
    AGAINST   price is on the wrong side of both
    BETWEEN   anything else
  day:take-with        take the trade only when WITH on the day anchors
  day:refuse-against   refuse it only when AGAINST on the day anchors
  5d:take-with / 5d:refuse-against      the same on the 5-day anchors
  both:take-with       WITH on the day anchors and on the 5-day anchors
  near-support         a call within 20 points above the AVWAP from the low, a put within 20 points below the AVWAP
                       from the high (the pullback to the anchored average), day anchors; and the same on 5-day anchors
Two sets of trades, never used to choose these rules:
    A  the account as it stands (4 books, same-side rule) on the recorded days, AVWAP from the taped future
    B  the leader's pattern on four years of one-minute bars (h1/composite "pattern alone", model option), found on
       the days before 2025 and judged on 2025-26
A rule counts only if it cuts the share of losing trades AND keeps the money per day, in both halves of both sets.

    py -3.13 research/tapes3dec/avwap.py <noise_brk fastlab pkl>"""
import os, pickle, sys
ROOT = r"D:\ApexOptions"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "research", "winners")); sys.path.insert(0, os.path.join(ROOT, "data", "research", "14nov", "work"))
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
OUT = os.path.join(ROOT, "research", "tapes3dec", "out")
NEAR = 20.0
LOOK = 5


class Tape:
    """sessions in order: (day, h, l, c, v) one-minute arrays. avwaps(day, b) reads bars before minute b only."""
    def __init__(self, sessions):
        self.S = sessions
        self.ix = {s[0]: k for k, s in enumerate(sessions)}

    def avwaps(self, day, b):
        k = self.ix.get(day)
        if k is None or b < 2:
            return None
        hs, ls, tp, vs, off = [], [], [], [], 0
        for s in self.S[max(0, k - LOOK):k + 1]:
            n = b if s[0] == day else len(s[1])
            if s[0] == day:
                off = sum(len(x) for x in hs)
            hs.append(s[1][:n]); ls.append(s[2][:n]); tp.append(((s[1] + s[2] + s[3]) / 3.0)[:n]); vs.append(s[4][:n])
        h, l, p, v = (np.concatenate(x) for x in (hs, ls, tp, vs))
        v = np.where(np.isfinite(v) & (v > 0) & np.isfinite(p), v, 0.0); p = np.nan_to_num(p)
        px = float(self.S[k][3][b - 1])
        if not np.isfinite(px):
            return None

        def av(a):
            w = v[a:].sum()
            return float((p[a:] * v[a:]).sum() / w) if w > 0 else None
        hd, ld = np.where(np.isfinite(h[off:]), h[off:], -np.inf), np.where(np.isfinite(l[off:]), l[off:], np.inf)
        hh, ll = np.where(np.isfinite(h), h, -np.inf), np.where(np.isfinite(l), l, np.inf)
        return dict(px=px, dh=av(off + int(np.argmax(hd))), dl=av(off + int(np.argmin(ld))), sh=av(int(np.argmax(hh))), sl=av(int(np.argmin(ll))))


def state(a, side, hi, lo):
    if a is None or a[hi] is None or a[lo] is None:
        return None
    d = 1 if side == "CE" else -1
    x, y = d * (a["px"] - a[hi]), d * (a["px"] - a[lo])
    return "WITH" if x > 0 and y > 0 else "AGAINST" if x < 0 and y < 0 else "BETWEEN"


def near(a, side, hi, lo):
    if a is None:
        return None
    ref = a[lo] if side == "CE" else a[hi]
    if ref is None:
        return None
    g = (a["px"] - ref) * (1 if side == "CE" else -1)
    return 0 <= g <= NEAR


def tag(T, tape):
    rows = []
    for t in T:
        a = tape.avwaps(t["day"], int(t["b"]))
        rows.append(dict(t, day_state=state(a, t["side"], "dh", "dl"), sw_state=state(a, t["side"], "sh", "sl"),
                         near_d=near(a, t["side"], "dh", "dl"), near_s=near(a, t["side"], "sh", "sl"),
                         gap_s=None if a is None or a["sl" if t["side"] == "CE" else "sh"] is None else (a["px"] - a["sl" if t["side"] == "CE" else "sh"]) * (1 if t["side"] == "CE" else -1),
                         gap_d=None if a is None or a["dl" if t["side"] == "CE" else "dh"] is None else (a["px"] - a["dl" if t["side"] == "CE" else "dh"]) * (1 if t["side"] == "CE" else -1)))
    return pd.DataFrame(rows)


RULES = [("all trades (today)", lambda x: x.ret == x.ret),
         ("day: take only WITH", lambda x: x.day_state == "WITH"), ("day: refuse AGAINST", lambda x: x.day_state != "AGAINST"),
         ("5-day: take only WITH", lambda x: x.sw_state == "WITH"), ("5-day: refuse AGAINST", lambda x: x.sw_state != "AGAINST"),
         ("both: take only WITH", lambda x: (x.day_state == "WITH") & (x.sw_state == "WITH")),
         ("near support, day", lambda x: x.near_d == True), ("near support, 5-day", lambda x: x.near_s == True),   # noqa: E712
         ("-- only the AGAINST trades, day", lambda x: x.day_state == "AGAINST"), ("-- only the BETWEEN trades, day", lambda x: x.day_state == "BETWEEN"),
         ("-- only the AGAINST trades, 5-day", lambda x: x.sw_state == "AGAINST"), ("-- only the BETWEEN trades, 5-day", lambda x: x.sw_state == "BETWEEN")]


def table(X, split, title):
    days = sorted(X.day.unique()); A = set(d for d in days if d < split); nd = len(days)
    L = [title, f"{'rule':34s} {'trades':>6s} {'losing':>6s} {'lost':>5s} {'per trade':>9s} {'day sum':>9s} {'1st half':>9s} {'2nd half':>9s} {'lost 1st':>8s} {'lost 2nd':>8s} {'a day':>6s}"]
    for name, f in RULES:
        x = X[f(X)]
        if not len(x):
            L.append(f"{name:34s} {0:6d}"); continue
        dp = x.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r / 100) - 1))
        a, b = x[x.day.isin(A)], x[~x.day.isin(A)]
        lost = lambda z: 100 * (z.ret <= 0).mean() if len(z) else float("nan")
        L.append(f"{name:34s} {len(x):6d} {int((x.ret <= 0).sum()):6d} {lost(x):4.0f}% {x.ret.mean():+8.2f}% {dp.sum():+9.1f} {dp[dp.index.isin(A)].sum():+9.1f} {dp[~dp.index.isin(A)].sum():+9.1f} "
                 f"{lost(a):7.0f}% {lost(b):7.0f}% {len(x) / nd:6.2f}")
    return L


def tape_set(pkl):
    from apex import fastlab as FL
    import system_report as SR
    from apex.engine import conductor as cond
    SR.LIVE_EXTRA = ("2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04")
    cond.REGIME_NOISE_FROM = cond.SAME_SIDE_FROM = "2026-10-01"
    days = SR.load(pickle.load(open(pkl, "rb")))
    S = []
    for d in FL.days():
        D = FL.load_day(d)
        f = D["fmid"].astype(float)[:22500].reshape(375, 60)
        cv = FL._ffill0(D["fvol"].astype(float))[:22500].reshape(375, 60)
        with np.errstate(all="ignore"):
            h, l = np.nanmax(f, 1), np.nanmin(f, 1)
        c = pd.DataFrame(f).ffill(axis=1).to_numpy()[:, -1]
        end = cv[:, -1]; v = np.diff(np.r_[cv[0, 0], end]); v = np.where(np.isfinite(v) & (v > 0), v, 0.0)
        S.append((d, h, l, c, v))
    tape = Tape(S)
    T = []
    for d, (_src, books) in days.items():
        if d not in tape.ix:
            continue
        t_open = float(FL.load_day(d)["t_open"])
        for t in SR.account(d, books, SR.FOUR)["trades"]:
            T.append(dict(day=d, b=int((float(t["trigger_t"]) - t_open) // 60), side=t["rr"], ret=100.0 * (float(t["exit"]) / float(t["entry"]) - 1.0), src=t["src"]))
    return tag(T, tape)


def year_set():
    import h4
    A = h4.load()
    tape = Tape([(D["day"], D["h"].astype(float), D["l"].astype(float), D["c"].astype(float), D["v"].astype(float)) for D in A])
    C = pd.read_parquet(os.path.join(ROOT, "data", "research", "14nov", "work", "h1", "composite.parquet"))
    C = C[(C["set"] == "pattern alone") & (C.day < "2026-10-19")].drop_duplicates(["day", "b_in", "side"])
    return tag([dict(day=r.day, b=int(r.b_in), side=r.side, ret=float(r.ret)) for r in C.itertuples()], tape)


if __name__ == "__main__":
    X = tape_set(sys.argv[1]); X.to_parquet(os.path.join(OUT, "avwap_tape.parquet"))
    ds = sorted(X.day.unique())
    L = table(X, ds[len(ds) // 2], f"A. THE ACCOUNT AS IT STANDS, {len(ds)} recorded days {ds[0]} to {ds[-1]} (in-sample for the system; halves by date)")
    Y = year_set(); Y.to_parquet(os.path.join(OUT, "avwap_year.parquet"))
    L += [""] + table(Y, "2025-01-01", f"B. THE LEADER'S PATTERN ON FOUR YEARS, {Y.day.nunique()} sessions {Y.day.min()} to {Y.day.max()} (model option; 1st half = before 2025, 2nd = 2025-26)")
    txt = "\n".join(L); print(txt)
    open(os.path.join(OUT, "avwap.txt"), "w", encoding="utf-8").write(txt + "\n")
