"""Task M, separate table: sessions with NO real option bars (15 Nov 2022 to 13 Nov 2024). Same rules (sim.play), but
- the index has only minute bars: seconds are drawn open-low-high-close in a rising minute, open-high-low-close in a falling one;
- option prices are MODELLED: Black-76, volatility = the real India VIX of that minute x a factor by days to expiry
  (and hour on expiry day), fitted once on the real option bars of every third session 14 Nov 2024 to 16 Oct 2026.
Fixed before any result. py -3.13 model.py fit | check | run    check = every 5th real-bar session, to compare with hist"""
import sys, os, json, time, sqlite3, datetime as dt
A = sys.argv[1]; sys.argv = ["sim.py"]
import sim
from sim import *
from apex.fastlab import b76
FP = os.path.join(OUT, "iv_factor.json")
con = sqlite3.connect(DB, uri=True); EXP = dict(con.execute("select day, expiry from expiries").fetchall())
v = pd.read_sql_query("select ts,c from bars where kind='vix' and interval='1minute'", con); con.close()
v["day"] = v.ts.str[:10]; v["m"] = v.ts.str[11:13].astype(int) * 60 + v.ts.str[14:16].astype(int) - 555
VIX = {d: g for d, g in v[(v.m >= 0) & (v.m < NB)].groupby("day")}
SES = sorted(d for d, g in tab("spot").items() if len(g) >= 300)

def expiry(day):
    if day in EXP: return EXP[day]
    d = dt.date.fromisoformat(day); e = d + dt.timedelta((3 - d.weekday()) % 7)          # Thursday weeklies to Aug 2025
    if e.isoformat() in SES or e.isoformat() > SES[-1]: return e.isoformat()
    while e > d and e.isoformat() not in SES: e -= dt.timedelta(1)
    return e.isoformat()
def left(day, e): return min(sum(day < x <= e for x in SES), 5)
def key(n, m): return f"0:{min(m // 60, 5)}" if n == 0 else str(n)
def vixm(day):
    g = VIX.get(day)
    if g is None or len(g) < 200: return None
    a = np.full(NB, np.nan); a[g.m.to_numpy()] = g.c.to_numpy(float); a = ff(a); a[~np.isfinite(a)] = a[np.isfinite(a)][0]
    return a

def fit():
    R = {}
    for day in [d for d in sorted(tab("opt")) if d < "2026-10-19"][::3]:
        if day not in SES or vixm(day) is None: continue
        og = tab("opt")[day]; e = og.expiry.min(); sp = mbar(tab("spot")[day])[3]; vx = vixm(day); n = left(day, e)
        B = {(float(k), r): mbar(g)[3] for (k, r), g in og.groupby(["strike", "right"])}
        for m in (20, 50, 80, 110, 140, 170, 200, 230, 260, 290, 320):
            ks = sorted({k for k, r in B if (k, "call") in B and (k, "put") in B}, key=lambda k: abs(k - sp[m]))[:2]
            for k in ks:
                c, p = B[(k, "call")][m], B[(k, "put")][m]
                if not (c == c and p == p): continue
                T = years_to_expiry(e, dt.datetime.fromisoformat(day + "T09:15:00").replace(tzinfo=IST) + dt.timedelta(minutes=m + 1)); F = k + c - p
                iv = float(iv_of(F, k, T, np.array([c]), True)[0])
                if iv == iv: R.setdefault(key(n, m), []).append(iv * 100 / vx[m])
    json.dump({k: [round(float(np.median(x)), 4), len(x)] for k, x in sorted(R.items())}, open(FP, "w")); print(open(FP).read())

def load_model(day, fac):
    vx = vixm(day)
    if vx is None: return "no VIX"
    o, h, l, c = mbar(tab("spot")[day])
    if not np.isfinite(o[0]): return "index starts late"
    w = np.arange(60); up = (c >= o)[:, None]
    P1 = np.where(up, l[:, None], h[:, None]); P2 = np.where(up, h[:, None], l[:, None]); O, C = o[:, None], c[:, None]
    S = np.where(w <= 20, O + (P1 - O) * w / 20, np.where(w <= 40, P1 + (P2 - P1) * (w - 20) / 20, P2 + (C - P2) * (w - 40) / 19)).ravel()
    e = expiry(day); n = left(day, e); iv = np.repeat([vx[m] / 100 * fac[key(n, m)][0] for m in range(NB)], 60)
    t = (dt.datetime.fromisoformat(e + "T15:30:00") - dt.datetime.fromisoformat(day + "T09:15:00")).total_seconds()
    T = np.maximum(t - np.arange(NB * 60), 600.0 if n == 0 else 60.0) / (365 * 86400.0)
    ks = np.arange(np.floor(l.min() / 50) * 50 - 250, h.max() + 300, 50.0); bars, secs = {}, {}
    for k in ks:
        for rr in ("CE", "PE"):
            x = np.round(np.maximum(b76(S, k, T, iv, rr == "CE"), .05) / .05) * .05; q = x.reshape(NB, 60)
            secs[(k, rr)] = x; bars[(k, rr)] = np.stack([q[:, 0], q.max(1), q.min(1), q[:, -1]])
    return finish(Sess(), day, e, np.r_[S, S[-1]], bars, secs, prior_hist(day))

if A == "fit": fit(); sys.exit()
fac = json.load(open(FP)); path = os.path.join(OUT, "model_%s.jsonl" % A)
done = {json.loads(x)["day"] for x in open(path)} if os.path.exists(path) else set()
days = [d for d in SES if d < "2024-11-14"][::-1] if A == "run" else [d for d in sorted(tab("opt")) if d < "2026-10-19" and d in SES][::5]
for day in days:
    if day in done: continue
    t0 = time.time()
    try: s = load_model(day, fac)
    except Exception as ex: s = f"error {type(ex).__name__}: {ex}"
    if isinstance(s, str): row = dict(day=day, skip=s)
    else:
        C = context(s); row = dict(day=day, exp=s.exp, nk=len(s.ks))
        for m in ("path", "pess"):
            for bn in BOOKS: row[f"{bn}:{m}"] = play(s, bn, C, m)[0]
    open(path, "a").write(json.dumps(row) + "\n"); print(day, row.get("skip") or [len(row[f"{x}:path"]) for x in BOOKS], round(time.time() - t0, 1), flush=True)
