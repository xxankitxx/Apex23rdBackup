"""1 Dec (late night), owner: "What else can be checked? ... Why are you not experimenting with entries".

Entry experiments NOT in the earlier searches (those varied the pattern, fades, breakouts, leads): the DAY'S CONTEXT
at the entry and the SIGNAL'S OWN STRENGTH, with the same-side rule already applied.
  Part 1  four years (1-minute Nifty futures, the 14 Nov lab's pattern trades, 690 non-expiry days). Found on
          Nov 2022-Dec 2024, judged on Jan 2025-16 Oct 2026. Readings use bars before the entry and earlier days only.
  Part 2  the signal's strength number v (in every trade's tag), per-second year (135 normal days, 48 expiry days)
          and the recorded window's replay.
A bucket is marked only if it is below zero in the FOUND years (100+ trades) and again in the JUDGED years.

    py -3.13 research/losers/entry4.py            -> out/entry4.txt"""
import json
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loop3 as L3                                                        # noqa: E402

H1 = os.path.join(L3.ROOT, "data", "research", "14nov", "work", "h1")
SPLIT = "2025-01-01"


def cut(v, edges, labels):
    for e, l in zip(edges, labels):
        if v < e:
            return l
    return labels[-1]


def part1(P):
    C = pd.read_parquet(os.path.join(H1, "composite.parquet"))
    C = C[(C.set == "pattern alone") & (C.day < L3.WINDOW_FROM)].sort_values(["day", "b_in"])
    F = pd.read_parquet(os.path.join(H1, "fut.parquet"))
    F = F[F.expiry == F.groupby("day").expiry.transform("min")].sort_values(["day", "ts"])
    bars = {d: g.reset_index(drop=True) for d, g in F.groupby("day")}
    dlist = sorted(bars)
    daily = {d: dict(o=float(b.o[0]), h=float(b.h.max()), l=float(b.l.min()), c=float(b.c.iloc[-1]),
                     or15=float(b.h[:15].max() - b.l[:15].min())) for d, b in bars.items()}
    idx = {d: i for i, d in enumerate(dlist)}
    rows = []
    for d, g in C.groupby("day"):
        if d not in idx or idx[d] < 11:
            continue
        prev = [daily[x] for x in dlist[idx[d] - 10: idx[d]]]
        y = prev[-1]; b = bars[d]
        med_rng = float(np.median([p["h"] - p["l"] for p in prev])); med_or = float(np.median([p["or15"] for p in prev]))
        gap = daily[d]["o"] - y["c"]
        hi, lo = b.h.cummax(), b.l.cummin(); path = b.c.diff().abs().cumsum()
        taken, seen = [], []
        for r in g.to_dict("records"):
            t = dict(side=r["side"], ret=float(r["ret"]), i_in=int(r["b_in"]) * 60, i_out=int(r["b_out"]) * 60)
            keep = not L3.r_live(t, taken, seen)
            seen.append(t)
            if not keep:
                continue
            taken.append(t)
            i = int(r["b_in"]) - 1
            if i < 2 or i >= len(b):
                continue
            s = 1 if r["side"] == "CE" else -1
            c = float(b.c[i]); rng = float(hi[i] - lo[i])
            er = abs(c - float(b.o[0])) / float(path[i]) if path[i] and path[i] > 0 else 0.0
            f = {
                "the gap at the open": cut(abs(gap) / med_rng, (0.15, 0.5), ("small (under 0.15 of a usual day's range)", "medium", "large (over half a usual range)")),
                "the trade and the gap": "no gap to speak of" if abs(gap) / med_rng < 0.15 else ("with the gap" if s * gap > 0 else "against the gap"),
                "yesterday's range": cut((y["h"] - y["l"]) / med_rng, (0.75, 1.3), ("quiet day", "usual day", "wide day")),
                "the trade and yesterday's direction": "with yesterday" if s * (y["c"] - y["o"]) > 0 else "against yesterday",
                "the first 15 minutes": cut(daily[d]["or15"] / med_or, (0.75, 1.3), ("quiet open", "usual open", "wide open")),
                "today's range so far": cut(rng / med_rng, (0.4, 0.8, 1.2), ("under 0.4 of usual", "0.4 to 0.8", "0.8 to 1.2", "over 1.2 of usual")),
                "today so far: trend or chop": cut(er, (0.10, 0.25), ("chop (net move under 10 % of the path)", "in between", "trend (over 25 %)")),
                "price against yesterday's range": ("above yesterday's high" if c > y["h"] else "below yesterday's low" if c < y["l"] else "inside yesterday's range")
                                                   + (", trade with" if (c > y["h"] and s > 0) or (c < y["l"] and s < 0) else ", trade against" if c > y["h"] or c < y["l"] else ""),
                "today's trades before this one": cut(len(taken) - 1, (1, 3), ("first", "second or third", "fourth or later")),
            }
            rows.append(dict(day=d, ret=t["ret"], **f))
    D = pd.DataFrame(rows); A, B = D[D.day < SPLIT], D[D.day >= SPLIT]
    P(f"PART 1  four years, the pattern with the same-side rule: found on {len(A)} trades ({A.day.min()} to {A.day.max()}, mean {A.ret.mean():+.2f} %), "
      f"judged on {len(B)} trades ({B.day.min()} to {B.day.max()}, mean {B.ret.mean():+.2f} %)")
    marks = []
    for k in [c for c in D.columns if c not in ("day", "ret")]:
        P(f"  {k}")
        for v in sorted(D[k].unique()):
            a, b = A[A[k] == v].ret, B[B[k] == v].ret
            mk = len(a) >= 100 and a.mean() < 0 and len(b) >= 30 and b.mean() < 0
            P(f"    {v:52s} found: {len(a):4d} trades {100 * (a > 0).mean():3.0f} % won {a.mean():+6.2f} | judged: {len(b):4d} trades {100 * (b > 0).mean() if len(b) else 0:3.0f} % won {b.mean() if len(b) else 0:+6.2f}"
              + ("   <== below zero in both" if mk else ""))
            if mk:
                marks.append((k, v, len(a) + len(b), a.sum() + b.sum(), int((a <= 0).sum() + (b <= 0).sum())))
    P("  marked buckets: " + ("none" if not marks else ""))
    for k, v, n, s, lo in marks:
        P(f"    {k}: {v}: {n} trades, {lo} losing, sum {s:+.1f}")
    return D


def vnum(tag, side):
    m = re.search(r"v=([+-]?\d+)", str(tag))
    if not m:
        return None
    v = int(m.group(1))
    return v if side == "CE" else -v                                      # signed to the trade


def part2(P):
    P(""); P("PART 2  the signal's strength number v, signed to the trade (same-side rule applied on the year)")
    C = pd.read_parquet(os.path.join(L3.ROOT, "data", "research", "hist1s", "classes_run.parquet"))
    C = C[(C.src == "model chain") & (C.day < L3.WINDOW_FROM)]
    X = pd.read_parquet(os.path.join(L3.ROOT, "data", "research", "hist1s", "expiry_class.parquet"))
    sets = {"year, c20_9x normal days": C[C.book == "c20_9x"], "year, c20_9y_st15 normal days": C[C.book == "c20_9y_st15"],
            "year, expiry days (model option)": X}
    edges, labels = (0, 15, 30, 50), ("against the trade (v under 0)", "0 to 14", "15 to 29", "30 to 49", "50 or more")
    for nm, d in sets.items():
        rows = []
        for day, g in d.sort_values(["day", "i_in"]).groupby("day"):
            taken, seen = [], []
            for r in g.to_dict("records"):
                t = dict(side=r["side"], ret=float(r["ret"]), i_in=int(r["i_in"]), i_out=int(r["i_out"]))
                keep = not L3.r_live(t, taken, seen); seen.append(t)
                if keep:
                    taken.append(t); v = vnum(r["tag"], r["side"])
                    if v is not None:
                        rows.append((day, cut(v, edges, labels), t["ret"]))
        show(P, nm, rows)
    R = json.load(open(os.path.join(L3.ROOT, "research", "first_passage", "out", "night_report.json"), encoding="utf-8"))
    for lab, want in (("window replay, ts_c20_9y expiry days", True), ("window replay, ts_c20_9y other days", False)):
        rows = []
        for day in sorted(R["days"]):
            p = os.path.join(L3.ROOT, "data", "replay", "batch", f"today28_{day}", "paper", f"{day}.json")
            if not os.path.exists(p):
                continue
            for t in (json.load(open(p, encoding="utf-8")).get("ts_c20_9y") or {}).get("trades") or []:
                if t.get("exit") is None or (str(t.get("expiry")) == day) != want:
                    continue
                v = vnum(t.get("why"), t["rr"])
                if v is not None:
                    rows.append((day, cut(v, edges, labels), float(t["ret_pct"])))
        show(P, lab, rows)


def show(P, nm, rows):
    days = sorted({r[0] for r in rows}); first = set(days[: len(days) // 2])
    P(f"  {nm}: {len(rows)} trades on {len(days)} days")
    for lab in sorted({r[1] for r in rows}):
        r = np.array([x[2] for x in rows if x[1] == lab]); h = np.array([x[0] in first for x in rows if x[1] == lab])
        m1 = r[h].mean() if h.any() else float("nan"); m2 = r[~h].mean() if (~h).any() else float("nan")
        P(f"    v {lab:30s} {len(r):4d} trades {100 * (r > 0).mean():3.0f} % won, mean {r.mean():+6.2f} (halves {m1:+6.2f} / {m2:+6.2f})"
          + ("   <- below zero in both halves" if len(r) >= 15 and m1 < 0 and m2 < 0 else ""))


def main():
    lines = []
    def P(s=""):
        print(s); lines.append(s)
    part1(P); part2(P)
    open(os.path.join(L3.OUT, "entry4.txt"), "w", encoding="utf-8").write("\n".join(lines))


if __name__ == "__main__":
    main()
