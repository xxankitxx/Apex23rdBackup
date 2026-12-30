"""The live pair's saved trades on 471 older sessions (14 Nov 2024 to 16 Oct 2026, research/live23dec/M), repriced on real one-minute option bars
under the same exits and stop-for-the-day rules. Target and stop touched in the same minute = the stop. 0.51 % costs. No replay."""
import sys, json, sqlite3, numpy as np, collections, re
sys.path.insert(0, "D:/ApexOptions/research/windays30dec"); R = "D:/ApexOptions/research/"
src = open(R + "windays30dec/search.py", encoding="utf-8").read(); exec(src[src.index("DR = ["):src.index("def table(name)")])
bs = open(R + "windays30dec/build.py", encoding="utf-8").read(); exec("EX = " + bs[bs.index('{"own"'):bs.index("NX = list")].replace("\nfor", "\nfor", 1)); NX = list(EX)
m = open(R + "live23dec/M/sim.py", encoding="utf-8").read(); DB = re.search(r"^DB\s*=\s*(.+)$", m, re.M).group(1); DB = eval(DB.split("#")[0]) if not DB.startswith("f") else eval(DB)
def exits(bar, i, o, e0, ret):                               # strict: a stop sells at the worse of the stop and that minute's close; a target must be passed by 0.5 %
    a = i // 60 + 1; z = max(a, o // 60); H = 100 * (bar[:, 0] / e0 - 1); L = 100 * (bar[:, 1] / e0 - 1); C = 100 * (bar[:, 2] / e0 - 1); out = []
    for tg, s, f, lv, ig in EX.values():
        r, e = ret, o; got = False; on = False
        for k in range(a, 370 if ig else z):
            if not np.isfinite(H[k]): continue
            if s and L[k] <= -s: r, e, got = min(-s, C[k]), k * 60 + 59, True; break
            if on and L[k] <= lv + FEE: r, e, got = min(lv + FEE, C[k]), k * 60 + 59, True; break
            if tg and H[k] >= tg + FEE + .5: r, e, got = tg + FEE, k * 60 + 59, True; break
            if f and H[k] >= f: on = True
        if ig and not got:
            v = C[a:371]; v = v[np.isfinite(v)]; r, e = (float(v[-1]) if len(v) else ret), 370 * 60
        out.append((r - FEE, e))
    return out
FEE = .51
def bars(con, exp, k, r, d):
    bar = np.full((375, 3), np.nan); op = {}
    for ts, o, h, l, c in con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?", (exp, k, r, d + " 09:15", d + " 15:30")):
        m = int(ts[11:13]) * 60 + int(ts[14:16]) - 555
        if 0 <= m < 375: bar[m] = h, l, c; op[m] = o
    return bar, op
def oneday(j):
    import zlib
    con = sqlite3.connect(DB, uri=True); d = j["day"]; q = []; v = []; rng = np.random.default_rng(zlib.crc32(d.encode())); mem = {}
    get = lambda k, r: mem.setdefault((k, r), None) or mem.__setitem__((k, r), bars(con, j["exp"], k, r, d)) or mem[(k, r)]
    for n, b in enumerate(("apex_edge", "spot_orb45")):
        for t in j.get(b + ":path") or []: q.append((t["i"], n, exits(get(t["K"], "call" if t["rr"] == "CE" else "put")[0], t["i"], t["o"], t["e"], t["ret"])))
    sp = {int(t[11:13]) * 60 + int(t[14:16]) - 555: c for t, c in con.execute("select ts,c from bars where kind='spot' and interval='1minute' and expiry='' and strike=0 and right='' and ts between ? and ?", (d + " 09:15", d + " 15:30"))}
    for _ in range(12):
        m = int(rng.integers(10, 330)); r = ("call", "put")[int(rng.integers(2))]
        if m - 1 not in sp: continue
        bar, op = get(float(round(sp[m - 1] / 50) * 50), r); e = op.get(m)
        if e and e > 5: v.append((m * 60, 0, exits(bar, m * 60 - 1, m * 60 + 1800, e, 0.)))
    return d, j["exp"], q, v
if __name__ == "__main__":
    from multiprocessing import Pool
    J = [j for j in map(json.loads, open(R + "live23dec/M/out2/hist.jsonl", encoding="utf-8")) if j["day"] < "2026-10-17" and "skip" not in j]
    with Pool(5) as P: Z = P.map(oneday, J, chunksize=8)
    rows = {z[0]: z[2] for z in Z}; wk = {z[0]: z[1] for z in Z}; coin = {z[0]: z[3] for z in Z}
    D = sorted(rows); print(len(D), "sessions", D[0], D[-1], sum(len(q) for q in rows.values()), "trades of the two books")
    def res(sel=lambda d: True, days=D):
        M = np.full((len(NX), 10, len(days)), np.nan)
        for x, d in enumerate(days):
            if sel(d):
                for e in range(len(NX)): M[e, :, x] = rules(walk([(i, n, o[e][1], o[e][0]) for i, n, o in rows[d]]))
        return M
    def ln(v): w = (v > 0).sum(); l = (v <= 0).sum(); return f"won {w:3} lost {l:3} silent {len(v)-w-l:3} ({100*w/max(1,w+l):3.0f} % of days traded won) | Rs lakh {np.nansum(v)/100:+7.2f} | average winning day {v[v>0].mean():+5.1f} losing day {v[v<=0].mean():+6.1f} | worst {np.nanmin(v):+6.1f}"
    M = res(); W_ = (M > 0).sum(-1); 
    print("as it trades today        ", ln(M[0, 0]))
    print("\nMOST WINNING DAYS over the older two years"); o = np.dstack(np.unravel_index(np.argsort(-(W_ - 1e-6 * 0)).ravel(), W_.shape))[0]
    for e, g in sorted(((e, g) for e in range(len(NX)) for g in range(10)), key=lambda q: -W_[q])[:12]: print(f"{NX[e]:24} {DR[g]:28}", ln(M[e, g]))
    print("\nMOST MONEY"); mo = np.nansum(M, -1)
    for e, g in sorted(((e, g) for e in range(len(NX)) for g in range(10)), key=lambda q: -mo[q])[:8]: print(f"{NX[e]:24} {DR[g]:28}", ln(M[e, g]))
    print("\nsettings with a profit:", int((mo > 0).sum()), "of", mo.size, "| with 80 %+ winning days:", int((W_ / np.isfinite(M).sum(-1) >= .8).sum()), "| both:", int(((mo > 0) & (W_ / np.isfinite(M).sum(-1) >= .8)).sum()), "| 60 %+ and a profit:", int(((mo > 0) & (W_ / np.isfinite(M).sum(-1) >= .6)).sum()))
    np.savez(R + "windays30dec/older.npz", M=M, days=np.array(D), ex=np.array(NX), dr=np.array(DR))

    print("\nONE TRADE A DAY, first signal of the pair, against a random at-the-money buy the same days (average of 12)")
    hh = len(D) // 2
    for e in [k for k, x in enumerate(EX.values()) if x[4]] + [NX.index("own")]:
        v = M[e, 1]; c = np.array([np.mean([x[2][e][0] for x in coin[d]]) if coin[d] else np.nan for d in D]); cw = np.mean([x[2][e][0] > 0 for d in D for x in coin[d]]); i = np.random.default_rng(1).integers(0, len(D), (4000, len(D))); q = np.nanmean(np.nan_to_num(v)[i], 1); df = np.nanmean((np.nan_to_num(v) - np.nan_to_num(c))[i], 1)
        x = np.array([W2 for W2 in (wk[d] == d for d in D)])
        print(f"{NX[e]:22} pair won {100*np.nanmean(v>0):3.0f} % of days, {np.nanmean(v):+.2f} a day (range {np.percentile(q,5):+.2f} to {np.percentile(q,95):+.2f}), halves {np.nanmean(v[:hh]):+.2f} {np.nanmean(v[hh:]):+.2f} | " + ("" if NX[e]=="own" else f"random won {100*cw:3.0f} %, {np.nanmean(c):+.2f} a day; pair better by {np.percentile(df,5):+.2f} to {np.percentile(df,95):+.2f} | ") + f"expiry {np.nanmean(v[x]):+.2f} other {np.nanmean(v[~x]):+.2f}")
