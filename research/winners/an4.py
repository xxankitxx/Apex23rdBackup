"""1 Dec: plain counts on the replayed trades (docs/120 sections 3 to 5). Reads out/src.pkl, writes out/an4.txt.

How long winners and losers are held, how the stops arrive, the day mix, calls against puts, the trade after a winner
or a loser, and for the trades sold at +20 %: which came first afterwards, +30 % or back to +10 %.

    py -3.13 research/winners/an4.py"""
import os
import pickle

import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def med(x):
    return float(np.median(x)) if len(x) else float("nan")


def main():
    src = pickle.load(open(os.path.join(OUT, "src.pkl"), "rb"))
    pb = [t for t in src if t["book"] == "apex_edge" and t["g"] is not None]
    orb = [t for t in src if t["book"] == "spot_orb45" and t["g"] is not None]
    lines = []
    def P(s):
        print(s); lines.append(s)
    for name, T in (("PULLBACK", pb), ("OPENING-RANGE", orb)):
        W = [t for t in T if t["ret"] > 0]; L = [t for t in T if t["ret"] <= 0]
        P(f"{name}: winners {len(W)}, losers {len(L)}")
        P(f"  winners held {med([t['hold_s'] for t in W]) / 60:.1f} min (middle); losers held {med([t['hold_s'] for t in L]) / 60:.1f} min")
        stops = [t for t in L if t["reason"] == "STOP"]
        P(f"  losers that are full stops: {len(stops)} of {len(L)}; middle time to the stop {med([t['hold_s'] for t in stops]) / 60:.1f} min; "
          f"stopped inside 5 min: {sum(t['hold_s'] <= 300 for t in stops)}, inside 10 min: {sum(t['hold_s'] <= 600 for t in stops)}")
        def held_max(t):
            g = t["g"][:int(t["hold_s"]) + 1]; g = g[np.isfinite(g)]
            return g.max() if len(g) else np.nan
        hm = np.array([held_max(t) for t in stops])
        P(f"  the stops' best point before the stop: never above +1 %: {int((hm < 1).sum())}, +1 to +5 %: {int(((hm >= 1) & (hm < 5)).sum())}, "
          f"+5 to +10 %: {int(((hm >= 5) & (hm < 10)).sum())}, +10 % or more: {int((hm >= 10).sum())}")
        days = sorted({t["day"] for t in T})
        ld = {d: sum(1 for t in L if t["day"] == d) for d in days}; wd = {d: sum(1 for t in W if t["day"] == d) for d in days}
        P(f"  days with only winners: {sum(1 for d in days if ld[d] == 0)}, only losers: {sum(1 for d in days if wd[d] == 0)}, "
          f"both: {sum(1 for d in days if ld[d] and wd[d])}")
        ce = [t for t in T if t["rr"] == "CE"]; pe = [t for t in T if t["rr"] == "PE"]
        P(f"  calls: {sum(t['ret'] > 0 for t in ce)} won of {len(ce)}; puts: {sum(t['ret'] > 0 for t in pe)} won of {len(pe)}")
        seq = {}
        for t in sorted(T, key=lambda t: t["t_in"]):
            seq.setdefault(t["day"], []).append(t)
        aw = [b["ret"] > 0 for s in seq.values() for a, b in zip(s, s[1:]) if a["ret"] > 0]
        al = [b["ret"] > 0 for s in seq.values() for a, b in zip(s, s[1:]) if a["ret"] <= 0]
        P(f"  the trade after a winner won {sum(aw)} of {len(aw)}; after a loser won {sum(al)} of {len(al)}")
    tg = [t for t in pb if t["reason"] == "TARGET"]

    def race(up, dn):
        u = d = 0
        for t in tg:
            g = t["g"][int(t["hold_s"]):]; g = np.where(np.isfinite(g), g, np.nan)
            a = np.nonzero(g >= up)[0]; b = np.nonzero(g <= dn)[0]
            ia = a[0] if len(a) else 10 ** 9; ib = b[0] if len(b) else 10 ** 9
            u += ia < ib; d += ib < ia
        return u, d
    u, d = race(30, 10)
    P(f"PULLBACK trades sold at +20 %: {len(tg)}. After the sale the option reached +30 % BEFORE falling back to +10 %: {u}; "
      f"fell to +10 % first: {d}; neither: {len(tg) - u - d}")
    tt = []
    for t in tg:
        g = t["g"][int(t["hold_s"]):]; g = np.where(np.isfinite(g), g, np.nan)
        tt.append(int(np.nanargmax(g)) / 60)
    P(f"  the day's later high came {np.median(tt):.0f} min after the sale (middle); within 30 min: {sum(x <= 30 for x in tt)}, "
      f"more than 2 hours later: {sum(x > 120 for x in tt)}")
    for up, dn in ((40, 0), (60, 0), (40, 10)):
        u, d = race(up, dn)
        P(f"  reached +{up} % before falling to {dn:+d} %: {u}; the fall came first: {d}")
    open(os.path.join(OUT, "an4.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
