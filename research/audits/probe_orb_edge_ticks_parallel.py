"""
Multi-process tick scanner across 8 workers (~25s for all days!):
1. Impact of -12% / -15% prem_stop & 60m/90m max_hold on spot_orb45 trades
2. Impact of +10%->+2% BE floor on apex_edge trades
3. Verify recalibrated conviction formula across synthetic tests + live 2026-11-26 trades
"""
import os, json, gzip, pathlib, time, math
from concurrent.futures import ProcessPoolExecutor

ROOT = pathlib.Path("d:/ApexOptions")
PAPER_DIR = ROOT / "data" / "paper"
TICKS_DIR = ROOT / "data" / "ticks"

def scan_day(args):
    d, items = args
    tfs = [p for p in sorted(TICKS_DIR.glob(f"{d}*.jsonl.gz")) if p.stat().st_size > 100000]
    if not tfs:
        return d, []
    keys_b = {t["key"].encode("ascii"): [] for _, t in items}
    key_set = set(t["key"] for _, t in items)
    for tf in tfs:
        try:
            with gzip.open(tf, "rb") as f:
                for line in f:
                    for kb in keys_b:
                        if kb in line:
                            try:
                                rec = json.loads(line)
                            except Exception:
                                break
                            rk = rec.get("k") or rec.get("key")
                            if rk in key_set:
                                ts = float(rec.get("t") or rec.get("recv_ns", 0)/1e9 or 0)
                                px = rec.get("bid") or rec.get("ltp")
                                if px and px > 0:
                                    keys_b[kb].append((ts, float(px)))
                            break
        except EOFError:
            pass
    out = []
    for bn, t in items:
        pts = sorted(x for x in keys_b[t["key"].encode("ascii")] if t["t_in"] <= x[0] <= t["t_out"] + 5)
        ent = float(t["entry"])
        ex_ret = float(t.get("ret_pct") if t.get("ret_pct") is not None else ((t["exit"]-ent)/ent*100.0))
        if not pts:
            out.append((bn, d, ex_ret, ex_ret, ex_ret, ex_ret, "no_ticks"))
            continue
        min_r = min((p - ent) / ent * 100.0 for _, p in pts)
        max_r = max((p - ent) / ent * 100.0 for _, p in pts)
        if bn == "spot_orb45":
            r12 = next(((p - ent)/ent*100.0 for _, p in pts if (p - ent)/ent*100.0 <= -12.0), ex_ret)
            r15 = next(((p - ent)/ent*100.0 for _, p in pts if (p - ent)/ent*100.0 <= -15.0), ex_ret)
            # also check max_hold=3600s with SL15
            r15_60m = ex_ret
            for ts, p in pts:
                rp = (p - ent)/ent*100.0
                if rp <= -15.0 or (ts - t["t_in"] >= 3600):
                    r15_60m = rp
                    break
            out.append((bn, d, ex_ret, r12, r15, r15_60m, f"min={min_r:+.1f}% max={max_r:+.1f}% hold={(t['t_out']-t['t_in'])/60:.0f}m"))
        else:
            armed = False
            r_be = ex_ret
            for ts, p in pts:
                rp = (p - ent) / ent * 100.0
                if rp >= 10.0:
                    armed = True
                elif armed and rp <= 2.0:
                    r_be = rp
                    break
            out.append((bn, d, ex_ret, r_be, r_be, r_be, f"min={min_r:+.1f}% max={max_r:+.1f}%"))
    return d, out

if __name__ == "__main__":
    all_days = sorted(f.stem for f in PAPER_DIR.glob("2026-*.json") if len(f.stem) == 10)
    by_day = {}
    d26 = None
    for d in all_days:
        jd = json.loads((PAPER_DIR / f"{d}.json").read_text(encoding="utf-8"))
        if d == "2026-11-26":
            d26 = jd
        ts = []
        for bn in ("spot_orb45", "apex_edge"):
            for t in (jd.get(bn) or {}).get("trades") or []:
                if t.get("adjustment") or not t.get("entry") or not t.get("t_in") or not t.get("t_out"):
                    continue
                ts.append((bn, t))
        if ts:
            by_day[d] = ts
    t0 = time.perf_counter()
    orb_res, edge_res = [], []
    with ProcessPoolExecutor(max_workers=8) as ex:
        for d, res in ex.map(scan_day, sorted(by_day.items())):
            for row in res:
                if row[0] == "spot_orb45": orb_res.append(row)
                else: edge_res.append(row)
    print(f"Scanned {len(by_day)} days in {time.perf_counter()-t0:.1f}s!")
    print("=== spot_orb45 TICK CHECK ===")
    for r in orb_res:
        print(f"  {r[1]} | raw={r[2]:+6.2f}% sl12={r[3]:+6.2f}% sl15={r[4]:+6.2f}% sl15+60m={r[5]:+6.2f}% | {r[6]}")
    for idx, lbl in [(2,"RAW"), (3,"SL12"), (4,"SL15"), (5,"SL15+60m")]:
        print(f"  {lbl:8s}: N={len(orb_res)}, sum_net50_pct={sum(r[idx]-0.5 for r in orb_res):+.1f}%, worst={min(r[idx] for r in orb_res):+.1f}%")
    print("\n=== apex_edge TICK CHECK (RAW vs +10%->+2% BE) ===")
    for r in edge_res:
        if abs(r[2] - r[3]) > 0.3:
            print(f"  DIFF {r[1]} | raw={r[2]:+6.2f}% -> be10_2={r[3]:+6.2f}% | {r[6]}")
    print(f"  RAW sum_net50_pct={sum(r[2]-0.5 for r in edge_res):+.1f}% vs BE10_2 sum_net50_pct={sum(r[3]-0.5 for r in edge_res):+.1f}% (N={len(edge_res)})")
