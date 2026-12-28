"""Task M: the pair's rules (apex_edge, spot_orb45) on earlier sessions. NOT an engine replay.

RULES FIXED BEFORE ANY RESULT WAS SEEN (23 Dec 2026, 18:55)
- Entries are decided by the live code itself: paper.evaluate_spot_breakout (which calls evaluate_pullback /
  evaluate_orb), paper.choose_contract, paper.buyer_edge_gate, with config.VARIANTS as they stand today,
  ImpulseWindow and DayState fed once a second. Entry price = the option price one second after the trigger.
- Exits: apex_edge +20 / -10 % of the entry price, 30 minutes, 15:00. spot_orb45: back through the other side of the
  opening range, first level >= 15 points ahead, premium -10 %, lock (+18 % arms, 10 % under the best), 15:00.
- Sources  hist : broker 1-second future minus its minute-by-minute gap to the index, held inside the real index
                  minute bar; real option minute bars (nearest expiry), joined second by second by the index's move.
           rec  : recorded days, the true per-second index and option last prices (tests the coding of the rules).
           deg  : recorded days squeezed into minute bars and rebuilt exactly as hist (tests what bars lose).
- Order inside a bar: "path" (the rebuilt seconds, which touch the bar's real high and low), "pess" (a minute whose low
  reaches the stop is a stop, even if the target was also reached), "opt" (target / level first).
- Costs: K's 0.07 % on the buy + 0.15 % on the sale, plus the account's own charges; "double" = twice all of it.
- The account: Rs 1,00,000 each day, all-in whole lots, one position, apex_edge first; a signal while busy is skipped.
py -3.13 sim.py hist|rec|deg [from] [to]   -> out/<source>.jsonl (one line a day, resumable)"""
import ctypes, glob, json, os, sqlite3, sys, time, datetime as dt
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
SCR = r"C:\Users\Ankit Madhogaria\AppData\Local\Temp\claude\s\656832260553\scratchpad\M\data"
os.makedirs(SCR, exist_ok=True)
os.environ["APEX_DATA"] = SCR; os.environ["APEX_PORT"] = "8996"
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
ROOT = r"D:\ApexOptions"; sys.path.insert(0, ROOT); sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from apex import config
from apex.engine import paper
from apex.engine.impulse import ImpulseWindow
from apex.engine.daystate import DayState
from apex.greeks import greeks, years_to_expiry
from apex.fastlab import iv_of
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
H1 = os.path.join(ROOT, "data", "research", "14nov", "work", "h1"); H1S = os.path.join(ROOT, "data", "research", "hist1s")
DB = "file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1"
N = 22501; NB = 375; END = 345 * 60; IST = config.IST
BOOKS = ("apex_edge", "spot_orb45")


def ff(a):
    ok = np.isfinite(a); ix = np.where(ok, np.arange(len(a)), 0); np.maximum.accumulate(ix, out=ix)
    r = a[ix].astype(float); r[~np.maximum.accumulate(ok)] = np.nan
    return r


def rebuild(o, h, l, c, S, dlt):
    """seconds of one contract from its minute bars + the index seconds S (n x 60 each)."""
    w = np.arange(60) / 59.0
    p = o[:, None] + (c - o)[:, None] * w
    p = p + dlt[:, None] * ((S - S[:, :1]) - (S[:, -1:] - S[:, :1]) * w)
    p = np.clip(p, l[:, None], h[:, None])
    r = np.arange(len(o)); ok = np.isfinite(p).all(1)
    q = np.where(np.isfinite(p), p, 0)
    ih, il = q.argmax(1), q.argmin(1)
    p[r[ok], ih[ok]] = h[ok]; p[r[ok], il[ok]] = l[ok]
    return p


class Sess:
    pass


def finish(s, day, exp, spot, bars, secs, prior):
    """bars: {(K, rr): (o,h,l,c) minute arrays}; secs: {(K, rr): seconds} or None -> rebuilt."""
    s.day, s.exp, s.spot, s.bars, s.prior = day, exp, spot, bars, prior
    s.t0 = dt.datetime.fromisoformat(day + "T09:15:00").replace(tzinfo=IST)
    s.ks = sorted(bars); s.P = {}
    S = spot[:NB * 60].reshape(NB, 60)
    atm = np.nanmedian(spot)
    for k in s.ks:
        o, h, l, c = bars[k]
        if secs is not None:
            s.P[k] = secs[k]; continue
        x = (S[:, 0] - k[0]) / 150.0                      # rough delta for the shape inside a minute only
        d = 1 / (1 + np.exp(-1.7 * x)); d = d if k[1] == "CE" else d - 1
        s.P[k] = rebuild(o, h, l, c, S, d).ravel()
    s.lo = {k: bars[k][2] for k in s.ks}; s.hi = {k: bars[k][1] for k in s.ks}
    return s


_T = {}
def tab(n):
    if n not in _T:
        if n == "spot":
            con = sqlite3.connect(DB, uri=True)
            d = pd.read_sql_query("select ts,o,h,l,c from bars where kind='spot' and interval='1minute'", con); con.close()
            d["day"] = d.ts.str[:10]; d["m"] = d.ts.str[11:13].astype(int) * 60 + d.ts.str[14:16].astype(int) - 555
            d = d[(d.m >= 0) & (d.m < NB)]
        else:
            d = pd.read_parquet(os.path.join(H1, n + ".parquet"))
            d["m"] = d.ts.str[11:13].astype(int) * 60 + d.ts.str[14:16].astype(int) - 555
            d = d[(d.m >= 0) & (d.m < NB)]
        _T[n] = {k: g.drop(columns=["ts", "day"]) for k, g in d.groupby("day")}
    return _T[n]


def mbar(g, cols=("o", "h", "l", "c")):
    a = np.full((4, NB), np.nan)
    for i, c in enumerate(cols): a[i, g.m.to_numpy()] = g[c].to_numpy(float)
    c = ff(a[3]); gap = ~np.isfinite(a[0])
    for i in range(3): a[i, gap] = c[gap]
    a[3] = c
    return a


def spot_from_fut(fs, sb):
    """index seconds = future seconds minus the smoothed minute gap, held inside the index's own minute bar"""
    F = fs[:NB * 60].reshape(NB, 60)
    gap = pd.Series(F[:, -1] - sb[3]).rolling(5, center=True, min_periods=1).median().to_numpy()
    g = np.interp(np.arange(NB * 60), np.arange(NB) * 60 + 59, np.where(np.isfinite(gap), gap, np.nanmedian(gap)))
    s = np.clip((fs[:NB * 60] - g).reshape(NB, 60), sb[2][:, None], sb[1][:, None])
    return np.r_[s.ravel(), [s[-1, -1]]]


def prior_hist(day):
    T = tab("spot"); ds = sorted(d for d in T if d < day)
    if not ds: return {}
    g = T[ds[-1]]
    return {"day": ds[-1], "hi": float(g.h.max()), "lo": float(g.l.min()), "close": float(g.c.iloc[-1])}


def load_hist(day):
    fx = glob.glob(os.path.join(H1S, f"fut_*_x_0_{day}.parquet"))
    sg = tab("spot").get(day); og = tab("opt").get(day)
    if not fx or sg is None or og is None: return "missing"
    if len(sg) < 300: return "short session"
    f = pd.read_parquet(sorted(fx)[0])
    if len(f) < 3000: return "future seconds missing"
    i = (pd.to_datetime(f.datetime) - pd.Timestamp(day + " 09:15:00")).dt.total_seconds().to_numpy().astype(int)
    a = np.full(N, np.nan); ok = (i >= 0) & (i < N); a[i[ok]] = f.close.to_numpy(float)[ok]
    if np.diff(np.flatnonzero(np.isfinite(a[:END]))).max() > 300: return "hole in the future seconds"
    fs = ff(a); fs[:60] = np.where(np.isfinite(fs[:60]), fs[:60], fs[np.isfinite(fs)][0])
    sp = spot_from_fut(fs, mbar(sg))
    exp = og.expiry.min(); og = og[og.expiry == exp]
    bars = {(float(k), "CE" if r == "call" else "PE"): mbar(g) for (k, r), g in og.groupby(["strike", "right"])}
    return finish(Sess(), day, exp, sp, bars, None, prior_hist(day))


def load_rec(day, deg):
    z = np.load(os.path.join(ROOT, "research", "itm5dec", "out", f"opt_{day}.npz"), allow_pickle=True)
    sp = ff(np.load(os.path.join(ROOT, "research", "reprice7dec", "out", f"spot_{day}.npz"))["spot"])
    if not np.isfinite(sp[0]): sp[:np.flatnonzero(np.isfinite(sp))[0]] = sp[np.isfinite(sp)][0]
    lv = json.load(open(os.path.join(ROOT, "data", "learning", "day_levels.json"), encoding="utf-8"))
    pd_ = [d for d in sorted(lv) if d < day]; prior = dict(lv[pd_[-1]], day=pd_[-1]) if pd_ else {}
    K = z["K"]; L = z["ltp"]; bars, secs = {}, {}
    def mb(x):
        q = x[:NB * 60].reshape(NB, 60); return np.stack([q[:, 0], q.max(1), q.min(1), q[:, -1]])
    for j, k in enumerate(K):
        for c, rr in ((0, "CE"), (1, "PE")):
            x = ff(L[:, j, c].astype(float))
            if np.isfinite(x).sum() < N / 2: continue
            x = np.where(np.isfinite(x), x, x[np.isfinite(x)][0]); bars[(float(k), rr)] = mb(x); secs[(float(k), rr)] = x[:NB * 60]
    exp = str(z["expiry"])
    if deg:
        from apex import fastlab as FL
        fs = ff(np.load(os.path.join(FL.CACHE, day + ".npz"))["fmid"].astype(float))
        fs[~np.isfinite(fs)] = fs[np.isfinite(fs)][0]
        sp = spot_from_fut(fs, mb(sp)); secs = None
    return finish(Sess(), day, exp, sp, bars, secs, prior)


def context(s):
    """per second: the inputs the live code reads"""
    iw, ds = ImpulseWindow(config.PB_WINDOW_S), DayState(s.day, s.prior)
    pb, dv = [None] * END, [None] * END
    for i in range(END):
        x = s.spot[i]; iw.add(i, x); ds.add(i, x, 555 + i // 60)
        if i >= 600: pb[i] = iw.view(i); dv[i] = dict(ds.view(), or_done=ds.or_done(i), t0=0)
        s.extr = None
    r = pd.Series(s.spot).shift(1).rolling(config.SPOT_DC_S, min_periods=config.SPOT_DC_S - 5)
    return pb, dv, r.max().to_numpy(), r.min().to_numpy()


def options(s, i, rr):
    """option rows at second i with the engine's greeks (forward from put-call parity near the money)"""
    sp = s.spot[i]; px = {k: s.P[k][i] for k in s.ks}
    f = [k + px[(k, "CE")] - px[(k, "PE")] for k, r in s.ks if r == "CE" and (k, "PE") in px and abs(k - sp) <= 150]
    f = [x for x in f if x == x]
    if not f: return []
    F = float(np.median(f)); now = s.t0 + dt.timedelta(seconds=i); T = years_to_expiry(s.exp, now)
    ks = np.array([k for k, r in s.ks if r == rr]); p = np.array([px[(k, rr)] for k in ks]); call = rr == "CE"
    g = greeks(F, ks, T, iv_of(F, ks, T, p, call), np.full(len(ks), call))
    return [dict(id=j, key=f"{k}|{rr}", strike=k, rr=rr, week=0, expiry=s.exp, ltp=float(p[j]), age=0.0,
                 delta=None if g["delta"][j] != g["delta"][j] else float(g["delta"][j]), gamma=float(g["gamma"][j]),
                 theta_min=float(g["theta_min"][j])) for j, k in enumerate(ks) if p[j] == p[j]]


def vmin30(sp, i):
    b = sp[max(0, i - 1800): i + 1][::60]; d = np.diff(b)
    return float(np.mean(d * d)) if len(d) >= 5 else None


def leave(s, book, k, i0, e, d, pos, mode):
    """first exit after the fill at second i0. Returns (second, exit price, reason)"""
    P, lo, hi, sp = s.P[k], s.lo[k], s.hi[k], s.spot; orb = book == "spot_orb45"
    end = END - 1 if orb else min(i0 + 1800, END - 1); stop, tgt = e * .9, e * 1.2 if not orb else np.inf
    m0, m1 = i0 // 60, end // 60; best = e; armed = False
    lock_t, lock_px = None, None
    for m in range(m0, m1 + 1):
        a, b = max(m * 60, i0 + 1), min(m * 60 + 60, end + 1)
        if a >= b: continue
        seg = P[a:b]; ss = sp[a:b]
        # index events of the opening-range book
        st = lvl = None
        if orb:
            q = np.flatnonzero((ss - pos["stop"]) * d <= 0); st = a + q[0] if len(q) else None
            if pos["tgt"] is not None:
                q = np.flatnonzero((ss - pos["tgt"]) * d >= 0); lvl = a + q[0] if len(q) else None
        q = np.flatnonzero(seg <= stop); ps = a + q[0] if len(q) else None
        q = np.flatnonzero(seg >= tgt); pt = a + q[0] if len(q) else None
        if mode == "pess" and ps is None and lo[m] <= stop: ps = a                    # the low counts even if before the fill
        if mode == "opt" and pt is None and hi[m] >= tgt: pt = b - 1
        # the lock, on the seconds
        lk = None
        if orb:
            run = np.maximum.accumulate(np.r_[best, seg])[1:]
            ar = armed | (np.maximum.accumulate(seg) >= e * 1.18)
            q = np.flatnonzero(ar & (seg <= run * .9)); lk = (a + q[0], float(run[q[0]] * .9)) if len(q) else None
            armed = bool(ar[-1]); best = float(run[-1])
        ev = []
        gapo = P[m * 60] if m > m0 else None                                          # a bar that opens through the level
        if ps is not None: ev.append((ps, 2, min(stop, gapo) if gapo is not None else stop, "STOP"))
        if pt is not None: ev.append((pt, 1, max(tgt, gapo) if gapo is not None else tgt, "TARGET"))
        if st is not None: ev.append((st, 0, float(P[min(st + 1, NB * 60 - 1)]), "STOP-RANGE"))
        if lvl is not None: ev.append((lvl, 0, float(P[min(lvl + 1, NB * 60 - 1)]), "BOOK"))
        if lk is not None: ev.append((lk[0], 3, lk[1], "LOCK"))
        if ev:
            good = {"TARGET", "BOOK"}
            if mode == "pess": ev.sort(key=lambda x: (x[3] in good, x[0]))
            elif mode == "opt": ev.sort(key=lambda x: (x[3] not in good, x[0]))
            else: ev.sort()
            t, _, px, why = ev[0]
            return t, float(px), why
    return end, float(P[end]), "TIME"


def play(s, book, C, mode):
    pb, dv, hi, lo = C; p = config.VARIANTS[book]; bk = paper.Book(book, p, s.day); out = []; miss = 0
    orb = book == "spot_orb45"; i = 2701 if orb else 600; zero = s.exp == s.day; sp = s.spot; blocked = []
    orh, orl = float(sp[:2701].max()), float(sp[:2701].min())
    while i < 330 * 60:                                                               # entries end 14:45
        x = float(sp[i])
        if orb and orl <= x <= orh: i += 1; continue
        if not orb and not zero:                                                      # cheap skip: outside the zone nothing changes
            v = pb[i]
            if not v["ok"] or v["rng"] < 60.0: i += 1; continue
        ctx = dict(spot=x, spot_age=0.0, now_s=float(i), now_dt=s.t0 + dt.timedelta(seconds=i), w0=s.exp, day=dv[i], pb=pb[i],
                   spot_hi=None if hi[i] != hi[i] else float(hi[i]), spot_lo=None if lo[i] != lo[i] else float(lo[i]))
        fire, why = paper.evaluate_spot_breakout(bk, ctx)
        if not fire: i += 1; continue
        d = bk.ctl["dir"]; rr = "CE" if d > 0 else "PE"
        ctx["options"] = options(s, i, rr); ctx["edge"] = {"v_min30": vmin30(sp, i)}
        o, msg = paper.choose_contract(ctx, d, bk)
        if o is not None and p.get("gt_min"):
            msg = paper.buyer_edge_gate(bk, ctx, o)
            if msg: o = None
        if o is None: blocked.append([i, rr, msg[:60]]); i += 1; continue
        k = (o["strike"], rr); e = float(s.P[k][i + 1]); pos = None
        if orb:
            ds = DayState(s.day, s.prior); ds.hi, ds.lo = dv[i]["hi"], dv[i]["lo"]; ds.or_hi, ds.or_lo = dv[i]["or_hi"], dv[i]["or_lo"]
            x1 = float(sp[i + 1]); t = next((a for a, _ in ds.ahead(x1, d) if (a - x1) * d >= p["orb_gap"]), None)
            pos = dict(stop=bk.ctl["orb_trade"]["stop"], tgt=t)
        t, px, r = leave(s, book, k, i + 1, e, d, pos, mode)
        edge = k[0] in (min(a for a, b in s.ks if b == rr), max(a for a, b in s.ks if b == rr))
        out.append(dict(i=int(i), o=int(t), rr=rr, K=k[0], e=round(e, 2), x=round(px, 2), ret=round(100 * (px / e - 1), 2), why=r, delta=round(o["delta"], 2),
                        fb=bool(o.get("_fallback")), edge=edge))
        seg = sp[i + 1: t + 1]; bk.ctl["swing_last"] = {"d": d, "best": float(seg.max() if d > 0 else seg.min())}
        for q in ("dir", "fire_id", "ep_type", "pb_trade", "orb_trade", "trig_str", "trig_unit"): bk.ctl.pop(q, None)
        i = int(t) + 1
    return out, blocked


def main():
    src = sys.argv[1]; a = sys.argv[2] if len(sys.argv) > 2 else "2024-11-14"; b = sys.argv[3] if len(sys.argv) > 3 else "2026-12-31"
    path = os.path.join(OUT, src + ".jsonl"); done = set()
    if os.path.exists(path): done = {json.loads(l)["day"] for l in open(path, encoding="utf-8")}
    days = sorted(tab("opt")) if src == "hist" else sorted(os.path.basename(p)[4:14] for p in glob.glob(os.path.join(ROOT, "research", "itm5dec", "out", "opt_2*.npz")))
    if src == "hist": days = days[::-1]                                               # newest first
    for day in days:
        if day in done or not a <= day <= b: continue
        t0 = time.time()
        try: s = load_hist(day) if src == "hist" else load_rec(day, src == "deg")
        except Exception as ex: s = f"error {type(ex).__name__}: {ex}"
        if isinstance(s, str): row = dict(day=day, skip=s)
        else:
            C = context(s); row = dict(day=day, exp=s.exp, nk=len(s.ks), rng=round(float(s.spot[:END].max() - s.spot[:END].min()), 1))
            for m in ("path", "pess", "opt"):
                for bn in BOOKS:
                    tr, bl = play(s, bn, C, m); row[f"{bn}:{m}"] = tr
                    if m == "path": row[f"{bn}:blocked"] = bl
        with open(path, "a", encoding="utf-8") as f: f.write(json.dumps(row) + "\n")
        print(day, row.get("skip") or [len(row[f"{x}:path"]) for x in BOOKS], round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
