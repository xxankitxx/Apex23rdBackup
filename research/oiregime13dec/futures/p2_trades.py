"""13 Dec, futures desk, PHASE 2: the Conductor's 257 trades against the frozen futures state (labels.parquet untouched).
Writes trades_joined.parquet; prints sections A to F. State of a trade = the label row at minute floor(trig_sec / 60).
s = +1 for a CE buy, -1 for a PE buy. "with" = the state points the trade's way, "against" = the other way.

EVERYTHING BELOW WAS WRITTEN BEFORE ANY TRADE OUTCOME WAS LOOKED AT. A rule column True = the rule refuses the trade.

B. PRE-REGISTERED from the phase-1 report (thresholds are phase-1 numbers: cdev sd 3.6, bdev sd 5.9, age 10):
  B1 cdev   lead (a): future rich to the option forward against its half hour => forward lower 30 minutes later, normal
            days only. Rule: refuse a CE when cdev >= +3.6 and a PE when cdev <= -3.6, on normal days (s x cdev >= 3.6).
  B2 mature lead (b): a directional futures regime aged >= 10 minutes went on. Rule: refuse a trade AGAINST a
            directional regime (FL, SC up; FS, LL down) with regime_age >= 10.
  B3 bdev   basis against its half hour, reported with / against; phase 1 said a rich basis gives back, direction
            inside the noise. Rule: refuse a trade bought into a stretched basis (s x bdev >= 5.9).
  B4 roll   roll week against other weeks: a split only, no rule can be made of it except "do not trade".
            Column = roll_week (reported as if refused).
  B5 lean   the futures book's standing lean with / against. Phase 1: no forecast in it. Rule: refuse when the book
            stands against the trade (s x lean < 0).
C. SEARCH: ten further rules, each with its reason, all fixed here; tested on discovery, then once on held-back.
  C1  regime against: any directional regime (any age) against the trade. Reason: buying against a live futures move.
  C2  price-only against: the 30-minute futures move (>= 29.6 points) is against the trade. Reason: the price-only twin of C1.
  C3  chasing a shed: the trade is WITH a 30-minute move that came with falling OI (CE in SC, PE in LL). Reason: covering
      and liquidation are the late part of a move.
  C4  two-way: regime TW (OI moving, price not). Reason: chop.
  C5  against the hurt: hurt_dir = -s (a move that is hurting the option writers runs against the trade). Reason: the
      discovery continuation of phase 1 (which failed held-back).
  C6  last five minutes against: s x dP_5 <= -12 points (the median 5-minute move). Reason: buying into an adverse burst.
  C7  flow against: s x nf_30 < 0 (net signed futures flow of the half hour against the trade).
  C8  day's book against: s x pos_net < 0 (the day's futures OI sits on the other side).
  C9  basis lagging: s x bdev <= -5.9 (the future is weak against cash, relative to its half hour, on the trade's side).
  C10 option delta flow against: s x flowD_30 < 0 (new option contracts added delta against the trade).
D. CHANCE: refuse the same number of trades in each book at random, 10,000 draws, held-back; share of draws whose
   refused sum of ret_pct is as low or lower than the rule's. Day-bootstrap 90 % interval of the refused sum.
    py -3.13 research/oiregime13dec/futures/p2_trades.py
"""
import os
import numpy as np
import pandas as pd
import lib

T = pd.read_parquet(os.path.join(lib.OUT, "trades.parquet"))
L = pd.read_parquet(os.path.join(lib.HERE, "labels.parquet"))
T["minute"] = np.floor(T.trig_sec / 60).astype(int)
T["s"] = np.where(T.side == "CE", 1, -1)
T["disc"] = T.day <= lib.DISC_END
state = ["roll_week", "P", "fut_oi", "dP_5", "dOI_5", "nf_5", "cls_5", "dP_30", "dOI_30", "nf_30", "notional_30", "long_net", "short_net", "pos_net",
         "basis", "mis", "bdev", "syn_mis", "calend", "cdev", "optD", "G", "need_30", "flowD_30", "comb_30", "lean", "net_rest", "top",
         "hurt_dir", "regime", "regime_age", "px_only", "unconfirmed"]
J = T.merge(L[["day", "minute"] + state], on=["day", "minute"], how="left", validate="m:1")
assert len(J) == len(T) and J.regime.notna().all()
s = J.s
DIRR = J.regime.map({"FL": 1, "SC": 1, "FS": -1, "LL": -1}).fillna(0)
DIRP = J.px_only.map({"UP": 1, "DN": -1}).fillna(0)


def wa(x, thr=0.0):
    """with / against / neutral from a signed number (NaN or inside the threshold = neutral)"""
    v = s * x
    return np.where(v > thr, "with", np.where(v < -thr, "against", "neutral"))


J["st_regime"] = wa(DIRR)
J["st_regime"] = np.where(J.regime == "TW", "two-way", J.st_regime)
J["st_mature"] = np.where(J.regime_age >= 10, wa(DIRR), "neutral")
J["st_px"] = wa(DIRP)
J["st_oi"] = np.where(DIRR == 0, "neutral", np.where(J.regime.isin(["FL", "FS"]), "OI building", "OI shedding"))
J["st_cdev"] = np.where(J.expiry_day, "neutral", wa(-J.cdev, 3.6))      # with = the lead favours the trade (cdev low for a CE)
J["st_cdev_exp"] = np.where(J.expiry_day, wa(-J.cdev, 3.6), "neutral")
J["st_bdev"] = wa(J.bdev, 5.9)
J["st_lean"] = wa(J.lean)
J["st_roll"] = np.where(J.roll_week, "roll week", "other")
J["st_hurt"] = wa(J.hurt_dir)
J["st_dp5"] = wa(J.dP_5, 12.0)
J["st_nf30"] = wa(J.nf_30)
J["st_pos"] = wa(J.pos_net)
J["st_flowD"] = wa(J.flowD_30)
J["st_mis"] = wa(J.mis)
J["st_early"] = np.where(J.minute < 30, "before 09:45 (no 30-min state)", "later")

R = {
    "B1_cdev": (~J.expiry_day) & (s * J.cdev >= 3.6),
    "B2_mature_against": (J.regime_age >= 10) & (s * DIRR < 0),
    "B3_bdev_stretched": s * J.bdev >= 5.9,
    "B4_roll_week": J.roll_week.astype(bool),
    "B5_lean_against": s * J.lean < 0,
    "C1_regime_against": s * DIRR < 0,
    "C2_px_against": s * DIRP < 0,
    "C3_chasing_shed": ((J.side == "CE") & (J.regime == "SC")) | ((J.side == "PE") & (J.regime == "LL")),
    "C4_two_way": J.regime == "TW",
    "C5_against_hurt": s * J.hurt_dir < 0,
    "C6_dp5_against": s * J.dP_5 <= -12.0,
    "C7_flow_against": s * J.nf_30 < 0,
    "C8_daybook_against": s * J.pos_net < 0,
    "C9_basis_lagging": s * J.bdev <= -5.9,
    "C10_optflow_against": s * J.flowD_30 < 0,
}
for k, v in R.items():
    J[k] = np.asarray(v, bool)
keep = ["day", "kind", "book", "side", "strike", "trig_sec", "minute", "ret_pct", "lost", "expiry_day", "disc"] + state + \
       [c for c in J.columns if c.startswith("st_")] + list(R)
J[keep].to_parquet(os.path.join(lib.HERE, "trades_joined.parquet"))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 400)
BOOK = {"ts_c20_9y": "Leader", "apex_edge": "Pullback", "spot_orb45": "OpenRange", "noise_brk": "Breakout"}
J["bk"] = J.book.map(BOOK)


def line(q):
    return f"{len(q):3d} trades, {int(q.lost.sum()):3d} lost, sum {q.ret_pct.sum():+7.1f}, mean {q.ret_pct.mean() if len(q) else 0:+5.2f}"


print(f"all: {line(J)} | discovery {line(J[J.disc])} | held-back {line(J[~J.disc])}")
print(J.groupby(["disc", "bk"]).agg(n=("lost", "size"), lost=("lost", "sum"), ret=("ret_pct", "sum")).round(1).to_string())

print("\n== A. every state, with / against / neutral: discovery | held-back ==")
for c in [c for c in J.columns if c.startswith("st_")]:
    print(f" {c}")
    for v in sorted(J[c].unique()):
        q = J[J[c] == v]
        print(f"   {v:32s} D: {line(q[q.disc])} | H: {line(q[~q.disc])}")
print("\n== A. by book, the states with a direction (lost/trades, sum ret_pct; discovery | held-back) ==")
for c in ("st_regime", "st_mature", "st_px", "st_cdev", "st_bdev", "st_lean", "st_roll", "st_nf30", "st_dp5"):
    print(f" {c}")
    for b in BOOK.values():
        t = f"   {b:9s}"
        for v in sorted(J[c].unique()):
            q = J[(J[c] == v) & (J.bk == b)]
            d, h = q[q.disc], q[~q.disc]
            t += f" | {v}: {int(d.lost.sum())}/{len(d)} {d.ret_pct.sum():+.0f} ; {int(h.lost.sum())}/{len(h)} {h.ret_pct.sum():+.0f}"
        print(t)


def chance(q, mask, n=10000, seed=1):
    """q: sample trades; mask: refused. Random refusals of the same count inside each book."""
    rng = np.random.default_rng(seed)
    real = q.ret_pct[mask].sum()
    tot = np.zeros(n)
    for b, g in q.groupby("book"):
        k = int(mask[g.index].sum())
        if k == 0:
            continue
        r = g.ret_pct.values
        idx = np.argsort(rng.random((n, len(r))), axis=1)[:, :k]
        tot += r[idx].sum(1)
    share = float((tot <= real).mean())
    # day bootstrap of the refused sum
    per = q.assign(x=np.where(mask, q.ret_pct, 0.0)).groupby("day").x.sum().values
    bs = per[rng.integers(0, len(per), (4000, len(per)))].sum(1)
    return share, float(np.percentile(bs, 5)), float(np.percentile(bs, 95))


print("\n== B, C, D. rules: refused trades, LOSERS refused, winners refused, sum of the refused; account after; chance ==")
for k in R:
    print(f" {k}")
    for lab, q in (("discovery", J[J.disc]), ("held-back", J[~J.disc])):
        mk = q[k]
        ref, rest = q[mk], q[~mk]
        sh, lo, hi = chance(q, mk)
        print(f"   {lab:9s} refused {len(ref):3d}: losers {int(ref.lost.sum()):3d}, winners {int((~ref.lost).sum()):3d}, sum {ref.ret_pct.sum():+7.1f} "
              f"[day-bootstrap {lo:+.0f},{hi:+.0f}] | account after: {len(rest):3d} trades, {int(rest.lost.sum()):3d} lost, sum {rest.ret_pct.sum():+7.1f} "
              f"(was {q.ret_pct.sum():+.1f}) | random refusals as good or better: {100 * sh:.1f} %")

print("\n== F. anatomy: the 10 biggest losers and winners of the held-back period ==")
H = J[~J.disc].sort_values("ret_pct")
Lg = L.set_index(["day", "minute"])
for nm, q in (("losers", H.head(10)), ("winners", H.tail(10)[::-1])):
    print(f" {nm}")
    for r in q.itertuples():
        a, b = max(r.minute - 30, 0), r.minute
        w = L[(L.day == r.day) & (L.minute >= a) & (L.minute <= b)]
        vc = w.regime.value_counts()
        seq = " ".join(f"{k}{int(v)}" for k, v in vc.items() if k != "--") or "none"
        hh, mm = divmod(15 + r.minute, 60)
        f0 = w.P.iloc[0]
        print(f"   {r.day} {9 + hh:02d}:{mm:02d} {r.bk:9s} {r.side} {r.ret_pct:+6.1f} | future 30m {r.s * (r.P - f0):+5.0f} with-trade, 5m {r.s * r.dP_5:+4.0f} | "
              f"OI 30m {0 if pd.isna(r.dOI_30) else r.dOI_30 / 1e3:+5.0f}k | flow 30m {0 if pd.isna(r.nf_30) else r.s * r.nf_30 / 1e3:+5.0f}k with | regime {r.regime} age {int(r.regime_age)} (30m: {seq}) | "
              f"bdev {r.s * r.bdev:+5.1f} cdev {r.s * r.cdev:+5.1f} lean {r.s * r.lean:+.2f} (signed to the trade) | rules hit: {','.join(k.split('_')[0] for k in R if getattr(r, k)) or '-'}")
