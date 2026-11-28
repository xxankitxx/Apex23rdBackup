"""s11: the trades each behaviour would actually GIVE the account as a yielding guest (idle time only, sold when a c20
trigger arrives), split by the same nine coarse scenarios as s06 plus the account's idle time. Per bucket: trades,
days, win rate, mean and sum of trade %, days up / down (by the sum of the bucket's trades that day)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab
import ysim
import pandas as pd

pd.set_option("display.width", 300); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500)
base = lab.account()
KINDS = {
    "EXP_RETEST (lvl_trail_re, expiry days)": ("lvl_trail_re", lambda r: r.ep_type == "SPOT-RETEST"),
    "PULLBACK (lvl_trail_re, normal days)": ("lvl_trail_re", lambda r: r.ep_type == "SPOT-PULLBACK"),
    "PULLBACK20 (t28_dur20, normal days)": ("t28_dur20", lambda r: r.ep_type == "SPOT-PULLBACK"),
    "PB_TT8 (t28_tt8, normal days)": ("t28_tt8", lambda r: r.ep_type == "SPOT-PULLBACK"),
    "PB_GATE (edge_gate_trail, normal days)": ("edge_gate_trail", lambda r: r.ep_type == "SPOT-PULLBACK"),
    "FILLER (t28_fill filler trades)": ("t28_fill", lambda r: r.ep_type == "SPOT-RETEST-FILL"),
    "RETEST_ALL (edge_breakout)": ("edge_breakout", lambda r: r.ep_type == "SPOT-RETEST"),
}


def tod(s):
    return "1 <11:00" if s < 11 * 3600 else ("2 11:00-13:30" if s < 13.5 * 3600 else "3 >=13:30")


def g(w, k):
    v = w.get(k)
    return None if v is None or (isinstance(v, float) and v != v) else v


SPLITS = {
    "time of day": lambda r: tod(r["sod"]),
    "day before expiry": lambda r: "yes" if g(r["w"], "day_before_expiry") else "no",
    "day trend er_day>=0.10": lambda r: None if g(r["w"], "er_day") is None else ("trend" if r["w"]["er_day"] >= 0.10 else "range"),
    "regime DIRECTIONAL": lambda r: None if g(r["w"], "regime") is None else ("DIRECTIONAL" if r["w"]["regime"] == "DIRECTIONAL" else "other"),
    "rv_ratio>=1": lambda r: None if g(r["w"], "rv_ratio") is None else ("vol rising" if r["w"]["rv_ratio"] >= 1.0 else "vol falling"),
    "straddle DECAYING": lambda r: None if g(r["w"], "strad_state") is None else ("DECAYING" if r["w"]["strad_state"] == "DECAYING" else "not decaying"),
    "range_vs_strad>=1": lambda r: None if g(r["w"], "range_vs_strad") is None else ("range>=straddle" if r["w"]["range_vs_strad"] >= 1.0 else "range<straddle"),
    "vix>=16.7": lambda r: None if g(r["w"], "vix") is None else ("vix high" if r["w"]["vix"] >= 16.7 else "vix low"),
    "account idle": lambda r: "1 <15 min" if r["idle_min"] < 15 else ("2 15-60 min" if r["idle_min"] < 60 else "3 >=60 min"),
}
allrows = []
cache = {}
for name, (book, pick) in KINDS.items():
    if book not in cache:
        cache[book] = ysim.run([book], base=base)[1]
    r = pd.DataFrame(cache[book]["rows"])
    r = r[r.apply(pick, axis=1)].copy()
    bd = r.groupby("day").ret.sum()
    print(f"\n================ {name}: {len(r)} guest trades on {r.day.nunique()} days ({int(r.cut.sum())} sold early at a c20 trigger), win {(r.ret > 0).mean():.2f}, "
          f"mean {r.ret.mean():+.2f} %, sum {r.ret.sum():+.1f}, days+ {(bd > 0).sum()} days- {(bd < 0).sum()}, without best day {bd.sum() - bd.max():+.1f}")
    print("   by day: " + "  ".join(f"{d[5:]} {v:+.0f}({n})" for d, v, n in zip(bd.index, bd.values, r.groupby('day').size().values)))
    for sn, fn in SPLITS.items():
        if "EXP_RETEST" in name and sn == "day before expiry":
            continue
        r["_b"] = r.apply(fn, axis=1)
        rows = []
        for v, gg in r.groupby("_b"):
            byday = gg.groupby("day").ret.sum()
            rows.append({"kind": name.split(" ")[0], "split": sn, "bucket": v, "n": len(gg), "days": gg.day.nunique(), "win": round((gg.ret > 0).mean(), 2),
                         "mean": round(gg.ret.mean(), 2), "sum": round(gg.ret.sum(), 1), "days+": int((byday > 0).sum()), "days-": int((byday < 0).sum()),
                         "sum_xbestday": round(byday.sum() - byday.max(), 1), "worst_day": round(byday.min(), 1)})
        t = pd.DataFrame(rows)
        allrows.append(t)
        print(t.drop(columns="kind").to_string(index=False, header=(sn == "time of day")))
pd.concat(allrows).to_csv(r"D:\ApexOptions\data\research\16nov\agents\a12_t28\s11_yield_scen.csv", index=False)
