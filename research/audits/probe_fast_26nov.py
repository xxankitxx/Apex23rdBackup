import sys, os, json, time, math, pathlib, cProfile, pstats, io
ROOT = pathlib.Path("d:/ApexOptions")
sys.path.insert(0, str(ROOT))

from apex import config
from apex.engine import weather as weather_mod, ideas as ideas_mod, paper
from apex import greeks as greeks_mod

PAPER_DIR = ROOT / "data" / "paper"
all_days = sorted(f.stem for f in PAPER_DIR.glob("2026-*.json") if len(f.stem) == 10)

# 1. Profile Weather.base(18,000 samples), implied_vol(50 options), and ideas.Board
print("=== 1. COMPONENT PROFILES ===")
W = weather_mod.Weather(day="2026-11-26", norms=False)
base_t = 1795664700.0
spot0 = 25850.0
for k in range(18000):
    ts = base_t + k
    sp = spot0 + math.sin(k / 300.0) * 50.0
    W.feed_spot(ts, sp)
    W.feed_vix(ts, 14.0)
    W.feed_bn(ts, 53000.0)
    W.feed_hw(ts, [100.0 + (k % 10) for _ in range(14)], [5.0]*14, ["bank"]*4 + ["it"]*4 + ["energy"]*3 + ["other"]*3)
    W.feed_misc(ts, {"fwd": sp + 10, "ext": 1.0, "pcr": 0.9, "atm_iv": 16.0, "basis": 10.0,
                     "skew": 1.0, "term": 0.5, "fn": 24000.0, "ce_ttq": 1e6, "pe_ttq": 1e6,
                     "atm_ce": 200.0, "atm_pe": 200.0, "fut_ttq": 5e6, "hw_ttq": 2e7})

t0 = time.perf_counter()
for k in range(20):
    W._base_s = -1
    W.base(base_t + 17900 + k)
print(f"Weather.base() at +5h (18k samples): {(time.perf_counter()-t0)*1000/20:.2f} ms")

pr = cProfile.Profile(); pr.enable()
for k in range(20):
    W._base_s = -1
    W.base(base_t + 17900 + k)
pr.disable()
s = io.StringIO()
pstats.Stats(pr, stream=s).sort_stats("tottime").print_stats(10)
print(s.getvalue())

import numpy as np
K = np.arange(25300, 26500, 50, dtype=float)
K2 = np.concatenate([K, K])
ic = np.array([True]*len(K) + [False]*len(K))
px = greeks_mod.b76_price(25900.0, K2, 0.015, 0.16, ic)
t0 = time.perf_counter()
for _ in range(50):
    iv = greeks_mod.implied_vol(px, 25900.0, K2, 0.015, ic)
    g = greeks_mod.greeks(25900.0, K2, 0.015, iv, ic)
print(f"implied_vol + greeks (50 strikes clean): {(time.perf_counter()-t0)*1000/50:.2f} ms")

# Profile Ideas Board feed_rows + evaluate with 3600 samples!
bd = ideas_mod.Board("2026-11-26", out_dir=None, tape=False)
from datetime import datetime
opts = []
for k in range(25400, 26450, 50):
    for rr in ("CE", "PE"):
        opts.append({"strike": k, "rr": rr, "expiry": "2026-12-01", "ltp": 200.0, "bid": 199.5, "ask": 200.5,
                     "tbq": 1000, "tsq": 1000, "ttq": 50000, "oi": 100000, "iv": 0.16, "delta": 0.5, "gamma": 0.001, "theta": -0.05, "vega": 10.0, "age": 0.1})
dt0 = datetime.fromtimestamp(base_t + 3600, config.IST)
t0 = time.perf_counter()
for step_i in range(60):
    bd.feed_rows(base_t + 3600 + step_i, dt0, 25900.0, 25910.0, "2026-12-01", opts, day={"hi":26000,"lo":25800,"day_obj":"OBJ"})
    bd.evaluate()
print(f"Ideas feed_rows + evaluate (mean over 60 calls): {(time.perf_counter()-t0)*1000/60:.2f} ms")
for sl in sorted(bd.slots, key=lambda x: -x.ms):
    print(f"  idea {sl.name:18s}: ms={sl.ms:.2f} every={sl.every} off={sl.off!r}")

# 2. Check ALL spot_orb45 & apex_edge winners vs losers peak/ret stats + worst losses!
print("\n=== 2. ALL spot_orb45 TRADES (ALL 27) & apex_edge WINNERS/LOSERS ===")
orb_rows, edge_rows = [], []
d26 = None
for d in all_days:
    jd = json.loads((PAPER_DIR / f"{d}.json").read_text(encoding="utf-8"))
    if d == "2026-11-26":
        d26 = jd
    for bn, lst in (("spot_orb45", orb_rows), ("apex_edge", edge_rows)):
        for t in (jd.get(bn) or {}).get("trades") or []:
            if t.get("adjustment") or not t.get("entry"):
                continue
            bp = t.get("best_prem") or t.get("peak_bid") or t["entry"]
            pk = (bp - t["entry"]) / t["entry"] * 100.0
            ret = t.get("ret_pct") if t.get("ret_pct") is not None else ((t["exit"]-t["entry"])/t["entry"]*100.0)
            lst.append((d, t.get("time_in"), t.get("time_out"), t.get("dte_in"), pk, ret, t.get("pnl_rs") or 0.0, t.get("reason","")))

print("spot_orb45 ALL TRADES (27):")
for r in orb_rows:
    print(f"  {r[0]} {r[1]}->{r[2]} dte={r[3]} pk={r[4]:+5.1f}% ret={r[5]:+6.2f}% pnl={r[6]:+9,.0f} | {r[7]}")

# Check apex_edge summary: what if apex_edge has BE @ +10% -> +2%, or spot_orb45 has -12% / -15% prem_stop?
print("\napex_edge ALL WINNERS with peak >= 9% vs exit ret:")
for r in edge_rows:
    if r[5] > 0:
        print(f"  WIN {r[0]} {r[1]}->{r[2]} dte={r[3]} pk={r[4]:+5.1f}% ret={r[5]:+6.2f}% pnl={r[6]:+9,.0f} | {r[7]}")

# 3. Calibrated Conviction over ALL 1,640 live trades today
print("\n=== 3. CONVICTION CALIBRATION CHECK (2026-11-26 ALL TRADES + CONDUCTOR) ===")
all_t = []
for bn, bd in d26.items():
    for t in (bd.get("trades") or []):
        if t.get("entry") and t.get("conviction"):
            all_t.append((bn, t))

def sim_conv(t):
    e_in = t.get("edge_in") or {}
    d_dir = t.get("dir") or 1
    raw_ofi = e_in["fut_ofi60"] * d_dir if e_in.get("fut_ofi60") is not None else 0.0
    flow_scaled = math.tanh(raw_ofi / 12.0) * d_dir
    tot_imb = e_in.get("fut_tot_imb") if e_in.get("fut_tot_imb") is not None else 0.0
    blended_flow = 0.65 * flow_scaled + 0.35 * tot_imb
    room = 40.0
    lv = t.get("lv_ahead") or []
    if lv:
        room = abs(lv[0][0] - (t.get("spot_in") or 25900.0))
    sp = t.get("spot_in") or 25900.0
    room_pct = max(0.01, (room / sp) * 100.0)
    delta = min(0.99, max(0.01, abs(t.get("delta_in") or 0.50)))
    imp_rng = (t.get("pb") or {}).get("rng") or (t.get("signal") or {}).get("moved") or 40.0
    regime = str(t.get("regime") or "NORMAL").upper()
    z = -0.35 + 0.85 * math.log(1.0 + room_pct / 0.25) + 0.45 * math.tanh((float(imp_rng) - 35.0) / 30.0) + 0.8 * (4*delta*(1-delta) - 0.95) + 0.65 * blended_flow
    if "TREND" in regime or "EXPANSION" in regime or "BREAKOUT" in regime: z += 0.30
    elif "CHOP" in regime or "RANGE" in regime or "MEAN_REV" in regime: z -= 0.45
    er60 = (t.get("weather_trig") or {}).get("er60")
    if er60 is not None and er60 < 0.10: z -= 0.45
    elif er60 is not None and er60 >= 0.25: z += 0.30
    def sig(v): return 1.0 / (1.0 + math.exp(-max(-20, min(20, v))))
    return round(sig(1.4 * (z + 0.10)) * 100, 1), round(sig(1.4 * (z - 0.85)) * 100, 1), round(sig(1.4 * (z - 1.75)) * 100, 1)

p10s = [sim_conv(t)[0] for _, t in all_t]
print(f"Tested N={len(all_t)}: p10 min={min(p10s)}% max={max(p10s)}% zeros={sum(x==0 for x in p10s)} hundreds={sum(x==100 for x in p10s)}")
for t in (d26.get("conductor") or {}).get("trades") or []:
    q10, q20, q30 = sim_conv(t)
    print(f"  COND {t['time_in']} {int(t['strike'])} {t['rr']} ({t.get('src')}) ret={t['ret_pct']:+.1f}% -> NEW P10={q10}% P20={q20}% P30={q30}% (old {t['conviction']['p_10']}%/{t['conviction']['p_20']}%/{t['conviction']['p_30']}%)")
