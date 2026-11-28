"""reentry exploration (FOUND split only): after each base trade (the champion's own, and the fade union), price a
re-entry at fixed delays and at path events after the exit, both sides, through arena.run_day (the harness's own
pricing and ladder). Features are read at the re-entry decision second only (rows <= i)."""
import sys, time, functools
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s, fam, gen_champion

_r = arena.realiv_series
_memo = {}
def _rv(D, K, side):                       # memo only (identical result), exploration speed
    k = (D["day"], K, side)
    if k not in _memo:
        if len(_memo) > 200: _memo.clear()
        _memo[k] = _r(D, K, side)
    return _memo[k]
arena.realiv_series = _rv

DELAYS = (0, 60, 180, 300, 600, 900, 1500, 2400)
OPP = {"CE": "PE", "PE": "CE"}


def fade_sigs(D):
    s = lab1s.sig_fade(D, 20, 0.6) + lab1s.sig_fade(D, 60, 0.7)
    return sorted(s)


def one(T, D, i):
    return T[0] if T else None


def main(split="found"):
    rows = []
    t0 = time.time()
    days = arena.sessions(split)
    for n, day in enumerate(days):
        typ = "expiry" if arena.is_expiry(day) else "normal"
        if typ == "expiry" and not arena.has_wx(day):
            continue
        ctx = arena.context(day)
        if ctx is None:
            continue
        D, X = ctx["D"], ctx["X"]; fs = D["fs"]; em = ctx["meta"]["em"] or np.nan
        P = arena.EXP if D["dte0"] else arena.NORM
        bases = {"champ": arena.run_day(ctx, gen_champion.signals(ctx)), "fade": arena.run_day(ctx, fade_sigs(D))}
        for bname, BT in bases.items():
            for k, b in enumerate(BT):
                sg = 1.0 if b["side"] == "CE" else -1.0
                ii, io = b["i_in"], b["i_out"]
                nxt = BT[k + 1]["i_in"] if k + 1 < len(BT) else 10 ** 9
                seg = sg * fs[ii - 1:io]
                best = np.nanmax(seg); worst = np.nanmin(seg)
                ref_in = sg * fs[ii - 1]; ref_out = sg * fs[io]
                cand = [(f"d{d}", io + d) for d in DELAYS]
                # path events within 1800 s of the exit
                j1 = min(io + 1800, P["t1"])
                if j1 > io:
                    p = sg * fs[io:j1 + 1]
                    for lab, m in (("reclaim0", p >= ref_in), ("reclaim10", p >= ref_in + 10),
                                   ("newbest0", p > best), ("newbest10", p > best + 10),
                                   ("ext10", p <= ref_out - 0.10 * em), ("ext20", p <= ref_out - 0.20 * em),
                                   ("ext30", p <= ref_out - 0.30 * em),
                                   ("bounce10", p >= ref_out + 0.10 * em), ("bounce20", p >= ref_out + 0.20 * em)):
                        w = np.flatnonzero(m)
                        if len(w):
                            cand.append((lab, io + int(w[0])))
                for lab, i in cand:
                    if i > P["t1"] or i >= arena.N - 5:
                        continue
                    f = fs[i]
                    feat = dict(day=day, typ=typ, dte=D["dte"], base=bname, bside=b["side"], bwhy=b["why"], bret=b["ret"],
                                bpeak=b["peak"], bhold=b["hold_s"], b_iin=ii, b_iout=io, nxt=nxt, trig=lab, i=i,
                                since=i - io, em=em, mv_exit=(sg * f - ref_out), mv_entry=(sg * f - ref_in),
                                to_best=(sg * f - best), to_worst=(sg * f - worst),
                                mom300=sg * X["mom300"][i], mom1200=sg * X["mom1200"][i], mom3600=sg * X["mom3600"][i],
                                er300=X["er300"][i], er1200=X["er1200"][i], minute=i // 60)
                    for rs, side in (("same", b["side"]), ("opp", OPP[b["side"]])):
                        T = arena.run_day(ctx, [(i, side, "re")])
                        if not T:
                            continue
                        t = T[0]
                        rows.append(dict(feat, rside=rs, side=side, ret=t["ret"], why=t["why"], hold=t["hold_s"],
                                         peak=t["peak"], r_iin=t["i_in"], r_iout=t["i_out"], price=t["price"]))
        if n % 10 == 0:
            print(n, day, len(rows), round(time.time() - t0), flush=True)
    R = pd.DataFrame(rows)
    R.to_parquet(rf"D:\ApexOptions\data\research\14nov\agents\reentry\explore1_{split}.parquet")
    print("done", len(R), round(time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "found")
