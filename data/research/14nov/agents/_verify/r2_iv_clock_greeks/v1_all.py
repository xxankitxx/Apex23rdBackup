"""Skeptic re-check of r2_iv_clock_greeks F3 (gen_orb_gk.py: orb_late + IV-clock greeks strike, cpd, H 30).
ONE pass of arena.evaluate on found / judged / window (both day types; the idea returns [] on expiry days), with a
wrapping generator that, on the SAME ctx, also runs:
  * ctl      : the unchanged orb_late (agents/opening/gen_orb_late.py) - the paired control;
  * strict   : F3 with candidate strikes restricted to contracts that have a REAL minute IV at or before the decision
               minute (wrap/ivlib back-fill the IV series, so a contract with no bar yet gets a later minute's IV);
  * d30/d120 : F3's signals (with the dt chosen at the original second) shifted 30 s / 120 s later;
  * null_time: 5 seeds, per day the SAME number of executed trades and the SAME sides, each at a random second inside
               its range's active window (orb30 10:15:00-12:59:59, orb60 10:15:00-13:29:59), strike by the SAME cpd
               greeks rule at that random second;
  * null_coin: 5 seeds, random time AND a coin-flip side (same count per day), cpd strike rule (extra; removes the
               day's side information the per-day-sides null inherits);
  * null_side: 5 seeds, coin-flip side at the idea's own seconds, cpd strike rule (extra).
Contract prices memoised per (day, K, side, mode) - pure function of the session. Single process, single thread.
    py -3.13 v1_all.py
"""
import os, sys, time, json, zlib
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s, wrap, ivlib
from apex import fastlab as FL

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = r"D:\ApexOptions\data\research\14nov\agents\r2_iv_clock_greeks\gen_orb_gk.py"
CTL = r"D:\ApexOptions\data\research\14nov\agents\opening\gen_orb_late.py"
SEEDS = [11, 23, 37, 41, 53]
WIN = {"orb30": (60 * 60, 225 * 60 - 1), "orb60": (60 * 60, 255 * 60 - 1)}
H, RULE = 30, "cpd"
t0 = time.time()
log = open(os.path.join(HERE, "v1_all.log"), "w", encoding="utf-8")

_PC = {}; _DAY = [None]
_orig_price = arena._price


def _memo(D, K, side, mode):
    if D["day"] != _DAY[0]:
        _PC.clear(); _DAY[0] = D["day"]
    k = (float(K), side, mode)
    if k not in _PC:
        _PC[k] = _orig_price(D, K, side, mode)
    return _PC[k]


arena._price = _memo
G = arena.load_gen(GEN)
C0 = arena.load_gen(CTL)

# ── raw (un-back-filled) per-minute IV of a contract: finite at minute k only if a bar at or before k gave an IV ──
_RAW = {}


def raw_first_minute(D, K, side):
    key = (D["day"], int(K), side)
    if key in _RAW:
        return _RAW[key]
    from s44_wxfeat import minute_grid
    wx = arena._wx(D["day"])
    out = None
    if wx is not None:
        k = f"opt:{int(K)}:{'call' if side == 'CE' else 'put'}"
        if k in set(wx.what.unique()):
            c = minute_grid(wx, k)
            fw = FL._ffill0(D["fwd"]); ends = np.minimum(np.arange(375) * 60 + 59, FL.N - 1)
            with np.errstate(all="ignore"):
                ivm = np.asarray(FL.iv_of(fw[ends], float(K), D["T"][ends], c, side == "CE"), float)
            w = np.flatnonzero(np.isfinite(ivm))
            out = int(w[0]) if len(w) else 10 ** 6
    _RAW[key] = out
    return out


def strike_strict(ctx, i, side, H=30, rule="cpd", dmax=0.85):
    """wrap.strike_by_greeks with one extra condition: the candidate's IV at minute m must not be back-filled."""
    D = ctx["D"]; b = wrap._day(ctx)
    F = b["fw"][int(i)]; T = D["T"][int(i)]
    if not (np.isfinite(F) and T > 0):
        return None
    call = side == "CE"
    f = wrap.feats(ctx, i, H)
    Ks = (np.floor(F / 50.0) * 50.0 + 50.0 * np.arange(-6, 7)).astype(float)
    dl_m, _, _ = FL.greeks(F, Ks, T, D["iv"], call)
    m = (int(i) - 59) // 60; j = 60 * m + 59
    best = None
    for K, adm in zip(Ks, np.abs(dl_m)):
        if adm < 0.52 or adm > dmax:
            continue
        iv = ivlib.real_iv(D, K, side)
        if iv is None or j < 0:
            continue
        fm = raw_first_minute(D, K, side)
        if fm is None or fm > m:
            continue
        s = float(iv[j])
        d, g, th = FL.greeks(F, K, T, s, call)
        sq = s * np.sqrt(T); d1 = (np.log(F / K) + 0.5 * sq * sq) / sq
        vg = F * np.exp(-0.5 * d1 * d1) / np.sqrt(2 * np.pi) * np.sqrt(T)
        P = float(FL.b76(F, K, T, s, call))
        if not P > 0:
            continue
        carry = 0.5 * float(g) * f["v"] * H - abs(float(th)) * H + vg * s * f["drift"]
        sc = carry / abs(float(d)) if rule == "cpd" else carry / P
        if best is None or sc > best[0]:
            best = (sc, K, float(adm))
    return None if best is None else (best[1], best[2])


def with_rule(ctx, sig, fn):
    out = []
    for s in sig:
        s = tuple(s)
        ex = dict(s[3]) if len(s) > 3 and s[3] else {}
        r = fn(ctx, s[0], s[1], H, RULE)
        if r is not None:
            ex["dt"] = max(0.52, r[1])
        out.append((s[0], s[1], s[2], ex))
    return out


EX = {k: [] for k in ("idea_direct", "ctl", "strict", "d30", "d120")}
for s in SEEDS:
    for kind in ("null_time", "null_coin", "null_side"):
        EX[f"{kind}_{s}"] = []
LA = []          # per idea trade: chosen contract had a real IV at or before entry / decision minute?
NDAY = [0]


def split_of(day):
    for sp, (a, b) in arena.SPLITS.items():
        if sp != "holdout" and a <= day <= b:
            return sp
    return None


def _add(name, tr, sp, **kw):
    for t in tr:
        t["split"] = sp
        t.update(kw)
    EX[name] += tr


def matched(ctx, tr, rng, coin):
    """same number of executed trades as the idea that day, random seconds in each trade's own window."""
    k = len(tr); best = []
    for _ in range(40):
        picks = []
        for t in tr:
            lo, hi = WIN[t["tag"]]
            side = ("CE" if rng.random() < 0.5 else "PE") if coin else t["side"]
            picks.append((int(rng.integers(lo, hi + 1)), side, t["tag"]))
        picks.sort(key=lambda x: x[0])
        got = arena.run_day(ctx, with_rule(ctx, picks, wrap.strike_by_greeks))
        if len(got) > len(best):
            best = got
        if len(got) == k:
            break
    return best


def wrapped(ctx):
    sig = G(ctx) or []
    d = ctx["day"]; sp = split_of(d); D = ctx["D"]
    NDAY[0] += 1
    if NDAY[0] % 20 == 0:
        print(f"{NDAY[0]} {d} {time.time() - t0:.0f}s", file=log, flush=True)
    c0 = C0(ctx) or []
    if c0:
        tc = arena.run_day(ctx, c0)
        for t in tc:
            t.update(ivlib.decompose(D, t))
        _add("ctl", tc, sp)
    if not sig:
        return sig
    tr = arena.run_day(ctx, sig)
    for t in tr:
        t.update(ivlib.decompose(D, t))
        fm = raw_first_minute(D, t["K"], t["side"])
        LA.append(dict(day=d, split=sp, i_in=t["i_in"], K=t["K"], side=t["side"], first_iv_minute=fm,
                       sig_minute=(int(t["i_in"]) - 1) // 60, ret=t["ret"]))
    _add("idea_direct", tr, sp)
    _add("strict", arena.run_day(ctx, with_rule(ctx, c0, strike_strict)), sp)       # c0 = orb_late's own signals
    for sec in (30, 120):
        s2 = [(x[0] + sec,) + tuple(x[1:]) for x in sig]
        _add(f"d{sec}", arena.run_day(ctx, s2), sp)
    for seed in SEEDS:
        if tr:
            r = np.random.default_rng(zlib.crc32(f"time|{seed}|{d}".encode()))
            _add(f"null_time_{seed}", matched(ctx, tr, r, False), sp, seed=seed)
            r = np.random.default_rng(zlib.crc32(f"coin|{seed}|{d}".encode()))
            _add(f"null_coin_{seed}", matched(ctx, tr, r, True), sp, seed=seed)
        r2 = np.random.default_rng(zlib.crc32(f"side|{seed}|{d}".encode()))
        s3 = [(x[0], "CE" if r2.random() < 0.5 else "PE", "null_side") for x in sig]
        _add(f"null_side_{seed}", arena.run_day(ctx, with_rule(ctx, s3, wrap.strike_by_greeks)), sp, seed=seed)
    return sig


R = arena.evaluate(wrapped, name="F3_orb_gk", save=os.path.join(HERE, "v1_idea_trades.parquet"))
print("evaluate done", round(time.time() - t0), file=log, flush=True)
R.to_csv(os.path.join(HERE, "v1_eval.csv"), index=False)
with pd.option_context("display.width", 300, "display.max_columns", 40):
    print(R.to_string(index=False), file=log, flush=True)
for k, v in EX.items():
    if v:
        pd.DataFrame(v).to_parquet(os.path.join(HERE, f"v1_{k}.parquet"))
pd.DataFrame(LA).to_parquet(os.path.join(HERE, "v1_bfill_check.parquet"))
print("saved", round(time.time() - t0), file=log, flush=True)
