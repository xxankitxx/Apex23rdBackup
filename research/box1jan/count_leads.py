"""Nightly count of the two leads of 1 Jan 2027. Reads saved trades and recorded prices only; changes nothing. Run after the close.
    py -3.13 research/box1jan/count_leads.py [last day] or [first day] [last day]      default: from 2027-01-04
Out: data/learning/leads_1jan.md, written again every night.
E  EXPIRY ROOM : Pullback's expiry-day trades, the sale really made (-10 % / +20 %) against a wider -20 % / +40 %, 30 minutes at most.
               The recording keeps one price a second, so the wider exit can miss a target touched inside a second.
V  CALM VIX   : Opening range trades with India VIX above 14.82 at the buy.
Marks, fixed 1 Jan 2027, judged once, at exactly 30 trades:
E passes if the wider exit has fewer losing trades, a better average, and still a better average without the trade it helped most.
V passes if the high-VIX trades lose 60 % or more, average below zero, and still do without the worst one.
Results are after spread and charges, from the recorded ask at the buying second and bid at the selling second."""
import json, sys, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "research/loss30")); N = 30
def sell(bid, ask, rule, sl, tg, entry, mins=30):
    """bid, ask, rule price: one figure a second from the buying second; entry: the book's own entry price. The stop and target are read on the rule price, the sale is at the next second's bid."""
    n = min(len(rule), mins * 60 + 1); p = (rule[:n] / entry - 1) * 100; hit = np.flatnonzero((p[1:] <= -sl) | (p[1:] >= tg)); j = (hit[0] + 2) if len(hit) else n - 1
    b = bid[min(j, len(bid) - 1):]; b = b[np.isfinite(b) & (b > 0)]
    return float((b[0] / ask[0] - 1) * 100 - .30) if len(b) and np.isfinite(ask[0]) and ask[0] > 0 and entry > 0 else np.nan
def expiry(old, new):
    n = len(old); L = [f"expiry room: {n} of {N} counted; lost {sum(x <= 0 for x in old)} at today's 10/20, {sum(x <= 0 for x in new)} at the wider 20/40"]
    if n:
        d = np.array(new) - old; L.append(f"   average {np.mean(old):+.2f} % today, {np.mean(new):+.2f} wider; change without its best trade {np.mean(np.sort(d)[:-1]) if n > 1 else np.nan:+.2f}; worst trade {min(old):+.0f} % and {min(new):+.0f} %")
        L.append("   " + ("NOT SETTLED YET: do not decide on this" if n < N else "PASS" if sum(x <= 0 for x in new) < sum(x <= 0 for x in old) and d.mean() > 0 and np.sort(d)[:-1].mean() > 0 else "FAIL: drop it"))
    return L
def vix(hi, lo):
    n = len(hi); L = [f"calm VIX: {n} of {N} counted above 14.82, {sum(x <= 0 for x in hi)} lost; {len(lo)} at or below, {sum(x <= 0 for x in lo)} lost"]
    if n:
        w = np.mean(sorted(hi)[1:]) if n > 1 else np.nan; L.append(f"   average {np.mean(hi):+.2f} % above" + (f", {np.mean(lo):+.2f} at or below" if lo else "") + f"; above without its worst {w:+.2f}")
        L.append("   " + ("NOT SETTLED YET: do not decide on this" if n < N else "PASS" if sum(x <= 0 for x in hi) >= .6 * n and np.mean(hi) < 0 and w < 0 else "FAIL: drop it"))
    return L
def rows(a, z, prices):
    for p in sorted((R / "data/paper").glob("20??-??-??.json")):
        if not a <= p.stem <= z: continue
        b = json.loads(p.read_bytes()); b = b.get("books", b); T = [(k, t) for k in ("apex_edge", "spot_orb45") for t in (b.get(k) or {}).get("trades", []) if t.get("t_out") and not t.get("adjustment")]
        T = [(k, t) for k, t in T if k == "spot_orb45" or t.get("dte_in") == 0]
        if not T: continue
        P = prices(p.stem, {t["key"] for _, t in T})
        if P is None: print(p.stem, "has no recorded prices, left out"); continue
        A, K, base = P
        for k, t in T:
            q = A[K.index(t["key"])]; i, j = int(t["t_in"]) - base, int(t["t_out"]) - base
            if k == "apex_edge": yield "E", float((q[j, 1] / q[i, 3] - 1) * 100 - .30), sell(q[i:, 1], q[i:, 3], q[i:, 0], 20, 40, t["entry"])
            else:
                v = (t.get("weather_trig") or t.get("weather_in") or {}).get("vix"); r = float((q[j, 1] / q[i, 3] - 1) * 100 - .30)
                if v is None: print(p.stem, t.get("time_in"), "has no India VIX reading, left out"); continue
                yield "V", v, r
def main(*days):
    a, z = days if len(days) == 2 else ("2027-01-04", days[0] if days else "9999")
    from count_checks import prices
    T = [r for r in rows(a, z, prices) if np.isfinite(r[1]) and np.isfinite(r[2])]; E = [r for r in T if r[0] == "E"][:N]; hi = []; lo = []
    for _, v, r in (r for r in T if r[0] == "V"):
        if len(hi) < N: (hi if v > 14.82 else lo).append(r)
    out = "\n".join(expiry([r[1] for r in E], [r[2] for r in E]) + vix(hi, lo)); print(out)
    if len(days) < 2:
        sys.path.insert(0, str(R)); import os; from apex import fsutil; o = Path(os.environ.get("APEX_DATA") or R / "data") / "learning/leads_1jan.md"
        o.parent.mkdir(parents=True, exist_ok=True); tmp = o.with_suffix(".tmp"); tmp.write_text(out + "\n", encoding="utf-8"); fsutil.replace(str(tmp), str(o))
if __name__ == "__main__": main(*sys.argv[1:3])
