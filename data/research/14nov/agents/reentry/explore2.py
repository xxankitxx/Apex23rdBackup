"""reentry exploration 2 (FOUND split only, normal days): the 'extension after exit' trigger on a finer grid, from the
exit level (ext_k) and from the base trade's best (dd_r), first hit within 3600 s of the exit, both sides."""
import sys, time
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\reentry")
import numpy as np, pandas as pd
import explore1 as E1                       # installs the realiv memo
import arena, lab1s, gen_champion

KS = (0.10, 0.15, 0.20, 0.25, 0.30, 0.40)
RS = (0.30, 0.40, 0.50, 0.60)


def main(split="found", typs=("normal",)):
    rows = []; t0 = time.time()
    for n, day in enumerate(arena.sessions(split)):
        typ = "expiry" if arena.is_expiry(day) else "normal"
        if typ not in typs or (typ == "expiry" and not arena.has_wx(day)):
            continue
        ctx = arena.context(day)
        if ctx is None:
            continue
        D, X = ctx["D"], ctx["X"]; fs = D["fs"]; em = ctx["meta"]["em"] or np.nan
        P = arena.EXP if D["dte0"] else arena.NORM
        bases = {"champ": arena.run_day(ctx, gen_champion.signals(ctx)), "fade": arena.run_day(ctx, E1.fade_sigs(D))}
        for bname, BT in bases.items():
            for k, b in enumerate(BT):
                sg = 1.0 if b["side"] == "CE" else -1.0
                ii, io = b["i_in"], b["i_out"]
                nxt = BT[k + 1]["i_in"] if k + 1 < len(BT) else 10 ** 9
                best = np.nanmax(sg * fs[ii - 1:io]); ref_out = sg * fs[io]
                j1 = min(io + 3600, P["t1"])
                if j1 <= io:
                    continue
                p = sg * fs[io:j1 + 1]
                cand = [(f"ext{int(100*k_)}", p <= ref_out - k_ * em) for k_ in KS] + [(f"dd{int(100*r)}", p <= best - r * em) for r in RS]
                for lab, m in cand:
                    w = np.flatnonzero(m)
                    if not len(w):
                        continue
                    i = io + int(w[0])
                    f = fs[i]
                    feat = dict(day=day, typ=typ, base=bname, bside=b["side"], bwhy=b["why"], bret=b["ret"], bpeak=b["peak"],
                                bhold=b["hold_s"], b_iin=ii, b_iout=io, nxt=nxt, trig=lab, i=i, since=i - io, em=em,
                                rev=(best - sg * f) / em, mom300=sg * X["mom300"][i], mom1200=sg * X["mom1200"][i],
                                er300=X["er300"][i], minute=i // 60)
                    for rs, side in (("same", b["side"]), ("opp", E1.OPP[b["side"]])):
                        T = arena.run_day(ctx, [(i, side, "re")])
                        if T:
                            t = T[0]
                            rows.append(dict(feat, rside=rs, ret=t["ret"], why=t["why"], hold=t["hold_s"], peak=t["peak"], r_iout=t["i_out"]))
        if n % 20 == 0:
            print(n, day, len(rows), round(time.time() - t0), flush=True)
    R = pd.DataFrame(rows)
    R.to_parquet(rf"D:\ApexOptions\data\research\14nov\agents\reentry\explore2_{split}.parquet")
    print("done", len(R), round(time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "found")
