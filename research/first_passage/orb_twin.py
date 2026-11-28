"""28 Nov (evening): the reach arithmetic for the opening-range book (spot_orb45), checked.
Entry: the engine's rule (first break of the 09:15-10:00 range, one per direction, to 14:45). What is checked is the
quantity the card can honestly state for this book: the chance the premium SHOWS +10 / +20 / +30 % before the book's
stop (premium -20 %, or Nifty back through the opposite edge of the range), by the 15:00 flatten. The book's level
booking and lock decide what is kept after that and are not modelled here."""
import math, os, pickle, sys, time
import numpy as np
import fplab as L
FL = L.FL; N = L.N
OR_END = 2700; E_END = L.R_END; FLAT = L.R_FLAT

def sessions():
    for d in FL.days():
        D = FL.load_day(d)
        if D is None: continue
        sp = D["sis"][:, 2].astype(float); fw = np.asarray(D["fwd"], float)
        if np.isfinite(sp).mean() < 0.8: sp = fw.copy()
        yield dict(kind="real", day=d, spot=FL._ffill0(sp), fwd=FL._ffill0(fw), T=D["T"], D=D, black=D["black"], dte0=bool(D["dte0"]))
    import lab1s
    for d in L.hist_days():
        try: D = lab1s.session(d)
        except Exception as ex:
            print("ERR", d, repr(ex)[:80]); continue
        if D is None: continue
        fw = FL._ffill0(np.asarray(D["fwd"], float))
        yield dict(kind="hist", day=d, spot=fw, fwd=fw, T=D["T"], iv=float(D["iv"]), black=np.zeros(N, bool), dte0=bool(D["dte0"]))

def run(S):
    sp = S["spot"]; out = []
    w = sp[:OR_END + 1]
    if np.isfinite(w).sum() < 600: return out
    hi, lo = float(np.nanmax(w)), float(np.nanmin(w))
    done = set(); free = OR_END + 1
    for i in range(OR_END + 1, E_END):
        x = sp[i]
        if x != x or i < free or S["black"][i]: continue
        d = 1 if x > hi else (-1 if x < lo else 0)
        if not d or d in done: continue
        done.add(d)
        side = "CE" if d > 0 else "PE"
        o = L.option(S, i, side)
        if o is None: continue
        v = L.var_min(sp, i)
        ask = o["ask"][i + 1]; bid0 = o["bid"][i + 1]
        if v is None or not np.isfinite(ask) or not np.isfinite(bid0) or ask <= 0: continue
        e = float(ask); edge = lo if d > 0 else hi
        mid = 0.5 * (o["bid"][i + 2: FLAT + 1] + o["ask"][i + 2: FLAT + 1]); r = 100 * (mid / e - 1)
        s2 = sp[i + 2: FLAT + 1]
        with np.errstate(invalid="ignore"):
            st = (r <= -20.0) | ((s2 - edge) * d <= 0)
        ks = int(np.argmax(st)) if st.any() else len(r)
        seg = r[:ks + 1]
        peak = float(np.nanmax(seg)) if np.isfinite(seg).any() else float("nan")
        f = d * (S["fwd"][i: FLAT + 1] - S["fwd"][i])
        t = dict(day=S["day"], kind=S["kind"], dte0=S["dte0"], i=i, side=side, entry=e, bid0=float(bid0), v=v, sig=math.sqrt(v),
                 delta=o["delta"], gamma=o["gamma"], theta=o["theta"], iv=o["iv"], edge_pts=float(abs(x - edge)), width=hi - lo,
                 mins_left=(FLAT - i) / 60.0, peak=peak, stopped=bool(st.any()), stop_min=ks / 60.0, prem_stop=bool(st.any() and r[ks] <= -20.0))
        for m in (1, 2, 5, 10, 15, 30, 60, 120):
            t[f"fav{m}"] = float(f[min(m * 60, len(f) - 1)])
        out.append(t); free = i + 2 + ks + 1
    return out

if __name__ == "__main__":
    t0 = time.time(); res = []
    for n, S in enumerate(sessions()):
        res += run(S)
        if n % 50 == 0: print(n, S["day"], len(res), round(time.time() - t0), "s", flush=True)
    pickle.dump(res, open(os.path.join(L.HERE, "out", "orb_twin.pkl"), "wb"))
    print("done", len(res), "entries", round(time.time() - t0), "s")
