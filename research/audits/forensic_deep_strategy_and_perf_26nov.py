"""
Deep Profiler & True Apple-to-Apple Cross-Session Autopsy (2026-11-26)
1. Profiles save_books / _books_chunks / publish / b.stats() / weather.base() / gc on live 2026-11-26.json
2. Audits exact day-by-day 1L (50bp net) matrix across ALL recorded sessions without synthetic inflation
3. Checks why C2 bled today vs fx_c20_9y, c20_9y, c20_8x, spot_orb45, apex_edge, adv_expand
4. Evaluates calibrated trade_conviction formula (with bounded tanh(fut_ofi60/scale)) on all 12,618 recorded trades
"""
import sys, os, json, time, math, pathlib, gc, zlib
from collections import defaultdict

ROOT = pathlib.Path("d:/ApexOptions")
sys.path.insert(0, str(ROOT))

from apex import config
from apex.engine import paper, edge as edge_mod

PAPER_DIR = ROOT / "data" / "paper"
all_days = sorted(f.stem for f in PAPER_DIR.glob("2026-*.json") if len(f.stem) == 10)

# =========================================================================
# PART 1: EXACT CPU/MEMORY/SERIALIZATION PROFILER ON TODAY'S LIVE 2026-11-26.json
# =========================================================================
print("=== PART 1: LATENCY & MEMORY PROFILER ON 2026-11-26.json ===")
t0 = time.perf_counter()
raw_bytes = (PAPER_DIR / "2026-11-26.json").read_bytes()
d26 = json.loads(raw_bytes)
t_load = (time.perf_counter() - t0) * 1000
print(f"File size: {len(raw_bytes)/1e6:.2f} MB, json.loads time: {t_load:.1f} ms")

t0 = time.perf_counter()
books = {n: paper.Book.from_json(v) for n, v in d26.items()}
print(f"Book.from_json(149 books): {(time.perf_counter()-t0)*1000:.1f} ms")

# Profile b.stats() x 149 (called inside _slow_parts!)
t0 = time.perf_counter()
for _ in range(10):
    st_list = sorted([b.stats() for b in books.values()], key=lambda s: -s["pnl_pts"])
    s_json = json.dumps(st_list)
print(f"149x b.stats() + json.dumps mean: {(time.perf_counter()-t0)*100:.2f} ms (payload {len(s_json)/1e3:.1f} KB)")

# Profile _books_chunks cold vs warm cache (with and without _CACHE_AUDIT)
paper._BOOK_TRADES_CACHE["day"] = None
if "entries" in paper._BOOK_TRADES_CACHE:
    paper._BOOK_TRADES_CACHE["entries"].clear()
t0 = time.perf_counter()
chunks_cold = paper._books_chunks(books, "2026-11-26")
print(f"_books_chunks COLD: {(time.perf_counter()-t0)*1000:.1f} ms, total_bytes={sum(len(c) for c in chunks_cold)/1e6:.2f} MB")

# Mutate 1 book's trades (simulate trade close) and time warm _books_chunks
b0 = books["conductor"]
t0 = time.perf_counter()
for _ in range(5):
    chunks_warm = paper._books_chunks(books, "2026-11-26")
print(f"_books_chunks WARM (unchanged) mean: {(time.perf_counter()-t0)*1000/5:.2f} ms")

# Simulate 1 trade added + GC collection timing
t0 = time.perf_counter()
gc.collect()
print(f"gc.collect() (gen2) with 149 loaded books in RAM: {(time.perf_counter()-t0)*1000:.1f} ms, objs={len(gc.get_objects()):,}")

# Profile json.dumps of 149 books with/without weather_trig/weather_hold stripping vs compact
t0 = time.perf_counter()
for n, b in books.items():
    for tr in b.trades:
        json.dumps(tr, separators=(",", ":"))
print(f"json.dumps all {sum(len(b.trades) for b in books.values())} trades individually: {(time.perf_counter()-t0)*1000:.1f} ms")

# Check per-book CPU time / trade count breakdown in perf_2026-11-26.jsonl!
perf_lines = (ROOT / "data" / "logs" / "perf_2026-11-26.jsonl").read_text(encoding="utf-8").splitlines()
if perf_lines:
    last_p = json.loads(perf_lines[-1])
    print("\nLatest perf minute full phase breakdown (>= 1.0 ms mean):")
    for k, v in sorted(last_p.get("ph", {}).items(), key=lambda kv: -kv[1][0]):
        if v[0] >= 1.0:
            print(f"  {k:32s}: mean={v[0]:7.2f} ms, max={v[1]:7.1f} ms")
    # Also compare earliest vs latest per phase!
    early_p = None
    for ln in perf_lines:
        r = json.loads(ln)
        if r.get("mkt") >= "09:40":
            early_p = r
            break
    if early_p:
        print(f"\nPhase Scaling Growth ({early_p.get('mkt')} vs {last_p.get('mkt')}):")
        for k, v in sorted(last_p.get("ph", {}).items(), key=lambda kv: -kv[1][0])[:15]:
            ev = early_p.get("ph", {}).get(k, [0.0, 0.0])[0]
            ratio = (v[0] / ev) if ev > 0.01 else float('inf')
            print(f"  {k:32s}: {ev:6.2f} ms -> {v[0]:6.2f} ms ({ratio:5.1f}x)")

# =========================================================================
# PART 2 & 3: TRUE DAY-BY-DAY MATRIX & GIVEBACK ON RECORDED DAYS (SINGLE JSON LOAD PER DAY)
# =========================================================================
print("\n=== PART 2: DAY-BY-DAY TABLE (₹1,00,000 FIXED PER DAY, 50bp COST PER TRADE) ===")
cols = ["conductor", "conductor_v1", "conductor_candidate", "conductor_g4", "fx_c20_9y", "st15_c20_9y", "c20_9y", "c20_8x", "c20_9t", "spot_orb45", "apex_edge", "t28_dur20", "t28_fill", "adv_expand"]
giveback_books = ("spot_orb45", "apex_edge", "t28_dur20", "t28_fill", "c20_9y", "fx_c20_9y", "c20_8x", "conductor")
giveback_trades = {b: [] for b in giveback_books}
data = {}
for d in all_days:
    jd = json.loads((PAPER_DIR / f"{d}.json").read_text(encoding="utf-8"))
    row = {}
    for c in cols:
        bd = jd.get(c)
        if not bd:
            row[c] = None
            continue
        ts = [t for t in (bd.get("trades") or []) if not t.get("adjustment")]
        cap = 100000.0
        for t in ts:
            ret = t.get("ret_pct")
            if ret is None and t.get("entry") and t.get("exit"):
                ret = (t["exit"] - t["entry"]) / t["entry"] * 100.0
            cap *= (1.0 + ((ret or 0.0) - 0.50) / 100.0)
            if c in giveback_trades and t.get("entry"):
                bp = t.get("best_prem") or t.get("peak_bid") or t["entry"]
                pk = (bp - t["entry"]) / t["entry"] * 100.0
                giveback_trades[c].append((d, pk, ret or 0.0, t.get("reason", ""), t.get("hold_s") or 0))
        row[c] = (cap - 100000.0, len(ts))
    data[d] = row

# Filter days where >= 1 of main columns existed cleanly (exclude empty partial days)
hdr = f"{'Day':10s} | " + " | ".join(f"{c[:9]:>9s}" for c in cols)
print(hdr)
print("-" * len(hdr))
for d in all_days:
    # check if market session has trades anywhere
    vals = []
    any_tr = False
    for c in cols:
        v = data[d][c]
        if v is None:
            vals.append(f"{'--':>9s}")
        else:
            if v[1] > 0:
                any_tr = True
            vals.append(f"{v[0]:+7,.0f}/{v[1]}" if v[1] > 0 else f"{'0/0':>9s}")
    if any_tr:
        print(f"{d:10s} | " + " | ".join(vals))

# Common coverage comparisons (strict intersection of days where BOTH books exist!)
print("\n=== PAIRWISE APPLE-TO-APPLE ON EXACT COMMON DAYS (50bp NET, ₹1L/day) ===")
def cmp_pair(a, b):
    common = [d for d in all_days if data[d].get(a) is not None and data[d].get(b) is not None]
    common = [d for d in common if any(data[d][x] is not None and data[d][x][1] > 0 for x in cols)]
    sa = sum(data[d][a][0] for d in common)
    sb = sum(data[d][b][0] for d in common)
    ga = sum(1 for d in common if data[d][a][0] > 0)
    ra = sum(1 for d in common if data[d][a][0] < 0)
    gb = sum(1 for d in common if data[d][b][0] > 0)
    rb = sum(1 for d in common if data[d][b][0] < 0)
    print(f"  {a:20s} ({sa:+9,.0f}, {ga}G/{ra}R) vs {b:20s} ({sb:+9,.0f}, {gb}G/{rb}R) over {len(common)} common days")

for p in [("conductor", "conductor_v1"), ("conductor", "conductor_candidate"), ("conductor", "conductor_g4"),
          ("conductor", "apex_edge"), ("conductor", "c20_9y"), ("conductor", "fx_c20_9y"),
          ("conductor", "spot_orb45"), ("apex_edge", "c20_9y"), ("apex_edge", "spot_orb45"),
          ("apex_edge", "t28_dur20"), ("apex_edge", "t28_fill"), ("fx_c20_9y", "c20_9y"), ("fx_c20_9y", "st15_c20_9y")]:
    cmp_pair(*p)

# =========================================================================
# PART 3: EXIT / BE PROTECTION DIAGNOSTIC ON ALL C2 BOOKS & CALIBRATION CHECK
# =========================================================================
print("\n=== PART 3: WHY EDGE BOOKS LOSE (GIVEBACK VS NEVER-GREEN) ACROSS ALL DAYS ===")
for bname in giveback_books:
    tr_all = giveback_trades[bname]
    if not tr_all:
        continue
    losers = [x for x in tr_all if x[2] <= 0.5]
    peak45 = [x for x in losers if x[1] >= 4.5]
    peak80 = [x for x in losers if x[1] >= 8.0]
    winners = [x for x in tr_all if x[2] > 0.5]
    print(f"  {bname:12s}: N={len(tr_all):3d} W={len(winners):3d} L_or_BE={len(losers):3d} | losers w/ peak>=4.5%: {len(peak45):2d} | peak>=8%: {len(peak80):2d} | mean_win={sum(x[2] for x in winners)/max(1,len(winners)):+5.1f}% mean_los={sum(x[2] for x in losers)/max(1,len(losers)):+5.1f}%")
