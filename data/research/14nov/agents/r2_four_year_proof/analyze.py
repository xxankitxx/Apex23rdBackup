"""analyze: calibration (found), the four-year table per family and quarter, the time-of-day buckets."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import port, arena, lab1s

OUT = port.HERE
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400); pd.set_option("display.max_columns", 40)
M = lab1s.meta()


def found_daylist(typ):
    days = arena.sessions("found")
    return [d for d in days if d in M and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def pre_daylist(typ):
    return [d for d in port.pre_days() if bool(M[d]["dte0"]) == (typ == "expiry")]


def st(T, days, off=0.0):
    if T is None or not len(T):
        return arena.stats(T, days)
    T = T.copy()
    T["ret"] = T["ret"] - off
    return arena.stats(T, days)


def dayser(T, days, off=0.0):
    if not len(T):
        return pd.Series(0.0, index=days)
    T = T[T.day.isin(days)]
    return T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + (r.to_numpy() - off) / 100) - 1)).reindex(days).fillna(0.0)


def calibration(F):
    out = []
    for v, g in F.groupby("variant"):
        for typ in ("normal", "expiry"):
            dl = found_daylist(typ)
            r = dict(variant=v, days=typ, n_days=len(dl))
            for arm in "ABSC":
                x = g[(g.arm == arm) & g.day.isin(dl)]
                s = arena.stats(x, dl)
                r[f"{arm}_n"] = s.get("trades", 0); r[f"{arm}_pt"] = s.get("per_trade"); r[f"{arm}_ds"] = s.get("day_sum"); r[f"{arm}_t"] = s.get("t")
            a = g[(g.arm == "A") & g.day.isin(dl)]; c = g[(g.arm == "C") & g.day.isin(dl)]
            b = g[(g.arm == "B") & g.day.isin(dl)]; sn = g[(g.arm == "S") & g.day.isin(dl)]
            if len(a) and len(c):
                ka = a.set_index(["day", "i_in", "side"]).ret; kc = c.set_index(["day", "i_in", "side"]).ret
                ka = ka[~ka.index.duplicated()]; kc = kc[~kc.index.duplicated()]
                ks = sn.set_index(["day", "i_in", "side"]).ret; ks = ks[~ks.index.duplicated()]
                kb = b.set_index(["day", "i_in", "side"]).ret; kb = kb[~kb.index.duplicated()]
                j = ka.index.intersection(kc.index)
                r["match_AC"] = round(len(j) / max(len(ka), 1), 2)
                r["paired_C_minus_A"] = round(float((kc[j] - ka[j]).mean()), 2) if len(j) else np.nan
                jb = ka.index.intersection(kb.index)
                r["paired_B_minus_A"] = round(float((kb[jb] - ka[jb]).mean()), 2) if len(jb) else np.nan
                js = ks.index.intersection(kc.index)
                r["paired_C_minus_S"] = round(float((kc[js] - ks[js]).mean()), 2) if len(js) else np.nan
                r["match_SC"] = round(len(js) / max(len(ks), 1), 2)
                da, dc = dayser(a, dl), dayser(c, dl)
                r["daycorr_AC"] = round(float(np.corrcoef(da, dc)[0, 1]), 2) if da.std() > 0 and dc.std() > 0 else np.nan
                r["pt_C_minus_A"] = round(c.ret.mean() - a.ret.mean(), 2)
            out.append(r)
    return pd.DataFrame(out)


def quarters(T, days, off):
    q = pd.Series({d: str(pd.Period(d, "Q")) for d in days})
    rows = []
    for qq, dd in q.groupby(q):
        s = st(T[T.day.isin(dd.index)], list(dd.index), off)
        rows.append(dict(q=qq, n_days=len(dd), trades=s.get("trades", 0), per_trade=s.get("per_trade"), day_sum=s.get("day_sum", 0.0), t=s.get("t")))
    return pd.DataFrame(rows)


def fouryear(P, offs):
    rows = []; QT = {}
    C = P[P.variant == "champion"]
    for v, g in P.groupby("variant"):
        for typ in ("normal", "expiry"):
            dl = pre_daylist(typ)
            x = g[g.day.isin(dl)]
            if not len(x):
                continue
            off = offs.get(typ, 0.5)
            raw = st(x, dl); cal = st(x, dl, off)
            Q = quarters(x, dl, off); QT[(v, typ)] = Q
            yy = {}
            for y in ("2023", "2024"):
                dy = [d for d in dl if d[:4] == y]
                yy[y] = st(x[x.day.isin(dy)], dy, off)
            r = dict(variant=v, days=typ, n_days=len(dl), trades=raw["trades"], per_day=raw.get("per_day"), winners=raw.get("winners"),
                     pt_raw=raw.get("per_trade"), ds_raw=raw.get("day_sum"), t_raw=raw.get("t"),
                     pt_cal=cal.get("per_trade"), ds_cal=cal.get("day_sum"), t_cal=cal.get("t"), worst=cal.get("worst_day"),
                     q_pos=f"{int((Q.day_sum > 0).sum())}/{len(Q)}", q_pos_frac=round(float((Q.day_sum > 0).mean()), 2),
                     ds2023=yy["2023"].get("day_sum"), t2023=yy["2023"].get("t"), ds2024=yy["2024"].get("day_sum"), t2024=yy["2024"].get("t"))
            if v != "champion":
                Ct = C[C.day.isin(dl)]
                both = arena.pool(Ct.assign(ret=Ct.ret - off), x.assign(ret=x.ret - off)) if len(Ct) else x.assign(ret=x.ret - off)
                sc, sb = arena.stats(Ct.assign(ret=Ct.ret - off), dl), arena.stats(both, dl)
                r["champ_ds_cal"] = sc.get("day_sum"); r["pooled_ds_cal"] = sb.get("day_sum"); r["pooled_gain_cal"] = round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1)
                r["pooled_t_cal"] = sb.get("t")
            rows.append(r)
    return pd.DataFrame(rows), QT


def buckets(B, split, offs):
    rows = []
    for (v, bn, arm), g in B.groupby(["variant", "bucket", "arm"]):
        for typ in ("normal", "expiry"):
            dl = pre_daylist(typ) if split == "pre" else found_daylist(typ)
            x = g[g.day.isin(dl)]
            off = offs.get(typ, 0.5) if arm == "C" else 0.0
            s = st(x, dl, off)
            r = dict(variant=v, bucket=bn, arm=arm, days=typ, trades=s.get("trades", 0), per_trade=s.get("per_trade"), winners=s.get("winners"),
                     day_sum=s.get("day_sum"), t=s.get("t"))
            if split == "pre":
                for y in ("2023", "2024"):
                    dy = [d for d in dl if d[:4] == y]
                    sy = st(x[x.day.isin(dy)], dy, off)
                    r[f"pt{y}"] = sy.get("per_trade"); r[f"t{y}"] = sy.get("t")
                Q = quarters(x, dl, off); r["q_pos"] = f"{int((Q.day_sum > 0).sum())}/{len(Q)}"
            rows.append(r)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    F = pd.read_parquet(os.path.join(OUT, "trades_found.parquet"))
    K = calibration(F)
    K.to_csv(os.path.join(OUT, "calibration_found.csv"), index=False)
    print("CALIBRATION on found (A arena, B model, S snapped+model, C 1-minute port)"); print(K.to_string(index=False))
    offs = {}
    for typ in ("normal", "expiry"):
        k = K[(K.days == typ) & (K.variant != "champion")]
        w = k.A_n.fillna(0)
        offs[typ] = round(float(np.nansum(k.pt_C_minus_A * w) / max(w.sum(), 1)), 2)
    offs["normal"] = max(offs["normal"], 0.5); offs["expiry"] = max(offs["expiry"], 0.5)
    print("haircut per trade (C optimism over the arena, trade-weighted, at least 0.5):", offs)
    json.dump(offs, open(os.path.join(OUT, "haircut.json"), "w"))
    if os.path.exists(os.path.join(OUT, "trades_pre.parquet")):
        P = pd.read_parquet(os.path.join(OUT, "trades_pre.parquet"))
        assert P.day.max() < port.HOLD0
        R, QT = fouryear(P, offs)
        R.to_csv(os.path.join(OUT, "fouryear.csv"), index=False)
        print("\nFOUR-YEAR PORT, sessions 2022-11-30 .. 2024-11-13 (cal = minus the haircut per trade)"); print(R.to_string(index=False))
        qq = []
        for (v, typ), Q in QT.items():
            qq.append(Q.assign(variant=v, days=typ))
        Qa = pd.concat(qq); Qa.to_csv(os.path.join(OUT, "fouryear_quarters.csv"), index=False)
        print("\nper quarter day_sum (calibrated)")
        print(Qa.pivot_table(index=["variant", "days"], columns="q", values="day_sum").round(0).to_string())
        B = pd.read_parquet(os.path.join(OUT, "buckets_pre.parquet"))
        BR = buckets(B, "pre", offs); BR.to_csv(os.path.join(OUT, "buckets_pre.csv"), index=False)
        print("\nTIME-OF-DAY, pre-holdout (calibrated per_trade)")
        print(BR.pivot_table(index=["days", "variant"], columns="bucket", values="per_trade").round(2).to_string())
        print(BR.pivot_table(index=["days", "variant"], columns="bucket", values="t").round(1).to_string())
    if os.path.exists(os.path.join(OUT, "buckets_found.parquet")):
        BF = pd.read_parquet(os.path.join(OUT, "buckets_found.parquet"))
        BFR = buckets(BF, "found", offs); BFR.to_csv(os.path.join(OUT, "buckets_found.csv"), index=False)
        print("\nTIME-OF-DAY, found (A arena / C port calibrated) per_trade")
        print(BFR.pivot_table(index=["days", "variant", "arm"], columns="bucket", values="per_trade").round(2).to_string())
