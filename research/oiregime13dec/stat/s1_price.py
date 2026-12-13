"""Step 1: the index described from F alone (no open interest anywhere in this file).

    py -3.13 research/oiregime13dec/stat/s1_price.py

A. RETROSPECTIVE (non-causal, the "truth" to explain): zig-zag pivots of F with reversal size theta_d = C_TH x s_d
   (s_d = 1.4826 x median |one-minute change| of that day), a leg of at least K_TR x theta_d is a TREND, runs of
   shorter legs are merged into one RANGE segment.  -> price_segments.csv
B. CAUSAL: z_t = r_t / sigma_t with sigma_t = clock shape (discovery days) x EWMA day level (known at t-1);
   two-sided Page CUSUM on z with entry h, exit h_x, reference k chosen on discovery days against A;
   Gaussian HMM on z (1..4 states, chosen by held-out likelihood on discovery folds), filtered.  -> price_causal.parquet
C. Benchmark: the same procedures on days whose one-minute changes are shuffled (a random walk with that day's changes).
"""
import itertools
from lib import *
from hmm import GHMM

C_TH, K_TR = 6.0, 2.0          # frozen after looking at discovery days only (variants tried are printed below)
HALF = 120.0                    # EWMA half-life of the day level of variance, minutes


def zigzag(F, theta):
    """pivot indices of a zig-zag with reversal size theta (first pivot = 0, last = len-1)"""
    n = len(F); piv = [0]; hi = lo = 0; d = 0
    for t in range(1, n):
        if d >= 0 and F[t] > F[hi]: hi = t
        if d <= 0 and F[t] < F[lo]: lo = t
        if d == 0:
            if F[hi] - F[t] >= theta and hi > 0: piv.append(hi); d = -1; lo = t
            elif F[t] - F[lo] >= theta and lo > 0: piv.append(lo); d = 1; hi = t
            elif F[t] - F[lo] >= theta: d = 1; hi = t
            elif F[hi] - F[t] >= theta: d = -1; lo = t
        elif d == 1 and F[hi] - F[t] >= theta: piv.append(hi); d = -1; lo = t
        elif d == -1 and F[t] - F[lo] >= theta: piv.append(lo); d = 1; hi = t
    if piv[-1] != n - 1: piv.append(n - 1)
    return piv


def segments(F, c_th=C_TH, k_tr=K_TR):
    r = np.diff(F)
    s = 1.4826 * np.median(np.abs(r))
    th = c_th * s
    piv = zigzag(F, th)
    legs = [(a, b, F[b] - F[a]) for a, b in zip(piv[:-1], piv[1:])]
    out = []
    for a, b, mv in legs:
        kind = ("up" if mv > 0 else "down") if abs(mv) >= k_tr * th else "range"
        if kind == "range" and out and out[-1][2] == "range":
            out[-1] = (out[-1][0], b, "range")
        else:
            out.append((a, b, kind))
    rows = []
    for a, b, kind in out:
        path = np.abs(np.diff(F[a:b + 1])).sum()
        rows.append(dict(start=a, end=b, kind=kind, points=F[b] - F[a], minutes=b - a,
                         eff=abs(F[b] - F[a]) / path if path > 0 else np.nan,
                         hi_lo=F[a:b + 1].max() - F[a:b + 1].min(), theta=th))
    return rows


def seg_table(m, c_th=C_TH, k_tr=K_TR, shuffle=None):
    rows = []
    for day, g in m.groupby("day"):
        F = g.F.values.copy()
        if shuffle is not None:
            r = np.diff(F); shuffle.shuffle(r); F = np.r_[F[0], F[0] + np.cumsum(r)]
        for q in segments(F, c_th, k_tr):
            q["day"] = day; rows.append(q)
    return pd.DataFrame(rows)


def causal_sigma(m):
    """sigma_t known at t-1: clock shape from discovery days x EWMA of (r/shape)^2 carried across days"""
    d = m[m.disc & (m.minute > 0)]
    prof = np.sqrt(d.assign(r2=d.r ** 2).groupby("minute").r2.mean()).reindex(range(376))
    prof = prof.rolling(15, center=True, min_periods=3).median().bfill().ffill()
    prof = prof / np.sqrt((prof ** 2).mean())
    lam = 0.5 ** (1 / HALF)
    first = m.iloc[1]
    v = (first.F * first.vix / 100 * np.sqrt(1 / (252 * 375))) ** 2      # seed: VIX-implied one-minute variance
    sig = np.full(len(m), np.nan); shape = prof.values
    mins = m.minute.values; r = m.r.values
    for i in range(len(m)):
        mm = mins[i]
        sig[i] = shape[mm] * np.sqrt(v)
        if mm > 0 and np.isfinite(r[i]):
            u = min((r[i] / shape[mm]) ** 2, 16 * v)                    # a feed-gap jump may not blow the level up
            v = lam * v + (1 - lam) * u
    return sig, shape


def cusum(z, k, h, hx):
    """two-sided Page CUSUM on one day's z. state +1 / -1 / 0; returns state, g+, g-"""
    n = len(z); st = np.zeros(n, int); gp = np.zeros(n); gm = np.zeros(n); s = 0; a = b = 0.0
    for t in range(n):
        zt = z[t] if np.isfinite(z[t]) else 0.0
        zt = max(-4.0, min(4.0, zt))
        a = max(0.0, a + zt - k); b = max(0.0, b - zt - k)
        if s == 0:
            if a >= h and a >= b: s = 1; b = 0.0
            elif b >= h: s = -1; a = 0.0
        elif s == 1:
            if b >= h: s = -1; a = 0.0
            elif b >= hx: s = 0; a = b = 0.0
        else:
            if a >= h: s = 1; b = 0.0
            elif a >= hx: s = 0; a = b = 0.0
        st[t] = s; gp[t] = a; gm[t] = b
    return st, gp, gm


def truth_minute(m, seg):
    """per-minute truth label: the kind of the segment that minute m lies in (start <= m < end; last minute kept)"""
    lab = pd.Series(0, index=m.index)
    key = {d: g.index.values for d, g in m.groupby("day")}
    for q in seg.itertuples():
        ix = key[q.day][q.start:q.end + (1 if q.end == 375 else 0)]
        lab.loc[ix] = {"up": 1, "down": -1, "range": 0}[q.kind]
    return lab.values


def kappa(a, b):
    cats = [-1, 0, 1]
    po = (a == b).mean()
    pe = sum((a == c).mean() * (b == c).mean() for c in cats)
    return (po - pe) / (1 - pe)


def onset_score(m, seg, state):
    """for every truth trend segment: was the causal state in the same direction entered inside it, with what delay"""
    rows = []
    for day, g in m.groupby("day"):
        st = state[g.index.values]; F = g.F.values
        ent = np.where((st != 0) & (np.r_[0, st[:-1]] != st))[0]
        sd = seg[(seg.day == day) & (seg.kind != "range")]
        used = set()
        for q in sd.itertuples():
            dr = 1 if q.kind == "up" else -1
            e = [t for t in ent if q.start < t <= q.end and st[t] == dr]
            if e:
                t = e[0]; used.add(t)
                rows.append(dict(day=day, start=q.start, end=q.end, dir=dr, found=True, delay=t - q.start,
                                 given_up=dr * (F[t] - F[q.start]), left=dr * (F[q.end] - F[t]), total=abs(q.points)))
            else:
                rows.append(dict(day=day, start=q.start, end=q.end, dir=dr, found=False, delay=np.nan,
                                 given_up=np.nan, left=np.nan, total=abs(q.points)))
        for t in ent:
            if t not in used:
                rows.append(dict(day=day, start=t, end=t, dir=st[t], found=None, delay=np.nan, given_up=np.nan,
                                 left=np.nan, total=np.nan))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    m = load_minute()
    D = days_of(m)
    disc_days = set(D.day[D.disc])
    # one-minute change: is it a random walk?
    ac = m[m.minute > 0].groupby("day").r.apply(lambda x: x.autocorr(1))
    print("lag-1 autocorrelation of one-minute changes, per day:", cluster_t(ac.values))
    # ── A. retrospective segmentation; variants looked at on discovery days ──
    print("\nA. variants (discovery days only): c_th, k_tr -> trend segments a day, share of minutes in trends, median trend points")
    for c, k in itertools.product([4, 6, 8], [1.5, 2.0, 3.0]):
        s = seg_table(m[m.disc], c, k); t = s[s.kind != "range"]
        print(f"  c={c} k={k}: {len(t) / 23:.2f} trends/day, {t.minutes.sum() / (23 * 375):.2f} of minutes, "
              f"median |points| {t.points.abs().median():.0f}, median minutes {t.minutes.median():.0f}, median eff {t.eff.median():.2f}")
    seg = seg_table(m)
    seg["disc"] = seg.day.isin(disc_days)
    seg["exp"] = seg.day.map(D.set_index("day").exp)
    seg["start_t"] = seg.start.map(hhmm); seg["end_t"] = seg.end.map(hhmm)
    seg = seg[["day", "disc", "exp", "kind", "start", "end", "start_t", "end_t", "minutes", "points", "eff", "hi_lo", "theta"]]
    seg.to_csv(os.path.join(HERE, "price_segments.csv"), index=False)
    print(f"\nfrozen c_th={C_TH} k_tr={K_TR}: segments by kind and sample")
    print(seg.groupby(["disc", "kind"]).agg(n=("points", "size"), med_min=("minutes", "median"), med_pts=("points", lambda x: x.abs().median()),
                                             med_eff=("eff", "median"), minutes=("minutes", "sum")).round(2))
    # random-walk benchmark
    rng = np.random.default_rng(7); cnt = []; share = []
    for b in range(200):
        s = seg_table(m, shuffle=rng); t = s[s.kind != "range"]
        cnt.append(len(t) / 37); share.append(t.minutes.sum() / (37 * 375))
    t = seg[seg.kind != "range"]
    print(f"trend segments a day: real {len(t) / 37:.2f}; shuffled days mean {np.mean(cnt):.2f} (2.5-97.5 %: {np.percentile(cnt, 2.5):.2f}-{np.percentile(cnt, 97.5):.2f}); "
          f"p(real<=shuffled) = {(np.array(cnt) >= len(t) / 37).mean():.3f}")
    print(f"share of minutes inside a trend: real {t.minutes.sum() / (37 * 375):.3f}; shuffled {np.mean(share):.3f} ({np.percentile(share, 2.5):.3f}-{np.percentile(share, 97.5):.3f})")
    # ── B. causal ──
    m["sigma"], shape = causal_sigma(m)
    m["z"] = m.r / m.sigma
    print("\nz = r/sigma: sd by sample", m.groupby("disc").z.std().round(3).to_dict(), " kurtosis", m.groupby("disc").z.apply(lambda x: x.kurt()).round(2).to_dict())
    m["truth"] = truth_minute(m, seg)
    grid = list(itertools.product([0.15, 0.25, 0.35], [4.0, 5.0, 6.0, 8.0], [0.5, 1.0]))
    res = []
    md = m[m.disc]
    for k, h, fx in grid:
        st = np.concatenate([cusum(g.z.values, k, h, fx * h)[0] for _, g in md.groupby("day")])
        res.append(dict(k=k, h=h, hx=fx * h, kappa=kappa(st, md.truth.values), in_trend=(st != 0).mean(),
                        pts=np.nansum(st[:-1] * md.r.values[1:] * (md.minute.values[1:] > 0)) / 23))
    res = pd.DataFrame(res).sort_values("kappa", ascending=False)
    print(f"\nCUSUM variants on discovery days ({len(grid)} tried), by agreement (kappa) with the retrospective segments; pts = points a day from holding the label one minute ahead")
    print(res.round(3).to_string(index=False))
    best = res.iloc[0]; k, h, hx = best.k, best.h, best.hx
    json.dump(dict(k=k, h=h, hx=hx, C_TH=C_TH, K_TR=K_TR, HALF=HALF), open(os.path.join(HERE, "price_params.json"), "w"))
    st = []; gp = []; gm = []
    for _, g in m.groupby("day"):
        a, b, c = cusum(g.z.values, k, h, hx); st.append(a); gp.append(b); gm.append(c)
    m["cus_state"], m["cus_up"], m["cus_dn"] = np.concatenate(st), np.concatenate(gp), np.concatenate(gm)
    print(f"\nfrozen CUSUM k={k} h={h} h_exit={hx}")
    for nm, sel in (("discovery", m.disc), ("held-back", ~m.disc)):
        x = m[sel]; nd = x.day.nunique()
        on = onset_score(x.reset_index(drop=True), seg[seg.day.isin(x.day.unique())], x.cus_state.values)
        tr = on[on.found.notna()]; fa = on[on.found.isna()]
        f = tr[tr.found == True]
        pday = x.assign(p=x.cus_state.shift(1).where(x.minute > 0, 0) * x.r).groupby("day").p.sum()
        print(f"  {nm}: {nd} days; kappa {kappa(x.cus_state.values, x.truth.values):.3f}; truth trends {len(tr)}, caught {len(f)} ({len(f) / max(len(tr), 1):.0%}); "
              f"median delay {f.delay.median():.0f} min, median given up {f.given_up.median():.0f} pts of {f.total.median():.0f}, median left after the alarm {f.left.median():.0f} pts; "
              f"entries outside a same-way truth trend {len(fa)} ({len(fa) / nd:.2f}/day); label-following points a day: {cluster_t(pday.values)}")
    # CUSUM on shuffled days: alarms a day under a random walk
    rng = np.random.default_rng(11); al = []
    for b in range(100):
        c = 0
        for _, g in m.groupby("day"):
            z = g.z.values[1:].copy(); rng.shuffle(z)
            s = cusum(z, k, h, hx)[0]; c += ((s != 0) & (np.r_[0, s[:-1]] != s)).sum()
        al.append(c / 37)
    real = sum(((g.cus_state.values != 0) & (np.r_[0, g.cus_state.values[:-1]] != g.cus_state.values)).sum() for _, g in m.groupby("day")) / 37
    print(f"  CUSUM entries a day: real {real:.2f}; shuffled {np.mean(al):.2f} ({np.percentile(al, 2.5):.2f}-{np.percentile(al, 97.5):.2f})")
    # ── HMM on z (one-minute) and on 5-minute (sum z / sqrt5, log realised variance) ──
    def seqs_of(x, five):
        out = []
        for _, g in x.groupby("day"):
            z = np.clip(np.nan_to_num(g.z.values[1:]), -6, 6)
            if five:
                z5 = z.reshape(75, 5); out.append(np.c_[z5.sum(1) / np.sqrt(5), np.log((z5 ** 2).mean(1) + 0.05)])
            else:
                out.append(z[:, None])
        return out
    dd = sorted(disc_days); folds = [dd[i::5] for i in range(5)]
    for five in (False, True):
        print(f"\nHMM on {'5-minute (sum z, log rv)' if five else 'one-minute z'}: held-out log-likelihood per observation, 5 folds of discovery days")
        cv = {}
        for K in (1, 2, 3, 4):
            per_day = {}
            for f in folds:
                tr = seqs_of(m[m.disc & ~m.day.isin(f)], five); te = seqs_of(m[m.day.isin(f)], five)
                h_ = GHMM(K, sticky=5.0, seed=1).fit(tr)
                for dname, l, s in zip(f, h_.loglik(te), te): per_day[dname] = l / len(s)
            cv[K] = pd.Series(per_day)
            print(f"  K={K}: {cv[K].mean():.4f}" + ("" if K == 1 else f"   gain over K-1 per day: {cluster_t((cv[K] - cv[K - 1]).values)}"))
        for K in (2, 3):
            h_ = GHMM(K, sticky=5.0, seed=1).fit(seqs_of(m[m.disc], five))
            dw = 1 / (1 - np.diag(h_.A)) * (5 if five else 1)
            hb = h_.loglik(seqs_of(m[~m.disc], five)).sum() / ((~m.disc).sum() - 14) * (5 if five else 1)
            print(f"  K={K} fitted on all discovery days: means {np.round(h_.mu, 3).tolist()} sd {np.round(np.sqrt(h_.var), 3).tolist()} expected dwell (min) {np.round(dw, 1).tolist()}; held-back ll/obs {hb / (5 if five else 1):.4f}")
            if K == 3 and not five:
                P = np.vstack([np.vstack([np.full((1, K), np.nan), h_.filt(s)]) for s in seqs_of(m, five)])
                order = np.argsort(np.sqrt(h_.var[:, 0]))
                for j, o in enumerate(order): m[f"hmm_p{j}"] = P[:, o]
                m["hmm_state"] = np.nan_to_num(np.nanargmax(np.where(np.isfinite(P[:, order]), P[:, order], -1), 1))
                print("   filtered state (0 = quietest) against retrospective truth, share of minutes in each truth kind:")
                print(pd.crosstab(m.hmm_state, m.truth, normalize="index").round(3).to_string())
    m[["day", "minute", "F", "r", "sigma", "z", "truth", "cus_state", "cus_up", "cus_dn", "hmm_state", "hmm_p0", "hmm_p1", "hmm_p2"]].to_parquet(os.path.join(HERE, "price_causal.parquet"))
    print("\nEvery day's retrospective segments (non-causal):")
    print(seg.drop(columns=["disc", "theta"]).round(2).to_string(index=False))
