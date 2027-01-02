"""Greeks, volatility and regime at every entry of both books (complete minutes before the entry only). py greek.py older|recent"""
import sys, json, pickle, sqlite3, numpy as np, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "research/windays30dec"), str(Path(__file__).parent)]
from multiprocessing import Pool
from apex.greeks import implied_vol, greeks, years_to_expiry
from apex import config
R = (ROOT / "research").as_posix() + "/"
def iv(F, K, T, c, p):                                    # the out-of-the-money leg
    call = F < K; v = implied_vol(np.array([c if call else p]), F, np.array([K]), T, np.array([call])); return float(np.ravel(v)[0])
def one(C, P, S, K, exp, d, m, rr, vix):
    """C, P: minute closes of both legs at the strike, S: index (or forward) minute closes"""
    if not 0 < m <= min(len(C), len(P), len(S)) or rr not in ("CE", "PE") or exp < d:
        return None  # m=0 would otherwise read the final bar of the day
    f = {}; now = dt.datetime.fromisoformat(d + "T09:15:00").replace(tzinfo=config.IST) + dt.timedelta(minutes=m); k = m - 1
    if not (np.isfinite(C[k]) and np.isfinite(P[k]) and C[k] > 0 and P[k] > 0 and K+C[k] > P[k]): return None
    F = K + C[k] - P[k]; T = years_to_expiry(exp, now); s = iv(F, K, T, C[k], P[k])
    if not np.isfinite(s) or s <= 0: return None
    g = {a: float(np.ravel(b)[0]) for a, b in greeks(F, np.array([K]), T, np.array([s]), np.array([rr == "CE"])).items()}; px = C[k] if rr == "CE" else P[k]
    if not abs(g["delta"]) > 0 or not g["theta_min"] < 0: return None
    x = np.diff(S[max(0, m - 31):m]); x = x[np.isfinite(x)]; rv = float(np.sqrt((x ** 2).mean())) if len(x) > 6 else np.nan
    imp = s * F * np.sqrt(1 / (365 * 375 / 1.0))               # one-minute move the option price implies (calendar day / 375, as the engine's theta)
    f = dict(iv=100 * s, delta=abs(g["delta"]), gamma_pct=100 * g["gamma"] * 100 / px, theta30=100 * 30 * -g["theta_min"] / px, premium=px, rv=rv, rv_iv=rv / imp, rent=.5 * g["gamma"] * rv * rv / -g["theta_min"],
             stop_pts=.1 * px / abs(g["delta"]), vega_pct=100 * g["vega"] / px)
    f["stop_sig"] = f["stop_pts"] / (rv * 30 ** .5) if rv else np.nan
    j = k - 15
    if j >= 0 and np.isfinite(C[j]) and np.isfinite(P[j]) and C[j] > 0 and P[j] > 0 and K+C[j] > P[j]:
        F0 = K + C[j] - P[j]; s0 = iv(F0, K, years_to_expiry(exp, now - dt.timedelta(minutes=15)), C[j], P[j]); f["iv_chg15"] = 100 * (s - s0); f["straddle15"] = 100 * ((C[k] + P[k]) / (C[j] + P[j]) - 1)
    f["vix"] = vix; return f
def older(a):
    import older as O
    d, x, q, j = a; con = sqlite3.connect(O.DB, uri=True)
    def ser(kind, exp="", k=0, r=""):
        A = np.full(375, np.nan)
        for t, c in con.execute("select ts,c from bars where kind=? and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?", (kind, exp, k, r, d + " 09:15", d + " 15:30")):
            m = int(t[11:13]) * 60 + int(t[14:16]) - 555
            if 0 <= m < 375: A[m] = c
        return A
    S = ser("spot"); V = ser("vix"); M = {}
    for t in q:
        K = next(z["K"] for z in j[t["b"] + ":path"] if z["i"] == t["i"] and z["rr"] == t["rr"])
        if K not in M: M[K] = ser("opt", j["exp"], K, "call"), ser("opt", j["exp"], K, "put")
        m = t["i"] // 60; v = V[:m][np.isfinite(V[:m])]; t["g"] = one(*M[K], S, K, j["exp"], d, m, t["rr"], float(v[-1]) if len(v) else np.nan); t["dte"] = (dt.date.fromisoformat(j["exp"]) - dt.date.fromisoformat(d)).days
        t["gap"] = None; t["K"] = K
    return d, x, q
def recent(a):
    d, x, q = a; z = np.load(R + f"itm5dec/out/opt_{d}.npz", allow_pickle=True); L = z["ltp"].astype(float)[59:22500:60]; Ks = [float(k) for k in z["K"]]; exp = str(z["expiry"])[:10]
    D = json.loads((ROOT / f"data/paper/{d}.json").read_bytes()); D = D.get("books", D); t0 = dt.datetime.fromisoformat(d + "T09:15:00+05:30").timestamp()
    g = np.abs(L[:, :, 0] - L[:, :, 1]); g[~np.isfinite(g)] = 1e9; n = g.argmin(1); r = np.arange(len(L)); S = np.array(Ks)[n] + L[r, n, 0] - L[r, n, 1]
    for t in q:
        matches = [y for y in D[t["b"]]["trades"] if int(y["t_in"] - t0) == t["i"]
                   and y["rr"] == t["rr"] and y["expiry"] == t["expiry"]
                   and y["entry"] == t["e"] and y["strike"] == t.get("K", y["strike"])
                   and y["t_in"] == t.get("entry_at", y["t_in"])]
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous entry on {d} at {t['i']}")
        w = matches[0]; K = float(w["strike"]); t["K"] = K; t["w"] = w.get("weather_trig") or {}; t["dte"] = (dt.date.fromisoformat(w["expiry"]) - dt.date.fromisoformat(d)).days
        t["g"] = None
        if K in Ks and w["expiry"] == exp: c = Ks.index(K); t["g"] = one(L[:, c, 0], L[:, c, 1], S, K, exp, d, t["i"] // 60, t["rr"], t["w"].get("vix") or np.nan)
    return d, x, q
if __name__ == "__main__":
    part = sys.argv[1]; T = pickle.load(open(R + f"box1jan/{part}.pkl", "rb"))
    if part == "older":
        J = {j["day"]: j for j in map(json.loads, open(R + "live23dec/M/out2/hist.jsonl", encoding="utf-8"))}; T = [(d, x, q, J[d]) for d, x, q in T]
    with Pool(5) as P: V = P.map(older if part == "older" else recent, T, chunksize=4)
    pickle.dump(V, open(R + f"box1jan/{part}_g.pkl", "wb")); a = [t for _, _, q in V for t in q]; print(part, len(a), "without Greeks", sum(t["g"] is None for t in a)); print({k: round(float(np.nanmedian([t["g"][k] for t in a if t["g"] and k in t["g"]])), 3) for k in a[-1]["g"]})
