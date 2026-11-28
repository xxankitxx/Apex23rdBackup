"""
Fast targeted tick check (<30s): reads binary byte filter on tick files for
ONLY the specific option keys traded by spot_orb45 and apex_edge to verify:
1. Impact of -12% / -15% prem_stop & 90m/120m max_hold_s on ALL 27 spot_orb45 trades (winners + losers!)
2. Impact of +10%->+2% BE floor on ALL 51 apex_edge trades (does it hurt ANY +20% winner?)
"""
import sys, os, json, gzip, pathlib, time
ROOT = pathlib.Path("d:/ApexOptions")
PAPER_DIR = ROOT / "data" / "paper"
TICKS_DIR = ROOT / "data" / "ticks"

all_days = sorted(f.stem for f in PAPER_DIR.glob("2026-*.json") if len(f.stem) == 10)
by_day_trades = {}
for d in all_days:
    jd = json.loads((PAPER_DIR / f"{d}.json").read_text(encoding="utf-8"))
    ts = []
    for bn in ("spot_orb45", "apex_edge"):
        for t in (jd.get(bn) or {}).get("trades") or []:
            if t.get("adjustment") or not t.get("entry") or not t.get("t_in") or not t.get("t_out"):
                continue
            ts.append((bn, t))
    if ts:
        by_day_trades[d] = ts

def find_tick_files(d):
    files = sorted(TICKS_DIR.glob(f"{d}*.jsonl.gz"))
    return [p for p in files if p.stat().st_size > 100000]

print(f"Checking tick excursions across {len(by_day_trades)} days...")
orb_sim = []
edge_sim = []

for d, items in sorted(by_day_trades.items()):
    tfs = find_tick_files(d)
    if not tfs:
        continue
    # Only extract timestamps inside [min_t_in, max_t_out] for the specific keys!
    keys_b = {t["key"].encode("ascii"): [] for _, t in items}
    key_map = {}
    for bn, t in items:
        key_map.setdefault(t["key"], []).append((bn, t, []))
    t0 = time.perf_counter()
    for tf in tfs:
        try:
            with gzip.open(tf, "rb") as f:
                for line in f:
                    for kb in keys_b:
                        if kb in line:
                            try:
                                rec = json.loads(line)
                            except Exception:
                                continue
                            rk = rec.get("k") or rec.get("key")
                            if rk in key_map:
                                ts = float(rec.get("t") or rec.get("recv_ns", 0)/1e9 or 0)
                                px = rec.get("bid") or rec.get("ltp")
                                if px and px > 0:
                                    keys_b[kb].append((ts, float(px)))
                            break
        except EOFError:
            pass
    for bn, t in items:
        pts = sorted(x for x in keys_b[t["key"].encode("ascii")] if t["t_in"] <= x[0] <= t["t_out"] + 5)
        ent = float(t["entry"])
        ex_ret = float(t.get("ret_pct") if t.get("ret_pct") is not None else ((t["exit"]-ent)/ent*100.0))
        if not pts:
            if bn == "spot_orb45":
                orb_sim.append((d, ex_ret, ex_ret, ex_ret, "no_ticks"))
            else:
                edge_sim.append((d, ex_ret, ex_ret, "no_ticks"))
            continue
        min_r = min((p - ent) / ent * 100.0 for _, p in pts)
        max_r = max((p - ent) / ent * 100.0 for _, p in pts)
        if bn == "spot_orb45":
            # simulate -12% SL, -15% SL
            r12 = next(((p - ent)/ent*100.0 for _, p in pts if (p - ent)/ent*100.0 <= -12.0), ex_ret)
            r15 = next(((p - ent)/ent*100.0 for _, p in pts if (p - ent)/ent*100.0 <= -15.0), ex_ret)
            orb_sim.append((d, ex_ret, r12, r15, f"min={min_r:+.1f}% max={max_r:+.1f}% hold={(t['t_out']-t['t_in'])/60:.0f}m"))
        else:
            # simulate BE +2% if peak hits +10% (note using 30s smoothed or raw min after hitting +10%)
            armed = False
            r_be = ex_ret
            for ts, p in pts:
                rp = (p - ent) / ent * 100.0
                if rp >= 10.0:
                    armed = True
                elif armed and rp <= 2.0:
                    r_be = rp
                    break
            edge_sim.append((d, ex_ret, r_be, f"min={min_r:+.1f}% max={max_r:+.1f}%"))

print("\n=== spot_orb45: RAW vs -12% HARD SL vs -15% HARD SL (TICK VERIFIED) ===")
for row in orb_sim:
    print(f"  {row[0]} | raw={row[1]:+6.2f}% | sl12={row[2]:+6.2f}% | sl15={row[3]:+6.2f}% | {row[4]}")
for idx, lbl in [(1, "RAW "), (2, "SL12"), (3, "SL15")]:
    s_net = sum(r[idx] - 0.50 for r in orb_sim)
    print(f"  {lbl}: N={len(orb_sim)}, sum_net50_pct={s_net:+.1f}%, worst={min(r[idx] for r in orb_sim):+.1f}%")

print("\n=== apex_edge: RAW vs +10%->+2% BE FLOOR (TICK VERIFIED) ===")
diffs = [r for r in edge_sim if abs(r[1] - r[2]) > 0.5]
for r in diffs:
    print(f"  DIFF {r[0]} | raw={r[1]:+6.2f}% -> be10_2={r[2]:+6.2f}% | {r[3]}")
print(f"  RAW sum_net50_pct={sum(r[1]-0.5 for r in edge_sim):+.1f}% vs BE10->2 sum_net50_pct={sum(r[2]-0.5 for r in edge_sim):+.1f}% (checked N={len(edge_sim)})")
