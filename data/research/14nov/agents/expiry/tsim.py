"""table simulator: replays run_day's account logic (one position at a time, the idea's cooldown, a signal with no
priced contract is skipped and does not block) on the trade table that arena.run_day itself produced for every
minute x side x exit. Exact for signals at the minute decision seconds i = 60m + 59."""
import numpy as np, pandas as pd

OUT = r"D:\ApexOptions\data\research\14nov\agents\expiry"


class Lab:
    def __init__(self, tag="found"):
        self.T = pd.read_parquet(f"{OUT}\\table_{tag}.parquet")
        self.F = pd.read_parquet(f"{OUT}\\feats_{tag}.parquet").reset_index(drop=True)
        self.days = sorted(self.F.day.unique())
        self.lk = {}
        for r in self.T.itertuples(index=False):
            self.lk[(r.day, r.m, r.side, r.ex)] = (r.i_out, r.ret, r.why, r.peak)

    def sim(self, mask, side, ex="E", cool=60):
        """mask: bool array over rows of F; side: array of 'CE'/'PE' (or None) over rows of F."""
        F = self.F
        idx = np.flatnonzero(np.asarray(mask))
        out = []
        cur, free = None, 60
        for k in idx:
            d = F.day.iat[k]; m = int(F.m.iat[k]); s = side[k]
            if s not in ("CE", "PE"):
                continue
            if d != cur:
                cur, free = d, 60
            i = 60 * m + 59
            if i < free:
                continue
            r = self.lk.get((d, m, s, ex))
            if r is None:
                continue
            out.append((d, m, s, r[1], r[0], r[2], r[3]))
            free = r[0] + cool
        return pd.DataFrame(out, columns=["day", "m", "side", "ret", "i_out", "why", "peak"])

    def score(self, tr, days=None):
        days = days or self.days
        if not len(tr):
            return dict(trades=0, per_day=0, winners=np.nan, per_trade=np.nan, day_sum=0.0, t=np.nan, days_up=0, days_traded=0, med_day=0.0)
        dd = tr.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(days).fillna(0.0)
        sd = dd.std(ddof=1)
        half = len(days) // 2
        a, b = dd.iloc[:half], dd.iloc[half:]
        return dict(trades=len(tr), per_day=round(len(tr) / len(days), 2), winners=round(100 * (tr.ret > 0).mean(), 1),
                    per_trade=round(tr.ret.mean(), 2), day_sum=round(dd.sum(), 1), t=round(dd.mean() / (sd / np.sqrt(len(dd))), 2) if sd > 0 else np.nan,
                    days_up=int((dd > 0).sum()), days_traded=int(tr.day.nunique()), med_day=round(dd.median(), 1),
                    h1=round(a.sum(), 1), h2=round(b.sum(), 1))


def edges(F, cond, gap_min=0):
    """first minute of each stretch where cond holds (per day), with at least gap_min minutes between signals."""
    c = np.asarray(cond, bool)
    day = F.day.to_numpy()
    prev = np.r_[False, c[:-1]] & (np.r_[None, day[:-1]] == day)
    e = c & ~prev
    if gap_min:
        out = np.zeros(len(c), bool); last = {}
        m = F.m.to_numpy()
        for k in np.flatnonzero(e):
            if m[k] - last.get(day[k], -10 ** 6) >= gap_min:
                out[k] = True; last[day[k]] = m[k]
        return out
    return e
