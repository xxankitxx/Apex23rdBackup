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

def test_math_filter(filter_fn, label):
    res_all = {}
    for day in sorted(days_books):
        b = days_books[day]
        order_ = {n: i for i, n in enumerate(b)}
        members = sorted(cond.active_entries(pool, day, "all"), key=lambda e: cond.priority_key(e, order_))
        members = cond.shadow_members("regime", members, order_, day, "policy regime")

        def custom_admit(trig, m, t, taken, books, day_str=day):
            # Base regime admit (includes whipsaw, maxdd, level memory)
            v = cond.regime_admit(day_str, m, t, closed=taken, now_s=float(trig))
            if v: return v

            trig_k = (day_str, round(float(t.get("trigger_t") or t.get("t_in") or 0.0), 1), t.get("key"))
            raw = raw_trade_lookup.get(trig_k) or t
            return filter_fn(day_str, m, t, raw, taken)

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
    print(f"{label:45s} | PnL=Rs {tot_pnl:10,.2f} | Trades={tot_n:3d} ({tot_w}W/{tot_l}L, {wr:4.1f}%) | PF={pf:5.2f} | LosDays={l_days}")
    nov2 = res_all.get("2026-11-02", {}).get("pnl_rs", 0)
    nov3 = res_all.get("2026-11-03", {}).get("pnl_rs", 0)
    print(f"    --> Nov 2: {nov2:+9.2f} | Nov 3: {nov3:+9.2f}")
    return res_all

# Baseline
test_math_filter(lambda d, m, t, r, tk: None, "1. Current Quant Protected Baseline")

# Math Filter A: Futures Microstructure Alignment (fut_micro)
def filter_micro(d, m, t, r, tk):
    edge = r.get("edge_in") or {}
    micro = edge.get("fut_micro")
    if micro is not None:
        side = cond._side_of(t)
        # For a Call, microprice shouldn't be negative (selling pressure into bid)
        if side == "CE" and micro < -0.10:
            return "math veto (negative futures microprice pressure on Call)"
        # For a Put, microprice shouldn't be positive
        if side == "PE" and micro > 0.10:
            return "math veto (positive futures microprice pressure on Put)"
    return None

test_math_filter(filter_micro, "2. + Futures Microstructure Pressure (fut_micro)")

# Math Filter B: Impulse Range Exhaustion (imp_rng > 110 pts)
def filter_imp_exhaustion(d, m, t, r, tk):
    edge = r.get("edge_in") or {}
    imp_rng = edge.get("imp_rng")
    if imp_rng is not None and imp_rng > 115.0:
        return "math veto (impulse range exhaustion > 115 pts)"
    return None

test_math_filter(filter_imp_exhaustion, "3. + Impulse Range Exhaustion (imp_rng > 115 pts)")

# Math Filter C: Overhead Resistance Room (sr_in room < 2.5%)
def filter_room(d, m, t, r, tk):
    sr = r.get("sr_in") or {}
    side = cond._side_of(t)
    room = sr.get("room_up_pct") if side == "CE" else sr.get("room_dn_pct")
    if room is not None and room < 2.5:
        return f"math veto (insufficient room to wall: {room:.1f}% < 2.5%)"
    return None

test_math_filter(filter_room, "4. + Overhead Resistance Room (room < 2.5%)")

# Math Filter D: Combination of Microstructure + Exhaustion + Room
def filter_all_math(d, m, t, r, tk):
    v = filter_micro(d, m, t, r, tk)
    if v: return v
    v = filter_imp_exhaustion(d, m, t, r, tk)
    if v: return v
    v = filter_room(d, m, t, r, tk)
    if v: return v
    return None

test_math_filter(filter_all_math, "5. + COMBINATION OF ALL THREE MATH GATES")
