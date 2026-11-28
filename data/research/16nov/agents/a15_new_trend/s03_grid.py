"""s03: the yard-stick. (a) each session's shape and when the live account was idle; (b) the grid of trades bought at
every minute 10:00-14:45 with the plain exit ladder, checked against the real play loop on the s02 trades;
(c) what a blind buy and a "buy the direction of the day so far" earn, in all minutes and in the account's idle minutes.
Saves out_s03_grid.pkl."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import numpy as np
import runlib as R
import gridlib as GL
import slim
from runlib import lab


def hm(i):
    m = 555 + int(i) // 60
    return f"{m // 60:02d}:{m % 60:02d}"


base = R.base_account()
G = GL.build()
occ = {}
print("(a) the sessions: smoothed forward; the live account's trades")
for day in slim.days():
    D, L = slim.load(day)
    fs = GL.ema(L.fwd)
    ok = np.isfinite(fs)
    o = fs[ok][0]
    ih, il = int(np.nanargmax(fs)), int(np.nanargmin(fs))
    c = fs[ok][-1]
    tr = base[day]["trades"]
    iv = [(int(t["t_in"] - L.t_open), int(t["t_out"] - L.t_open)) for t in tr]
    occ[day] = iv
    busy = np.zeros(GL.N, bool)
    for a, b in iv:
        busy[a:b + 1] = True
    G[day]["busy"] = busy[G[day]["rows"]]
    path = np.nansum(np.abs(np.diff(fs[::300])))
    print(f"  {day} {'EXP' if L.dte0 else '   '} open {o:.0f}  high {fs[ih]:.0f} at {hm(ih)}  low {fs[il]:.0f} at {hm(il)}  close {c:.0f} "
          f"({c - o:+.0f}, range {fs[ih] - fs[il]:.0f}, er {abs(c - o) / path:.2f})  at 10:15 {fs[3600] - o:+.0f}  12:00 {fs[9900] - o:+.0f}  "
          f"14:00 {fs[17100] - o:+.0f} | live {len(tr)} trades {base[day]['ret_day_pct']:+.0f} %, busy {busy[2700:19800].mean() * 100:.0f} % of 10:00-14:45")
    print("        live trades: " + " ".join(f"{hm(a)}-{hm(b)}{t['rr'][0]}{t['ret_pct']:+.0f}" for (a, b), t in zip(iv, tr)))
    del D, L

print("\n(b) the grid walker against fastlab's own play loop (the 82 trades of s02)")
res = R.load("out_s02_v1.pkl")
bad = n = 0
for name, by_day in res.items():
    for day, trs in by_day.items():
        if not trs:
            continue
        D, L = slim.load(day)
        fs = GL.ema(L.fwd)
        for t in trs:
            w = GL.walk(L, fs, D["black"], t["i_in"] - 1, t["side"])
            n += 1
            if w is None or abs(w["ret"] - t["ret"]) > 1e-6 or w["i_out"] != t["i_out"]:
                bad += 1
                print("   differs:", name, day, t["t_in"], t["side"], round(t["ret"], 2), t["why"], "| walk", None if w is None else (round(w["ret"], 2), w["why"], w["i_out"], t["i_out"]))
        del D, L
print(f"   {n} trades compared, {bad} differ")

print("\n(c) the grid: mean % of a trade bought at a given minute (10:00-14:45), plain ladder")


def cell(v):
    v = v[np.isfinite(v)]
    return f"{len(v):5d} tr {np.mean(v):+5.2f} % ({100 * np.mean(v > 0):3.0f} % win)" if len(v) else "    0 tr"


rows = []
for day, g in G.items():
    r = g["ret"]
    d = np.where(g["mv_open"] > 0, 0, 1)
    with_ = r[np.arange(len(r)), d]
    against = r[np.arange(len(r)), 1 - d]
    rows.append((day, g, with_, against))
for label, sel in (("all 12", lambda d, g: True), ("normal 8", lambda d, g: not g["dte0"]), ("expiry 4", lambda d, g: g["dte0"])):
    for tag, msk in (("all minutes", lambda g: np.ones(len(g["rows"]), bool)), ("account idle", lambda g: ~g["busy"]), ("account busy", lambda g: g["busy"])):
        ce = np.concatenate([g["ret"][msk(g), 0] for d, g, w, a in rows if sel(d, g)])
        pe = np.concatenate([g["ret"][msk(g), 1] for d, g, w, a in rows if sel(d, g)])
        w_ = np.concatenate([w[msk(g)] for d, g, w, a in rows if sel(d, g)])
        a_ = np.concatenate([a[msk(g)] for d, g, w, a in rows if sel(d, g)])
        print(f"  {label:<9} {tag:<13} CE {cell(ce)} | PE {cell(pe)} | WITH the day {cell(w_)} | AGAINST {cell(a_)}")
print("\n  with the day's direction (side of the open), by session, account idle minutes only / all minutes:")
for day, g, w, a in rows:
    i_ = ~g["busy"]
    print(f"  {day} {'EXP' if g['dte0'] else '   '} idle: with {cell(w[i_])} against {cell(a[i_])} | all: with {cell(w)} against {cell(a)}")
print("\n  with the day's direction by hour (all 12 sessions; idle minutes):")
for h0 in range(45, 330, 60):
    ws, as_ = [], []
    for day, g, w, a in rows:
        m = (g["rows"] // 60 >= h0) & (g["rows"] // 60 < h0 + 60) & ~g["busy"]
        ws.append(w[m]); as_.append(a[m])
    print(f"  {hm(h0 * 60)}-{hm((h0 + 60) * 60)}  with {cell(np.concatenate(ws))} | against {cell(np.concatenate(as_))}")
R.save(dict(G=G, occ=occ), "out_s03_grid.pkl")
