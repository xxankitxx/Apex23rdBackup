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

for min_room in [2.0, 3.5, 5.0, 6.0, 8.0]:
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

            # Mathematical Risk/Reward Gate: Room to major resistance vs Target (10%)
            # Only vetoes if room is insufficient AND momentum isn't explosive (< 18 pts)
            sr = raw.get("sr_in") or {}
            side = cond._side_of(t)
            room = sr.get("room_up_pct") if side == "CE" else sr.get("room_dn_pct")
            w = raw.get("weather_trig") or {}
            mv300 = abs(float(w.get("mv300") or 0.0))

            if room is not None and room < min_room and mv300 < 18.0:
                # If room to resistance is tiny and we lack 18pt 5-min momentum to break it
                return f"math veto (insufficient room to resistance: {room:.1f}% < {min_room}%)"

            return None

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
    print(f"min_room={min_room:4.1f}% | PnL=Rs {tot_pnl:10,.2f} | Trades={tot_n:3d} ({tot_w}W/{tot_l}L, {wr:4.1f}%) | PF={pf:5.2f} | LosDays={l_days} | N2={nov2:+8.0f} | N3={nov3:+8.0f}")
