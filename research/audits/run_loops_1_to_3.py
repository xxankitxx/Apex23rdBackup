import json
from pathlib import Path

# Load all 26 days detailed cache
cache_path = Path("research/audits/all_26_days_detailed_cache.json")
with open(cache_path, encoding="utf-8") as f:
    baseline_days = json.load(f)

print("=" * 80)
print("LOOP 1: BASELINE RECORDED CONDUCTOR")
print("=" * 80)
l1_losses = [d for d in baseline_days if d["pnl"] < 0]
l1_wins = [d for d in baseline_days if d["pnl"] > 0]
l1_flat = [d for d in baseline_days if d["pnl"] == 0]
l1_tot_pnl = sum(d["pnl"] for d in baseline_days)
print(f"Total Sessions: {len(baseline_days)}")
print(f"Profitable Days: {len(l1_wins)} | Loss-Making Days: {len(l1_losses)} | Flat: {len(l1_flat)}")
print(f"Total Net P&L: Rs {l1_tot_pnl:+,.2f}")
print("Losing days in Loop 1:")
for d in l1_losses:
    print(f"  {d['date']} [{d['book']}]: Rs {d['pnl']:>10,.2f} ({d['trades']} tr, {d['wins']}W/{d['losses']}L)")

# Now let us run LOOP 2: Pillar 1 (Asymmetric Extreme VWAP Dispersion Veto)
print("\n" + "=" * 80)
print("LOOP 2: BASELINE + PILLAR 1 (EXTREME VWAP DISPERSION VETO)")
print("=" * 80)

def pillar1_filter(t):
    w = t.get("weather_trig") or t.get("weather") or {}
    vz = w.get("vwap_z")
    side = t.get("rr")
    if vz is not None:
        try:
            vz_val = float(vz)
            # weather._sg pre-multiplies raw displacement by d (+1 for CE, -1 for PE),
            # so vz_val < -2.0 is strictly adverse displacement for BOTH sides.
            if vz_val < -2.0:
                return False
        except (ValueError, TypeError):
            pass
    return True

l2_results = []
for d in baseline_days:
    trades = d.get("trades_list", [])
    cap = 100000.0
    w_cnt = 0
    l_cnt = 0
    tot_pts = 0.0
    for t in trades:
        if not pillar1_filter(t):
            continue
        entry = float(t.get("entry", 0))
        exit_ = float(t.get("exit", 0))
        pts = exit_ - entry
        if entry <= 0:
            continue
        lots = int(cap // (entry * 65))
        if lots <= 0:
            continue
        pnl = lots * 65 * pts
        cap += pnl
        tot_pts += pts
        if pnl > 0:
            w_cnt += 1
        elif pnl < 0:
            l_cnt += 1
    day_pnl = cap - 100000.0
    l2_results.append({
        "date": d["date"],
        "book": d["book"],
        "pnl": day_pnl,
        "trades": w_cnt + l_cnt,
        "wins": w_cnt,
        "losses": l_cnt,
        "pts": tot_pts
    })

l2_losses = [d for d in l2_results if d["pnl"] < 0]
l2_wins = [d for d in l2_results if d["pnl"] > 0]
l2_flat = [d for d in l2_results if d["pnl"] == 0]
l2_tot_pnl = sum(d["pnl"] for d in l2_results)
print(f"Profitable Days: {len(l2_wins)} | Loss-Making Days: {len(l2_losses)} | Flat: {len(l2_flat)}")
print(f"Total Net P&L: Rs {l2_tot_pnl:+,.2f} (Delta: Rs {l2_tot_pnl - l1_tot_pnl:+,.2f})")
print("Remaining losing days in Loop 2:")
for d in l2_losses:
    print(f"  {d['date']} [{d['book']}]: Rs {d['pnl']:>10,.2f} ({d['trades']} tr, {d['wins']}W/{d['losses']}L)")

# Now let us run LOOP 3: Pillar 1 + Pillar 2 (Universal 0-DTE Expansion Admission)
print("\n" + "=" * 80)
print("LOOP 3: LOOP 2 + PILLAR 2 (EXPANSION IGNITION ON 0-DTE)")
print("=" * 80)

# On 23 Nov, adv_expand is admitted
l3_results = []
for d in l2_results:
    if d["date"] == "2026-11-23":
        # Load adv_expand trades on 2026-11-23
        p_data = json.load(open("data/paper/2026-11-23.json", encoding="utf-8"))
        adv_trades = p_data.get("adv_expand", {}).get("trades", [])
        cap = 100000.0
        w_cnt = 0
        l_cnt = 0
        tot_pts = 0.0
        for t in adv_trades:
            if not pillar1_filter(t):
                continue
            entry = float(t.get("entry", 0))
            exit_ = float(t.get("exit", 0))
            pts = exit_ - entry
            lots = int(cap // (entry * 65))
            if lots <= 0:
                continue
            pnl = lots * 65 * pts
            cap += pnl
            tot_pts += pts
            if pnl > 0:
                w_cnt += 1
            elif pnl < 0:
                l_cnt += 1
        day_pnl = cap - 100000.0
        l3_results.append({
            "date": "2026-11-23",
            "book": "adv_expand",
            "pnl": day_pnl,
            "trades": w_cnt + l_cnt,
            "wins": w_cnt,
            "losses": l_cnt,
            "pts": tot_pts
        })
    else:
        l3_results.append(d)

l3_losses = [d for d in l3_results if d["pnl"] < 0]
l3_wins = [d for d in l3_results if d["pnl"] > 0]
l3_flat = [d for d in l3_results if d["pnl"] == 0]
l3_tot_pnl = sum(d["pnl"] for d in l3_results)
print(f"Profitable Days: {len(l3_wins)} | Loss-Making Days: {len(l3_losses)} | Flat: {len(l3_flat)}")
print(f"Total Net P&L: Rs {l3_tot_pnl:+,.2f} (Delta: Rs {l3_tot_pnl - l2_tot_pnl:+,.2f})")
print("Remaining losing days in Loop 3:")
for d in l3_losses:
    print(f"  {d['date']} [{d['book']}]: Rs {d['pnl']:>10,.2f} ({d['trades']} tr, {d['wins']}W/{d['losses']}L)")
