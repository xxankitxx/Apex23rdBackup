"""s19: does the forecaster behind p02_top1 have skill in its top 1 %? The engine writes EVERY 15-second forecast
(four or more contracts near the money) to a ledger with its outcome: which came first inside 300 s, +5 % (T) or
-5 % (A) of the premium, bought at the ask and marked at the bid, or neither (N). That is thousands of scored
forecasts a day against p02_top1's 96 trades. Walk-forward by construction: each day's artefact was fitted on earlier
sessions (the record carries its training cut-off; a record whose cut-off is not before its day is dropped).
Read-only: the ledgers of the DISCOVERY replays (data/replay/batch/night15q_<day>) and of the live 16 Nov. A sealed
day is never opened.
Realised edge of a group = share T - share A (a +5 / -5 % bracket earns about 5 % x that, before the N cases)."""
import json
import os
import sys
import numpy as np
import pandas as pd

pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
ROOT = r"D:\ApexOptions"
OUT = ROOT + r"\data\research\16nov\agents\a14_gen2"
DISC = ["2026-10-19", "2026-10-21", "2026-10-26", "2026-10-27", "2026-10-29", "2026-11-03", "2026-11-04", "2026-11-06", "2026-11-09",
        "2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16"]
SEALED = {"2026-10-22", "2026-10-23", "2026-10-28", "2026-10-30", "2026-11-02", "2026-11-05"}
reg = json.load(open(ROOT + r"\apex\predict\registry.json"))
LINES = {a["hash"]: (a["lines"]["0.95"], a["lines"]["0.99"], a["trained_through"]) for a in reg["artefacts"]}
rows = []
for day in DISC:
    assert day not in SEALED
    base = (ROOT + rf"\data\paper" if day == "2026-11-16" else ROOT + rf"\data\replay\batch\night15q_{day}\paper")
    ff, fo = os.path.join(base, f"forecasts_{day}.jsonl"), os.path.join(base, f"outcomes_{day}.jsonl")
    if not (os.path.exists(ff) and os.path.exists(fo)):
        print(day, "no ledger"); continue
    out = {}
    with open(fo, encoding="utf-8") as fh:
        for ln in fh:
            try:
                o = json.loads(ln)
            except ValueError:
                continue
            if o.get("kind") == "outcome" and o.get("status") == "ok":
                out[o["forecast_id"]] = o
    n = 0
    with open(ff, encoding="utf-8") as fh:
        for ln in fh:
            try:
                f = json.loads(ln)
            except ValueError:
                continue
            if f.get("role") != "sample":
                continue
            o = out.get(f.get("forecast_id"))
            fc = f.get("forecast") or {}
            if o is None or fc.get("edge") is None:
                continue
            cut = f.get("training_cutoff")
            if not cut or str(cut) >= day:
                continue                                   # in-sample for this artefact: not counted
            ln_ = LINES.get(f.get("model"))
            first = (o.get("first") or {}).get("300")
            rows.append({"day": day, "t": f["issued_t"], "inst": f["instrument"], "edge": fc["edge"], "first": first,
                         "peak": o.get("peak"), "trough": o.get("trough"), "l95": ln_[0] if ln_ else np.nan, "l99": ln_[1] if ln_ else np.nan,
                         "exe": bool((f.get("extra") or {}).get("tag") == "exe"), "model": f.get("model"), "cut": cut})
            n += 1
    print(day, "scored walk-forward samples", n, flush=True)
d = pd.DataFrame(rows)
d.to_parquet(OUT + r"\o_ledger.parquet", index=False)
d["T"] = (d["first"] == "T").astype(float); d["A"] = (d["first"] == "A").astype(float)
d["grp"] = np.where(d.edge >= d.l99, "3 top 1 % (>= 99 % line)", np.where(d.edge >= d.l95, "2 95-99 %", "1 below the 95 % line"))
print("\nsamples", len(d), "days", d.day.nunique(), "; share with a known line", round(float(d.l99.notna().mean()), 3))
print("\nall days together:")
print(d.groupby("grp").agg(n=("T", "size"), days=("day", "nunique"), T=("T", "mean"), A=("A", "mean"), mean_edge=("edge", "mean")).assign(
    realised=lambda x: x["T"] - x["A"]).round(4).to_string())
print("\nby day, the top 1 % against the rest (realised = share T - share A):")
r = []
for day, g in d.groupby("day"):
    top, rest = g[g.edge >= g.l99], g[g.edge < g.l99]
    r.append({"day": day, "n_top": len(top), "top_T": top["T"].mean(), "top_A": top["A"].mean(), "top_realised": top["T"].mean() - top["A"].mean(),
              "n_rest": len(rest), "rest_realised": rest["T"].mean() - rest["A"].mean(), "top_pred": top.edge.mean()})
r = pd.DataFrame(r)
print(r.round(3).to_string(index=False))
ok = r[r.n_top >= 10]
print(f"\ndays with >= 10 top-1 % samples: {len(ok)}; realised edge positive on {int((ok.top_realised > 0).sum())}, better than the rest of the "
      f"day on {int((ok.top_realised > ok.rest_realised).sum())}")
print(f"rank correlation of the forecast edge with (T - A) over all samples: {d.edge.rank().corr((d['T'] - d['A']).rank()):+.4f}; "
      f"within days: {d.groupby('day').edge.rank(pct=True).corr(d.groupby('day').apply(lambda g: (g['T'] - g['A']).rank(pct=True)).reset_index(level=0, drop=True)):+.4f}")
x = d[d.exe]
if len(x):
    print("\nonly the contracts the engine would actually buy ('exe'):")
    print(x.groupby("grp").agg(n=("T", "size"), days=("day", "nunique"), T=("T", "mean"), A=("A", "mean")).assign(realised=lambda v: v["T"] - v["A"]).round(4).to_string())
# independent-ish count: one top-1 % sample per contract per 5 minutes
top = d[d.edge >= d.l99].sort_values(["day", "inst", "t"]).copy()
top["blk"] = (top.t // 300).astype(int)
one = top.groupby(["day", "inst", "blk"]).first().reset_index()
print(f"\ntop-1 % samples thinned to one per contract per 5 minutes: {len(one)}; T {one['T'].mean():.3f}, A {one['A'].mean():.3f}, "
      f"realised {one['T'].mean() - one['A'].mean():+.3f}; by day:",
      {k[5:]: (int(v["T"].size), round(float(v["T"].mean() - v["A"].mean()), 2)) for k, v in one.groupby("day")})
