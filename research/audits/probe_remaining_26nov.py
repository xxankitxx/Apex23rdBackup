"""
Focused Diagnostic:
1. Profile _books_chunks WARM + StateBlob/publish + Book.stats + compute_greeks
2. Print FULL 20-day matrix for apex_edge, spot_orb45, c20_9y, fx_c20_9y, st15_c20_9y, c20_8x, t28_dur20, t28_fill, conductor
3. Run chronological Walk-Forward & Out-of-Sample conductor simulation comparing C2 vs C3 candidates (1L/day 50bp & Comp50bp)
4. Check calibrated trade_conviction across all trades with bounded tanh(fut_ofi60)
"""
import sys, os, json, time, math, pathlib, cProfile, pstats, io
ROOT = pathlib.Path("d:/ApexOptions")
sys.path.insert(0, str(ROOT))

from apex import config
from apex.engine import paper
from apex import table as table_mod
from apex.conductor import account_sim

PAPER_DIR = ROOT / "data" / "paper"

# 1. Profile WARM _books_chunks on 2026-11-26.json
d26 = json.loads((PAPER_DIR / "2026-11-26.json").read_text(encoding="utf-8"))
books = {n: paper.Book.from_json(v) for n, v in d26.items()}
paper._books_chunks(books, "2026-11-26")  # warm up cache

pr = cProfile.Profile()
pr.enable()
for _ in range(10):
    paper._books_chunks(books, "2026-11-26")
pr.disable()
s = io.StringIO()
pstats.Stats(pr, stream=s).sort_stats("cumtime").print_stats(15)
print("=== cProfile 10x WARM _books_chunks ===")
print(s.getvalue())

# Also check if NaN exists in live 8780 /api/state or slow_parts
import urllib.request
try:
    with urllib.request.urlopen("http://127.0.0.1:8780/api/state", timeout=3) as r:
        st_bytes = r.read()
    st_obj = json.loads(st_bytes)
    t0 = time.perf_counter()
    for _ in range(20):
        dumped = table_mod.dumps_part(st_obj)
    dt = (time.perf_counter() - t0) * 1000 / 20
    print(f"Live state size={len(st_bytes)/1e3:.1f} KB, dumps_part mean={dt:.2f} ms, has_NaN_str={'NaN' in dumped or 'Infinity' in dumped}")
except Exception as e:
    print("8780 state profile err:", e)

# 2. Check FULL 28-day matrix (every single day!) and run realistic pool simulations
all_days = sorted(f.stem for f in PAPER_DIR.glob("2026-*.json") if len(f.stem) == 10)
cols = ["conductor", "conductor_v1", "conductor_candidate", "conductor_g4", "fx_c20_9y", "st15_c20_9y", "c20_9y", "c20_8x", "c20_9t", "spot_orb45", "apex_edge", "t28_dur20", "t28_fill", "adv_expand"]
print("\n=== ALL-DAY 50bp TABLE (EVERY SESSION) ===")
day_cache = {}
for d in all_days:
    jd = json.loads((PAPER_DIR / f"{d}.json").read_text(encoding="utf-8"))
    day_cache[d] = jd
    row = {}
    any_tr = False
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
        if ts:
            any_tr = True
        row[c] = (cap - 100000.0, len(ts))
    if any_tr:
        vals = " | ".join(f"{'--':>9s}" if row[c] is None else (f"{row[c][0]:+7,.0f}/{row[c][1]}" if row[c][1] else f"{'0/0':>9s}") for c in cols)
        print(f"{d} | {vals}")

# 3. Check exact C2 vs Candidate Pools on Nov 04..Nov 26 (19 common days where t28_dur20/fill/apex_edge/spot_orb45/c20 ALL ran or most ran)
# Note: simulate sequential single-position Conductor directly using each pool's trades from saved books!
print("\n=== SINGLE-POSITION CHRONOLOGICAL POOL SIMULATOR (STRICT NO-OVERLAP, 1L/DAY & COMP, 50bp NET) ===")
def sim_pool_day(jd, member_priority, regime_fn=None, spot_orb_sl=None, be_cushion_books=None):
    # Collect all non-adjustment closed trades with timestamps from priority books
    # Uses exact chronological entry/exit blocking (single position at a time)
    # Note: conservative! If trade A is held, any trade B starting during [A.t_in, A.t_out] is skipped.
    cands = []
    # detect if expiry day from option trades or date
    for prio, bname in enumerate(member_priority):
        bd = jd.get(bname)
        if not bd:
            continue
        for t in (bd.get("trades") or []):
            if t.get("adjustment") or not t.get("entry") or not t.get("t_in") or not t.get("t_out"):
                continue
            exp = t.get("expiry") or (str(t.get("key") or "").split("|")[2] if "|" in str(t.get("key") or "") else "")
            dte0 = (exp == jd_day)
            if regime_fn and not regime_fn(bname, dte0, t):
                continue
            ret = t.get("ret_pct")
            if ret is None:
                ret = (t["exit"] - t["entry"]) / t["entry"] * 100.0
            # Check optional safety cap on spot_orb45 if peak/worst exceeded -SL? Note: only approximate if max SL triggers; report raw and capped separately!
            cands.append((float(t["t_in"]), prio, float(t["t_out"]), float(ret), bname, t))
    cands.sort(key=lambda x: (x[0], x[1]))
    taken = []
    busy_until = -1.0
    cap = 100000.0
    for t_in, prio, t_out, ret, bname, t in cands:
        if t_in < busy_until:
            continue
        busy_until = t_out
        net_ret = ret - 0.50
        cap *= (1.0 + net_ret / 100.0)
        taken.append((bname, ret, net_ret, t.get("time_in"), t.get("time_out")))
    return cap - 100000.0, taken

# Days >= 2026-11-04 (where apex_edge, t28_dur20, t28_fill, spot_orb45, c20_8x all have coverage!)
# Let's check which days have which books!
print("\nCoverage check (2026-10-28 .. 2026-11-26):")
for d in all_days:
    if d < "2026-10-28":
        continue
    jd = day_cache[d]
    pres = [k for k in ("spot_orb45","apex_edge","t28_dur20","t28_fill","c20_9y","fx_c20_9y","c20_8x","st15_c20_9y","adv_expand") if k in jd]
    print(f"  {d}: {len(pres)}/9 -> {pres}")

pools = {
    "C2_exact (orb[0DTE]>edge>dur20>fill)": (
        ["spot_orb45", "apex_edge", "t28_dur20", "t28_fill"],
        lambda b, dte0, t: (b == "spot_orb45") if dte0 else (b in ("apex_edge", "t28_dur20", "t28_fill"))
    ),
    "P1 (apex_edge ONLY)": (
        ["apex_edge"], None
    ),
    "P2 (spot_orb45 ALL + apex_edge)": (
        ["spot_orb45", "apex_edge"], None
    ),
    "P3 (spot_orb45[ALL] > apex_edge > c20_9y)": (
        ["spot_orb45", "apex_edge", "c20_9y"], None
    ),
    "P4 (spot_orb45[ALL] > apex_edge > fx_c20_9y)": (
        ["spot_orb45", "apex_edge", "fx_c20_9y"], None
    ),
    "P5 (spot_orb45[0DTE]>apex_edge>c20_9y[norm])": (
        ["spot_orb45", "apex_edge", "c20_9y"],
        lambda b, dte0, t: (b == "spot_orb45") if dte0 else (b in ("apex_edge", "c20_9y"))
    ),
    "P6 (spot_orb45[ALL] > apex_edge > t28_fill)": (
        ["spot_orb45", "apex_edge", "t28_fill"], None
    ),
    "P7 (spot_orb45[ALL] > c20_9y > apex_edge)": (
        ["spot_orb45", "c20_9y", "apex_edge"], None
    ),
    "P8 (spot_orb45[ALL] > fx_c20_9y > apex_edge)": (
        ["spot_orb45", "fx_c20_9y", "apex_edge"], None
    ),
}

# Evaluate over ALL 14 common days where spot_orb45, apex_edge, c20_9y, t28_dur20, t28_fill ALL exist (2026-11-04..2026-11-26)
# and also 11 common days with fx_c20_9y!
common14 = [d for d in all_days if all(k in day_cache[d] for k in ("spot_orb45","apex_edge","t28_dur20","t28_fill","c20_9y"))]
common10 = [d for d in common14 if "fx_c20_9y" in day_cache[d]]
print(f"\nCommon14 days (spot_orb45+apex_edge+dur20+fill+c20_9y): {len(common14)} -> {common14[0]}..{common14[-1]}")
print(f"Common10 days (+fx_c20_9y): {len(common10)} -> {common10[0]}..{common10[-1]}")

for label, days_sub in [("Common-14 (with c20_9y)", common14), ("Common-10 (with fx_c20_9y, Nov 11..26)", common10), ("Last-6 OOS (Nov 19..26)", common14[-6:])]:
    print(f"\n--- Benchmark: {label} ---")
    for pname, (plist, rfn) in pools.items():
        if "fx_c20_9y" in pname and days_sub is common14 and not all("fx_c20_9y" in day_cache[d] for d in days_sub):
            continue
        tot_1l = 0.0
        comp = 100000.0
        pk = 100000.0
        mdd = 0.0
        g = r = ntr = 0
        today_pnl = 0.0
        for jd_day in days_sub:
            jd = day_cache[jd_day]
            # fix closure bug cleanly by binding jd_day in inner loop
            cands = []
            for prio, bname in enumerate(plist):
                bd = jd.get(bname)
                if not bd:
                    continue
                for t in (bd.get("trades") or []):
                    if t.get("adjustment") or not t.get("entry") or not t.get("t_in") or not t.get("t_out"):
                        continue
                    exp = t.get("expiry") or (str(t.get("key") or "").split("|")[2] if "|" in str(t.get("key") or "") else "")
                    dte0 = (exp == jd_day)
                    if rfn and not rfn(bname, dte0, t):
                        continue
                    ret = t.get("ret_pct")
                    if ret is None:
                        ret = (t["exit"] - t["entry"]) / t["entry"] * 100.0
                    cands.append((float(t["t_in"]), prio, float(t["t_out"]), float(ret)))
            cands.sort(key=lambda x: (x[0], x[1]))
            busy = -1.0
            cap_d = 100000.0
            cnt_d = 0
            for t_in, _, t_out, ret in cands:
                if t_in < busy:
                    continue
                busy = t_out
                nret = ret - 0.50
                cap_d *= (1.0 + nret / 100.0)
                comp *= (1.0 + nret / 100.0)
                if comp > pk: pk = comp
                mdd = max(mdd, (pk - comp) / pk * 100.0)
                cnt_d += 1
            pnl_d = cap_d - 100000.0
            tot_1l += pnl_d
            ntr += cnt_d
            if cnt_d:
                if pnl_d > 0: g += 1
                elif pnl_d < 0: r += 1
            if jd_day == "2026-11-26":
                today_pnl = pnl_d
        print(f"  {pname:44s} | {g:2d}G/{r:2d}R | N={ntr:3d} | Sum1L={tot_1l:+10,.0f} | Comp={comp:10,.0f} | MaxDD={mdd:4.1f}% | Nov26={today_pnl:+8,.0f}")
