import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()
quant_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

# Map (day, trigger_t, key) back to raw book trade in days_books
raw_trade_lookup = {}
for day, books in days_books.items():
    for bname, b in books.items():
        if isinstance(b, dict):
            for tr in b.get("trades", []):
                k = (day, round(float(tr.get("trigger_t") or tr.get("t_in") or 0.0), 1), tr.get("key"))
                raw_trade_lookup[k] = tr

wins, losses = [], []
for day, rec in quant_sim.items():
    for t in rec["trades"]:
        trig_k = (day, round(float(t.get("trigger_t") or t.get("t_in") or 0.0), 1), t.get("key"))
        raw = raw_trade_lookup.get(trig_k) or t
        if t["pnl_rs"] > 0:
            wins.append((t, raw))
        else:
            losses.append((t, raw))

print(f"Total Wins: {len(wins)}, Losses: {len(losses)}")

# Check advisors veto count
def check_vetoes(raw):
    adv = raw.get("advisors") or {}
    vetoes = [k for k, v in adv.items() if isinstance(v, dict) and v.get("veto")]
    return vetoes

win_veto_counts = [len(check_vetoes(r)) for _, r in wins]
loss_veto_counts = [len(check_vetoes(r)) for _, r in losses]

print(f"Avg Advisor Vetoes: Wins={sum(win_veto_counts)/len(win_veto_counts):.2f} | Losses={sum(loss_veto_counts)/len(loss_veto_counts):.2f}")

# Check specific advisor vetoes
from collections import Counter
win_adv_vetoes = Counter([v for _, r in wins for v in check_vetoes(r)])
loss_adv_vetoes = Counter([v for _, r in losses for v in check_vetoes(r)])

print("\nAdvisor Veto Frequency in Losses vs Wins:")
all_keys = set(win_adv_vetoes.keys()).union(set(loss_adv_vetoes.keys()))
for k in sorted(all_keys):
    l_c = loss_adv_vetoes.get(k, 0)
    w_c = win_adv_vetoes.get(k, 0)
    print(f"  Advisor {k:15s}: Losses={l_c:2d}/{len(losses)} ({l_c/len(losses)*100:4.1f}%) | Wins={w_c:2d}/{len(wins)} ({w_c/len(wins)*100:4.1f}%)")

# Check room to overhead resistance (sr_in room_up_pct / room_dn_pct)
def get_room(raw):
    sr = raw.get("sr_in") or {}
    rr = raw.get("rr") or ("CE" if "CE" in str(raw.get("key")) else "PE")
    if rr == "CE":
        return sr.get("room_up_pct")
    else:
        return sr.get("room_dn_pct")

w_rooms = [get_room(r) for _, r in wins if get_room(r) is not None]
l_rooms = [get_room(r) for _, r in losses if get_room(r) is not None]
if w_rooms and l_rooms:
    print(f"\nRoom to Wall/Extreme %: Wins avg={sum(w_rooms)/len(w_rooms):.1f}% (median={sorted(w_rooms)[len(w_rooms)//2]:.1f}%) | Losses avg={sum(l_rooms)/len(l_rooms):.1f}% (median={sorted(l_rooms)[len(l_rooms)//2]:.1f}%)")
