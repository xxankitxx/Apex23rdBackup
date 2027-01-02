"""1 Jan 2027. One table of every trade of the live pair's two books with what Nifty was doing and the option's minute path.
older = 471 sessions rebuilt from minute bars (live23dec/M/out2), recent = the real recorded trades since 9 Nov (data/paper).
Facts use complete minutes before the entry only. No replay. -> table.pkl"""
import sys, json, glob, os, pickle, sqlite3, numpy as np
from datetime import datetime
from multiprocessing import Pool
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; sys.path.insert(0, R + "windays30dec")


def clean_forward(s):
    """Use only preceding complete minutes as the parity outlier reference.
    The old whole-day median let afternoon prices change morning features.
    """
    out = np.where(np.isfinite(s) & (s > 0), s, np.nan)
    previous = None
    for i in range(0, len(out), 60):
        minute = out[i:i + 60]
        if previous is not None:
            minute[np.abs(minute / previous - 1) > .05] = np.nan
        if np.isfinite(minute).any():
            previous = float(np.nanmedian(minute))
    return out


def facts(o, h, l, c, m, rr):
    """m = entry minute (0 = 09:15); minute bars 0..m-1 are complete"""
    if not 8 <= m <= min(map(len, (o, h, l, c))) or not np.isfinite(c[m-1]):
        return None
    a = max(0, m - 45); H, L = h[a:m], l[a:m]
    opens = o[:m][np.isfinite(o[:m])]
    if m < 8 or not np.isfinite(H).any() or not np.isfinite(L).any() or not len(opens): return None
    kh, kl = a + int(np.nanargmax(H)), a + int(np.nanargmin(L)); hi, lo = np.nanmax(H), np.nanmin(L); rng = hi - lo; up = rr == "CE"
    ext, org = (hi, lo) if up else (lo, hi); ke, ko = (kh, kl) if up else (kl, kh); f = {"rng": rng, "imp_min": ke - ko, "pull_min": m - ke}
    dh, dl = np.nanmax(h[:m]), np.nanmin(l[:m]); f["new_day_ext"] = bool(ext >= dh - .01) if up else bool(ext <= dl + .01)
    b = max(0, ko - 45); ph, pl = h[b:ko], l[b:ko]                            # the 45 minutes BEFORE the impulse began
    if len(ph) >= 10 and np.isfinite(ph).any():
        q = (ext - np.nanmax(ph)) if up else (np.nanmin(pl) - ext); f["beyond"] = float(q / rng) if rng else 0.; f["broke"] = bool(q > 0)
    else: f["beyond"] = None; f["broke"] = None
    C = c[a:m]; C = C[np.isfinite(C)]; tr = np.abs(np.diff(C)).sum(); f["eff"] = float(abs(C[-1] - C[0]) / tr) if tr else 0.
    f["day_rng"] = float(dh - dl); f["day_side"] = float((c[m - 1] - opens[0]) * (1 if up else -1)); f["pos"] = float((c[m - 1] - dl) / (dh - dl)) if dh > dl else .5
    tp = np.nanmean((h[:m] + l[:m] + c[:m]) / 3); f["avg_side"] = float((c[m - 1] - tp) * (1 if up else -1)); f["m"] = m
    return f
def older(j):
    import older as O
    con = sqlite3.connect(O.DB, uri=True); d = j["day"]; A = np.full((375, 4), np.nan); q = []
    for t, *v in con.execute("select ts,o,h,l,c from bars where kind='spot' and interval='1minute' and expiry='' and strike=0 and right='' and ts between ? and ?", (d + " 09:15", d + " 15:30")):
        m = int(t[11:13]) * 60 + int(t[14:16]) - 555
        if 0 <= m < 375: A[m] = v
    for b in ("apex_edge", "spot_orb45"):
        for t in j.get(b + ":path") or []:
            bar, _ = O.bars(con, j["exp"], t["K"], "call" if t["rr"] == "CE" else "put", d)
            q.append(dict(b=b, rr=t["rr"], i=t["i"], o=t["o"], e=t["e"], ret=t["ret"] - .51, why=t["why"], f=facts(*A.T, t["i"] // 60, t["rr"]), bar=100 * (bar / t["e"] - 1)))
    return d, j["exp"] == d, sorted(q, key=lambda x: x["i"])
def recent(d):
    z = np.load(R + f"itm5dec/out/opt_{d}.npz", allow_pickle=True); K = {float(k): n for n, k in enumerate(z["K"])}; B = z["bid"]; t0 = datetime.fromisoformat(d + "T09:15:00+05:30").timestamp()
    L = z["ltp"].astype(float); Ks = z["K"].astype(float); g = np.abs(L[:, :, 0] - L[:, :, 1]); g[~np.isfinite(g)] = 1e9; k0 = g.argmin(1); r0 = np.arange(len(L))
    s = Ks[k0] + L[r0, k0, 0] - L[r0, k0, 1]; s[g[r0, k0] > 1e8] = np.nan                # Nifty forward from put-call parity (a constant distance from the index)
    s = clean_forward(s)
    n = min(375, len(s) // 60); x = s[:n * 60].reshape(n, 60); A = np.full((375, 4), np.nan)
    for m in range(n):
        y = x[m][np.isfinite(x[m]) & (x[m] > 0)]
        if len(y): A[m] = y[0], y.max(), y.min(), y[-1]
    D = json.load(open(R + f"../data/paper/{d}.json", encoding="utf-8")); q = []; D = D.get("books", D)
    for b in ("apex_edge", "spot_orb45"):
        for t in (D.get(b) or {}).get("trades") or []:
            i, o = int(t["t_in"] - t0), int(t["t_out"] - t0); k = K.get(float(t["strike"])); bar = np.full((375, 3), np.nan)
            if k is not None and t.get("expiry") == str(z["expiry"])[:10]:
                v = 100 * (B[:22500, k, 0 if t["rr"] == "CE" else 1].astype(float) / t["entry"] - 1); v[v <= -99] = np.nan
                for m in range(len(v) // 60):
                    y = v[m * 60:m * 60 + 60]; y = y[np.isfinite(y)]
                    if len(y): bar[m] = y.max(), y.min(), y[-1]
            q.append(dict(b=b, rr=t["rr"], i=i, o=o, K=t["strike"], entry_at=t["t_in"], e=t["entry"],
                          expiry=t["expiry"], ret=t["ret_pct"] - .5, why=t["reason"],
                          f=facts(*A.T, i // 60, t["rr"]), bar=bar))
    return d, (D.get("apex_edge") or {}).get("trades", [{}])[0].get("dte_in") == 0 if (D.get("apex_edge") or {}).get("trades") else False, sorted(q, key=lambda x: x["i"])
if __name__ == "__main__":
    part = sys.argv[1]
    J = [j for j in map(json.loads, open(R + "live23dec/M/out2/hist.jsonl", encoding="utf-8")) if j["day"] < "2026-10-17" and "skip" not in j]
    Rd = [d for d in (os.path.basename(f)[4:14] for f in sorted(glob.glob(R + "itm5dec/out/opt_*.npz"))) if d >= "2026-11-09" and os.path.exists(R + f"../data/paper/{d}.json")]
    with Pool(5) as P: v = P.map(older, J, chunksize=6) if part == "older" else P.map(recent, Rd, chunksize=1)
    pickle.dump(v, open(R + f"box1jan/{part}.pkl", "wb")); print(part, len(v), sum(len(x[2]) for x in v), "no facts", sum(x["f"] is None for y in v for x in y[2]), v[0][0], v[-1][0])
