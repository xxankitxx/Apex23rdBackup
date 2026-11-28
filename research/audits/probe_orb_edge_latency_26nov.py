"""
Probe 3:
1. Inspect spot_orb45 losing trades & apex_edge losing trades across all days
2. Simulate spot_orb45 (-12% / -15% prem_stop) & P2 (spot_orb45 ALL + apex_edge) on 1-s ticks where available!
3. Profile Weather / Greeks / Pre-books / _books_chunks per-line bottlenecks
4. Calibrate & test compute_trade_conviction formula against all 1,640 live trades today + historical trades
"""
import sys, os, json, time, math, gzip, pathlib, cProfile, pstats, io
ROOT = pathlib.Path("d:/ApexOptions")
sys.path.insert(0, str(ROOT))

from apex import config
from apex.engine import paper, weather as weather_mod, market as market_mod

PAPER_DIR = ROOT / "data" / "paper"
TICKS_DIR = ROOT / "data" / "ticks"
all_days = sorted(f.stem for f in PAPER_DIR.glob("2026-*.json") if len(f.stem) == 10)

# =========================================================================
# 1. INSPECT EVERY LOSING TRADE OF spot_orb45 AND apex_edge
# =========================================================================
print("=== 1A. EVERY LOSING/SMALL-WIN TRADE OF spot_orb45 ACROSS ALL DAYS ===")
orb_trades = []
edge_trades = []
for d in all_days:
    jd = json.loads((PAPER_DIR / f"{d}.json").read_text(encoding="utf-8"))
    for bn, out_list in (("spot_orb45", orb_trades), ("apex_edge", edge_trades)):
        bd = jd.get(bn)
        if not bd:
            continue
        for t in (bd.get("trades") or []):
            if t.get("adjustment") or not t.get("entry"):
                continue
            bp = t.get("best_prem") or t.get("peak_bid") or t["entry"]
            pk = (bp - t["entry"]) / t["entry"] * 100.0
            ret = t.get("ret_pct")
            if ret is None and t.get("exit"):
                ret = (t["exit"] - t["entry"]) / t["entry"] * 100.0
            out_list.append((d, t, pk, ret or 0.0))

for d, t, pk, ret in orb_trades:
    if ret <= 2.0:
        e = t.get("edge_in") or {}
        w = t.get("weather_trig") or {}
        print(f"  spot_orb45 {d} {t.get('time_in')}->{t.get('time_out')} {int(t.get('strike',0))} {t.get('rr')} "
              f"ent={t.get('entry'):.1f} ex={t.get('exit'):.1f} ret={ret:+6.2f}% pk={pk:+5.1f}% pnl={t.get('pnl_rs'):+9,.0f} "
              f"| dte={t.get('dte_in')} er60={w.get('er60')} rv15={e.get('rv15')} why={t.get('reason')}")

print("\n=== 1B. EVERY LOSING TRADE OF apex_edge ACROSS ALL DAYS ===")
for d, t, pk, ret in edge_trades:
    if ret <= 0.5:
        e = t.get("edge_in") or {}
        w = t.get("weather_trig") or {}
        print(f"  apex_edge  {d} {t.get('time_in')}->{t.get('time_out')} {int(t.get('strike',0))} {t.get('rr')} "
              f"ent={t.get('entry'):.1f} ex={t.get('exit'):.1f} ret={ret:+6.2f}% pk={pk:+5.1f}% pnl={t.get('pnl_rs'):+9,.0f} "
              f"| dte={t.get('dte_in')} er60={w.get('er60')} regime={t.get('regime')} why={t.get('reason')}")

# Check if adding -12% or -15% prem_stop on spot_orb45 changes Nov 02, Nov 12, Nov 13, Nov 16 ticks!
print("\n=== 1C. CHECK ACTUAL 1-S TICK TAPE FOR spot_orb45 LOSING DAYS ===")
for d, t, pk, ret in orb_trades:
    if ret < -10.0:
        tf = TICKS_DIR / f"{d}.jsonl.gz"
        if not tf.exists():
            print(f"  {d}: NO tick file ({tf.name})")
            continue
        key = t["key"]
        ent = float(t["entry"])
        t_in = float(t["t_in"])
        t_out = float(t["t_out"])
        min_px = 1e9
        max_px = -1e9
        hit12_t = hit15_t = None
        hit12_px = hit15_px = None
        cnt = 0
        try:
            with gzip.open(tf, "rt", encoding="utf-8", errors="ignore") as f:
                for ln in f:
                    if key not in ln:
                        continue
                    try:
                        rec = json.loads(ln)
                    except Exception:
                        continue
                    if rec.get("k") != key and rec.get("key") != key:
                        continue
                    ts = float(rec.get("t") or rec.get("recv_ns", 0)/1e9 or 0)
                    if ts < t_in or ts > t_out + 10:
                        continue
                    px = rec.get("bid") or rec.get("ltp")
                    if not px or px <= 0:
                        continue
                    cnt += 1
                    min_px = min(min_px, px)
                    max_px = max(max_px, px)
                    rp = (px - ent) / ent * 100.0
                    if hit12_t is None and rp <= -12.0:
                        hit12_t, hit12_px = ts, px
                    if hit15_t is None and rp <= -15.0:
                        hit15_t, hit15_px = ts, px
        except EOFError:
            pass
        print(f"  {d} {key} ent={ent:.2f} raw_ex={t['exit']:.2f} ({ret:+.1f}%) ticks={cnt} | min={min_px:.2f} max={max_px:.2f} "
              f"| -12%@{hit12_px} ({((hit12_px-ent)/ent*100) if hit12_px else None}) "
              f"| -15%@{hit15_px} ({((hit15_px-ent)/ent*100) if hit15_px else None})")

# =========================================================================
# 2. WHY DID engine_main PHASE SCALING GROW 5x-7.5x FROM 09:40 TO 14:33?
# =========================================================================
print("\n=== 2. WEATHER / BASE / O(N) BOTTLENECK BENCHMARK ===")
W = weather_mod.Weather(paper_dir=str(PAPER_DIR))
# Simulate 18,000 1-Hz samples (5 hours = 14:30!) in Weather!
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
dt_wb = (time.perf_counter() - t0) * 1000 / 20
print(f"Weather.base() at t=+5hrs (18,000 samples): {dt_wb:.2f} ms per call")

pr = cProfile.Profile()
pr.enable()
for k in range(20):
    W._base_s = -1
    W.base(base_t + 17900 + k)
pr.disable()
s = io.StringIO()
pstats.Stats(pr, stream=s).sort_stats("tottime").print_stats(12)
print(s.getvalue())

# =========================================================================
# 3. TEST BOUNDED TRADE CONVICTION CALIBRATION ON ALL 1,640 TRADES TODAY
# =========================================================================
print("\n=== 3. CALIBRATED CONVICTION DISTRIBUTION CHECK ON 2026-11-26 ===")
d26 = json.loads((PAPER_DIR / "2026-11-26.json").read_text(encoding="utf-8"))
all_t = []
for bn, bd in d26.items():
    for t in (bd.get("trades") or []):
        if t.get("entry") and t.get("conviction"):
            all_t.append((bn, t))

# Simulate bounded tanh(fut_ofi60 / 12.0) scaling in compute_trade_conviction
p10_new, p20_new, p30_new = [], [], []
for bn, t in all_t:
    e_in = t.get("edge_in") or {}
    d_dir = t.get("dir") or 1
    # un-sign edge_in back to raw market frame for test
    raw_ofi = e_in["fut_ofi60"] * d_dir if e_in.get("fut_ofi60") is not None else 0.0
    # tanh scaled
    flow_scaled = math.tanh(raw_ofi / 12.0) * d_dir
    tot_imb = e_in.get("fut_tot_imb") if e_in.get("fut_tot_imb") is not None else 0.0
    # blended bounded flow
    blended_flow = 0.65 * flow_scaled + 0.35 * tot_imb
    # test calibrated prior + bounds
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
    q10 = round(sig(1.4 * (z + 0.10)) * 100, 1)
    q20 = round(sig(1.4 * (z - 0.85)) * 100, 1)
    q30 = round(sig(1.4 * (z - 1.75)) * 100, 1)
    p10_new.append(q10); p20_new.append(q20); p30_new.append(q30)

print(f"Tested N={len(all_t)} trades: p10 min={min(p10_new)}% max={max(p10_new)}% zeros={sum(x==0 for x in p10_new)} hundreds={sum(x==100 for x in p10_new)}")
print(f"  Conductor sample trades with new calibration:")
for t in (d26.get("conductor") or {}).get("trades") or []:
    # find index
    idx = next(i for i, (bn, tt) in enumerate(all_t) if bn == "conductor" and tt["t_in"] == t["t_in"])
    print(f"    {t['time_in']} {int(t['strike'])} {t['rr']} ({t.get('src')}) ret={t['ret_pct']:+.1f}% -> "
          f"P10={p10_new[idx]}%, P20={p20_new[idx]}%, P30={p30_new[idx]}% (old was {t['conviction']['p_10']}%/{t['conviction']['p_20']}%/{t['conviction']['p_30']}%)")
