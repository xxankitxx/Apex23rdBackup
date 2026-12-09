"""3 Dec (owner: "do all the testing first on the taped data"): entries from the order book, the sister indices, the
heavyweights and open interest, each as a book of its own, on every recorded session, on the fast bench (fastlab: the
ask a second after the signal, the leader's own exits, one position, all-in, each day from fresh capital).

RULES, WRITTEN BEFORE ANY RESULT
  A signal is the first second a reading goes beyond its level; the level is the 99.5th percentile of the reading's size
  on the FIRST HALF of the days only (so the second half is judged with a level it had no part in).
  Side: with the reading (up -> call, down -> put). The mirror (the other side at the same seconds) is printed as the check.
    book_imb     order book of the future: bid quantity against offer quantity, 60-second average         (imb60)
    book_imb_px  the same, and the future has moved at least 5 points that way in 60 seconds             (imb60, nf60)
    bank_lead    Bank Nifty future and Fin Nifty moved more than Nifty in 60 seconds, in Nifty points     (sis_gap60)
    bank_thrust  Bank Nifty future and Fin Nifty both moved that way in 60 seconds (thr_sis on every day) (bn60, fin60)
    hw_lead      the heavyweight stocks moved more than Nifty in 60 seconds                               (hw_gap60)
    hw_lead5     the same over 5 minutes                                                                  (hw_gap300)
    banks_ahead  bank stocks ahead of the other heavyweights over 5 minutes                               (bank_x300)
    breadth      nine tenths of the heavyweights by weight moved one way over 5 minutes                   (brd300, fixed 0.9)
    oi_shift     put writers against call writers: 15-minute change of (put OI - call OI) within 150 points of the
                 forward, as a share of the open interest there; more put writing -> call                (needs oi_extract.py)
  A book counts only if it is up in BOTH halves and beats its own mirror in both.

    py -3.13 research/tapes3dec/bench.py
"""
import os, sys, json, pickle
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from apex import fastlab as FL
OUT = os.path.join(ROOT, "research", "tapes3dec", "out")
N = FL.N
Q = float(sys.argv[1]) if len(sys.argv) > 1 and __name__ == "__main__" else float(os.environ.get("BENCH_Q", "99.5"))
READ = dict(book_imb="imb60", bank_lead="sis_gap60", hw_lead="hw_gap60", hw_lead5="hw_gap300", banks_ahead="bank_x300", oi_shift="oi15")


def oi15(D):
    p = os.path.join(OUT, f"oi_{D['day']}.npz")
    out = np.full(N, np.nan)
    if not os.path.exists(p):
        return out
    z = np.load(p)
    t, K, oi = z["t"], z["K"].astype(float), z["oi"]
    if str(z["expiry"]) != str(D["expiry"]) or len(t) < 5:
        return out
    grid = float(D["t_open"]) + np.arange(N)
    ix = np.searchsorted(t, grid, side="right") - 1
    fs = D["fs"]
    for i in range(900, N, 5):
        a, b = ix[i], ix[i - 900]
        if a < 0 or b < 0 or a == b or grid[i] - t[a] > 180 or not np.isfinite(fs[i]):
            continue
        m = np.abs(K - fs[i]) <= 150
        now, was = oi[a][m], oi[b][m]
        ok = np.isfinite(now).all(1) & np.isfinite(was).all(1)
        if ok.sum() < 3:
            continue
        d = (now[ok] - was[ok])
        tot = now[ok].sum()
        if tot > 0:
            out[i:i + 5] = (d[:, 1].sum() - d[:, 0].sum()) / tot
    return out


def feats(day):
    D = FL.load_day(day)
    if D is None:
        return None
    X = FL.features(D)
    X["oi15"] = oi15(D)
    return D, X


def conds(X, lv):
    """{book: signed array, +1 up / -1 down / 0 none} per second."""
    s = lambda x, a: np.where(x >= a, 1, np.where(x <= -a, -1, 0))
    c = {b: s(X[k], lv[k]) for b, k in READ.items()}
    c["book_imb_px"] = np.where((c["book_imb"] != 0) & (np.sign(X["nf60"]) == c["book_imb"]) & (np.abs(X["nf60"]) >= 5), c["book_imb"], 0)
    a, b = s(X["bn60"], lv["bn60"]), s(X["fin60"], lv["fin60"])
    c["bank_thrust"] = np.where((a != 0) & (a == b), a, 0)
    c["breadth"] = np.where((np.abs(X["brd300"]) >= 0.9) & (np.sign(X["mom300"]) == np.sign(X["brd300"])), np.sign(X["brd300"]), 0).astype(int)
    return c


def sizes(day):
    r = feats(day)
    if r is None:
        return None
    X = r[1]
    return {k: np.abs(X[k][np.isfinite(X[k])])[::5].astype(np.float32) for k in set(READ.values()) | {"bn60", "fin60"}}


def one(a):
    day, lv = a
    r = feats(day)
    if r is None:
        return day, None
    D, X = r
    res = {}
    for b, c in conds(X, lv).items():
        c = np.nan_to_num(c).astype(int)
        e = np.flatnonzero((c != 0) & (np.r_[0, c[:-1]] != c))
        for name, flip in ((b, 1), (b + "~", -1)):
            sig = [(int(i), "CE" if c[i] * flip > 0 else "PE", b) for i in e]
            res[name] = [dict(day=day, ret=float(t["ret"]), t_in=t.get("t_in"), side=t["side"], i_in=int(t["i_in"])) for t in FL.run(D, sig)]
    res["leader c20_9y"] = [dict(day=day, ret=float(t["ret"]), t_in=t.get("t_in"), side=t["side"], i_in=int(t["i_in"])) for t in FL.play(D, FL.live_day(D), "c20_9y")]
    return day, dict(res=res, dte0=bool(D["dte0"]))


if __name__ == "__main__":
    os.environ["BENCH_Q"] = str(Q)
    days = FL.days()
    h = (len(days) + 1) // 2
    A, B = days[:h], days[h:]
    W = max(1, min(8, (os.cpu_count() or 4) - 2))
    with ProcessPoolExecutor(max_workers=W) as ex:
        S = [s for s in ex.map(sizes, A) if s]
        lv = {k: float(np.percentile(np.concatenate([s[k] for s in S]), Q)) if any(len(s[k]) for s in S) else float("inf") for k in S[0]}
        R = dict(ex.map(one, [(d, lv) for d in days]))
    R = {d: v for d, v in R.items() if v}
    books = list(next(iter(R.values()))["res"])
    L = [f"{len(R)} recorded sessions {min(R)} to {max(R)}; first half {A[0]}..{A[-1]} ({len(A)}), second half {B[0]}..{B[-1]} ({len(B)}); expiry days {sum(v['dte0'] for v in R.values())}",
         f"levels ({Q}th percentile, first half only): " + ", ".join(f"{k} {v:.3g}" for k, v in sorted(lv.items())), "",
         f"{'book':16s} {'trades':>6s} {'losing':>6s} {'won':>5s} {'per trade':>9s} {'ALL days':>9s} {'1st half':>9s} {'2nd half':>9s} {'up':>3s} {'down':>4s} {'worst day':>9s} {'best day':>9s} {'mirror':>8s}"]
    J = {}
    def row(b):
        tr = [t for d in R for t in R[d]["res"][b]]
        dp = FL.day_pct(tr)
        f = lambda ds: sum(v for d, v in dp.items() if d in ds)
        r = np.array([t["ret"] for t in tr]) if tr else np.array([0.0])
        return dict(n=len(tr), lose=int((r <= 0).sum()) if tr else 0, won=100 * float((r > 0).mean()) if tr else 0, mean=float(r.mean()), all=f(set(days)), a=f(set(A)), b=f(set(B)),
                    up=sum(v > 0 for v in dp.values()), down=sum(v < 0 for v in dp.values()), worst=min(dp.values(), default=0), best=max(dp.values(), default=0))
    for b in books:
        if b.endswith("~"):
            continue
        x = row(b); m = row(b + "~") if b + "~" in books else None
        J[b] = dict(x, mirror=m)
        L.append(f"{b:16s} {x['n']:6d} {x['lose']:6d} {x['won']:4.0f}% {x['mean']:+8.2f}% {x['all']:+9.1f} {x['a']:+9.1f} {x['b']:+9.1f} {x['up']:3d} {x['down']:4d} {x['worst']:+9.1f} {x['best']:+9.1f} "
                 + (f"{m['all']:+8.1f}" if m else "       -") + ("   mirror halves %+.1f / %+.1f" % (m["a"], m["b"]) if m else ""))
    txt = "\n".join(L)
    print(txt)
    open(os.path.join(OUT, f"bench_{Q}.txt"), "w", encoding="utf-8").write(txt + "\n")
    json.dump(dict(levels=lv, books=J), open(os.path.join(OUT, f"bench_{Q}.json"), "w"), indent=1)
    pickle.dump(R, open(os.path.join(OUT, f"bench_trades_{Q}.pkl"), "wb"))
