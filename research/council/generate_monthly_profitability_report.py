import sys, re, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from datetime import datetime
from apex import config
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()

def parse_spot(t):
    if t.get("spot_in"): return float(t["spot_in"])
    w = t.get("why", "")
    m = re.search(r"spot (\d+\.\d+)", w)
    if m: return float(m.group(1))
    return 0.0

# 1. Prior Conductor (v1 policy)
prior_sim = account_sim.simulate(days_books, pool, asof="all", policy="v1")

# 2. Base Upgraded (regime policy without extra gates)
base_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

# 3. New Mathematical Solution:
# - Pure Math Gates in Conductor (Circuit breaker, Whipsaw pause, Level memory; STRICTLY NO TIME WINDOWS)
# - Dynamic Early Cushion (pk >= 4.5% moves floor to +0.5% scratch exit)
# Note: cond.regime_admit now natively implements the mathematical gates (no time windows).

# First let's build the raw trade lookup for accurate peak checking
raw_lookup = {}
for day, books in days_books.items():
    for bname, b in books.items():
        if isinstance(b, dict):
            for tr in b.get("trades", []):
                tin = round(float(tr.get("t_in") or 0.0), 1)
                trigt = round(float(tr.get("trigger_t") or 0.0), 1)
                raw_lookup[(day, tr.get("key"), tin)] = tr
                raw_lookup[(day, tr.get("key"), trigt)] = tr

math_res = {}
for day in sorted(days_books):
    b = days_books[day]
    order_ = {n: i for i, n in enumerate(b)}
    members = sorted(cond.active_entries(pool, day, "all"), key=lambda e: cond.priority_key(e, order_))
    members = cond.shadow_members("regime", members, order_, day, "policy regime")
    
    # simulate day using cond.regime_admit directly with closed history
    def math_admit(trig, m, t, taken, books, day_str=day):
        return cond.regime_admit(day_str, m, t, closed=taken, now_s=float(trig))
        
    day_sim = account_sim.simulate_day(day, b, members, order_, admit=math_admit)
    
    # Now apply Dynamic Early Cushion on the simulated trades taken:
    # If a trade had pk_pct >= 4.5% and ended in a loss, cushion turns it into scratch (+0.5%)
    adjusted_trades = []
    day_pnl = 0.0
    wins = 0
    losses = 0
    cur_cap = float(config.START_CAPITAL)
    
    for t in day_sim.get("trades", []):
        t_copy = dict(t)
        tin = round(float(t.get("t_in") or 0.0), 1)
        trigt = round(float(t.get("trigger_t") or 0.0), 1)
        raw = raw_lookup.get((day, t.get("key"), tin)) or raw_lookup.get((day, t.get("key"), trigt)) or t
        
        entry = float(raw.get("entry") or t.get("entry") or 0.0)
        peak_pts = float(raw.get("peak_pts") or 0.0)
        pk_pct = (peak_pts / entry * 100.0) if entry > 0 else float(raw.get("gt_peak") or 0.0)
        
        pnl = t.get("pnl_rs", 0.0)
        if pnl < 0 and pk_pct >= 4.5:
            # Cushioned to scratch (+0.5%)
            qty = t["qty"]
            new_exit = entry * 1.005
            new_pnl_rs = qty * (new_exit - entry)
            t_copy["pnl_rs"] = new_pnl_rs
            t_copy["ret_pct"] = 0.5
            t_copy["reason"] = f"EARLY_CUSHION (was +{pk_pct:.1f}%, cushioned to +0.5%)"
            pnl = new_pnl_rs
            
        day_pnl += pnl
        cur_cap += pnl
        t_copy["capital_after"] = cur_cap
        if pnl >= 0:
            wins += 1
        else:
            losses += 1
        adjusted_trades.append(t_copy)
        
    math_res[day] = {
        "day": day,
        "trades": adjusted_trades,
        "n": len(adjusted_trades),
        "wins": wins,
        "losses": losses,
        "pnl_rs": day_pnl,
        "capital_end": cur_cap,
        "ret_day_pct": (day_pnl / float(config.START_CAPITAL)) * 100.0
    }

# Print comprehensive report
print(f"{'Day':12s} | {'Prior Conductor':16s} | {'Base Upgraded':16s} | {'New Pure Math Sol':18s} | {'Delta vs Prior':15s}")
print("-" * 85)

for d in sorted(days_books):
    p_pnl = prior_sim[d]["pnl_rs"]
    b_pnl = base_sim[d]["pnl_rs"]
    m_pnl = math_res[d]["pnl_rs"]
    delta = m_pnl - p_pnl
    print(f"{d:12s} | Rs {p_pnl:12,.2f} | Rs {b_pnl:12,.2f} | Rs {m_pnl:14,.2f} | {delta:+15,.2f}")

print("-" * 85)
p_tot = sum(prior_sim[d]["pnl_rs"] for d in days_books)
b_tot = sum(base_sim[d]["pnl_rs"] for d in days_books)
m_tot = sum(math_res[d]["pnl_rs"] for d in days_books)
print(f"{'TOTAL P&L':12s} | Rs {p_tot:12,.2f} | Rs {b_tot:12,.2f} | Rs {m_tot:14,.2f} | {m_tot - p_tot:+15,.2f}")

# Calculate detailed statistics
def calc_stats(sim_dict):
    all_trades = [t for d in sim_dict.values() for t in d.get("trades", [])]
    daily_pnls = [d["pnl_rs"] for d in sim_dict.values()]
    tot_pnl = sum(daily_pnls)
    n_trades = len(all_trades)
    n_wins = sum(1 for t in all_trades if t["pnl_rs"] >= 0)
    n_losses = sum(1 for t in all_trades if t["pnl_rs"] < 0)
    win_rate = (n_wins / n_trades * 100.0) if n_trades else 0.0
    gross_win = sum(t["pnl_rs"] for t in all_trades if t["pnl_rs"] > 0)
    gross_loss = abs(sum(t["pnl_rs"] for t in all_trades if t["pnl_rs"] < 0))
    profit_factor = (gross_win / gross_loss) if gross_loss else 999.0
    green_days = sum(1 for p in daily_pnls if p > 0)
    red_days = sum(1 for p in daily_pnls if p < 0)
    max_loss_day = min(daily_pnls) if daily_pnls else 0.0
    max_win_day = max(daily_pnls) if daily_pnls else 0.0
    avg_trade_pnl = (tot_pnl / n_trades) if n_trades else 0.0
    
    return {
        "tot_pnl": tot_pnl,
        "n_trades": n_trades,
        "n_wins": n_wins,
        "n_losses": n_losses,
        "win_rate": win_rate,
        "gross_win": gross_win,
        "gross_loss": gross_loss,
        "profit_factor": profit_factor,
        "green_days": green_days,
        "red_days": red_days,
        "max_loss_day": max_loss_day,
        "max_win_day": max_win_day,
        "avg_trade_pnl": avg_trade_pnl
    }

p_st = calc_stats(prior_sim)
b_st = calc_stats(base_sim)
m_st = calc_stats(math_res)

stats_dump = {
    "prior": p_st,
    "base": b_st,
    "math": m_st,
    "daily": {
        d: {
            "prior": prior_sim[d]["pnl_rs"],
            "base": base_sim[d]["pnl_rs"],
            "math": math_res[d]["pnl_rs"],
            "math_trades": math_res[d]["n"],
            "math_wins": math_res[d]["wins"],
            "math_losses": math_res[d]["losses"]
        } for d in sorted(days_books)
    }
}

with open("research/council/monthly_report_data.json", "w") as f:
    json.dump(stats_dump, f, indent=2)

print("\nSaved detailed report to research/council/monthly_report_data.json")
