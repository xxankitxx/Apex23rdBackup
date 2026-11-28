import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()

raw_trade_lookup = {}
for day, books in days_books.items():
    for bname, b in books.items():
        if isinstance(b, dict):
            for tr in b.get("trades", []):
                k = (day, round(float(tr.get("trigger_t") or tr.get("t_in") or 0.0), 1), tr.get("key"))
                raw_trade_lookup[k] = tr

def test_rule(rule_fn, name):
    res_all = {}
    for day in sorted(days_books):
        b = days_books[day]
        order_ = {n: i for i, n in enumerate(b)}
        members = sorted(cond.active_entries(pool, day, "all"), key=lambda e: cond.priority_key(e, order_))
        members = cond.shadow_members("regime", members, order_, day, "policy regime")

        def custom_admit(trig, m, t, taken, books, day_str=day):
            v = cond.regime_admit(day_str, m, t, closed=taken, now_s=float(trig))
            if v: return v

            trig_k = (day_str, round(float(t.get("trigger_t") or t.get("t_in") or 0.0), 1), t.get("key"))
            raw = raw_trade_lookup.get(trig_k) or t
            return rule_fn(day_str, m, t, raw, taken)

        res_all[day] = account_sim.simulate_day(day, b, members, order_, admit=custom_admit)

    tot_pnl = sum(r["pnl_rs"] for r in res_all.values())
    tot_n = sum(r["n"] for r in res_all.values())
    tot_w = sum(r["wins"] for r in res_all.values())
    tot_l = sum(r["losses"] for r in res_all.values())
    w_days = sum(1 for r in res_all.values() if r["pnl_rs"] > 0)
    l_days = sum(1 for r in res_all.values() if r["pnl_rs"] < 0)
    win_pnl = sum(r["pnl_rs"] for r in res_all.values() if r["pnl_rs"] > 0)
    loss_pnl = abs(sum(r["pnl_rs"] for r in res_all.values() if r["pnl_rs"] < 0))
    pf = round(win_pnl / loss_pnl, 2) if loss_pnl > 0 else 99.99
    wr = round(100.0 * tot_w / tot_n, 1) if tot_n else 0.0
    nov2 = res_all.get("2026-11-02", {}).get("pnl_rs", 0)
    nov3 = res_all.get("2026-11-03", {}).get("pnl_rs", 0)
    print(f"{name:45s} | PnL=Rs {tot_pnl:10,.2f} | Trades={tot_n:3d} ({tot_w}W/{tot_l}L, {wr:4.1f}%) | PF={pf:5.2f} | LosDays={l_days} | N2={nov2:+8.0f} | N3={nov3:+8.0f}")
    return res_all

# Baseline
test_rule(lambda d, m, t, r, tk: None, "1. Current Quant Protected Baseline")

# Idea 1: Sequential Loss Clustering Brake (If last 2 trades were losses, halt unless strong expansion)
def rule_loss_clustering(d, m, t, r, tk):
    if len(tk) >= 2:
        a, b = tk[-2], tk[-1]
        if a["pnl_rs"] < 0 and b["pnl_rs"] < 0:
            # 2 consecutive losses of any kind -> Require minimum 25 min pause
            dt = float(t.get("trigger_t") or t.get("t_in") or 0) - float(b.get("t_out") or 0)
            if dt < 1500.0: # 25 min
                return "math veto (consecutive dual loss clustering cool-down 25m)"
    return None

test_rule(rule_loss_clustering, "2. + Consecutive Dual Loss Cool-down (25m)")

# Idea 2: Consecutive Triple Loss Circuit Breaker (3 losses today -> day halt)
def rule_triple_loss_halt(d, m, t, r, tk):
    losses_today = sum(1 for x in tk if x["pnl_rs"] < 0)
    if losses_today >= 3:
        # Check if consecutive
        if len(tk) >= 3 and all(x["pnl_rs"] < 0 for x in tk[-3:]):
            return "math veto (3 consecutive losses in session: day halt)"
    return None

test_rule(rule_triple_loss_halt, "3. + 3 Consecutive Losses Day Halt")

# Idea 3: Trailing Daily Equity Lock (If peak day profit >= 15%, lock 50% of peak)
def rule_daily_equity_lock(d, m, t, r, tk):
    if tk:
        start_cap = 100000.0
        caps = [start_cap] + [x["capital_after"] for x in tk]
        peak = max(caps)
        gain = peak - start_cap
        if gain >= 15000.0: # peaked >= +15%
            floor = start_cap + 0.50 * gain # protect half the profit
            if caps[-1] <= floor:
                return f"math veto (daily equity floor: protecting Rs {0.50*gain:.0f} of peak +Rs {gain:.0f})"
    return None

test_rule(rule_daily_equity_lock, "4. + Trailing Daily Equity Floor (+15% arm, 50% keep)")

# Idea 4: Combination of Loss Clustering (25m) + Trailing Equity Lock
def rule_combo(d, m, t, r, tk):
    v = rule_loss_clustering(d, m, t, r, tk)
    if v: return v
    v = rule_daily_equity_lock(d, m, t, r, tk)
    if v: return v
    return None

test_rule(rule_combo, "5. + Dual Loss Cool-down (25m) + Daily Equity Lock")
