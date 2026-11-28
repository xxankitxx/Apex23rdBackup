"""s05: the trades the live account copied from a book OTHER than c20_9y. Was c20_9y flat at that second (so the
sibling took a trade the leader had refused or was not offered), and what did they cost? Pool against c20_9y alone, by day."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import pandas as pd

pd.set_option("display.width", 260)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 300)

df = lab.trades()
B = lab.books_by_day()
base = lab.account()
yal = lab.account(members=["c20_9y"])

y = df[df.book == "c20_9y"]
rows = []
for day in lab.DISCOVERY:
    yd = y[y.day == day]
    for t in base[day]["trades"]:
        if t["src"] == "c20_9y":
            continue
        trig = t["trigger_t"]
        # what was c20_9y doing at that second?
        holding = yd[(yd.t_in <= trig) & (yd.t_out > trig)]
        last_exit = yd[yd.t_out <= trig].t_out.max() if len(yd[yd.t_out <= trig]) else None
        same = yd[(yd.t_in - t["t_in"]).abs() <= 2]
        st = "holding its own trade" if len(holding) else ("flat" + (f", {trig - last_exit:.0f} s after its last exit" if last_exit else ", no trade yet"))
        w = None
        for bt in B[day][t["src"]]["trades"]:
            if abs(bt["t_in"] - t["t_in"]) < 1 and bt["key"] == t["key"]:
                w = bt.get("weather_trig") or {}
        rows.append({"day": day, "expiry": day in lab.EXPIRY, "time_in": t["time_in"], "owner": t["src"], "rr": t["rr"], "entry": t["entry"],
                     "ret_pct": round(t["ret_pct"], 1), "reason": (t["reason"] or "").replace("COUNCIL ", ""), "c20_9y_then": st,
                     "iv_vs_med": (w or {}).get("iv_vs_med"), "wall_ahead": (w or {}).get("gex_wall_ahead"), "wall_room": (w or {}).get("wall_room"),
                     "mins_open": (w or {}).get("mins_open")})
R = pd.DataFrame(rows)
print("account trades copied from a book other than c20_9y:")
print(R.to_string(index=False))
print()
print(R.groupby(["expiry", "owner"]).agg(n=("ret_pct", "size"), winners=("ret_pct", lambda s: int((s > 0).sum())), sum=("ret_pct", "sum"), mean=("ret_pct", "mean")).round(1).to_string())
print()
print(R.groupby(["expiry"]).agg(n=("ret_pct", "size"), winners=("ret_pct", lambda s: int((s > 0).sum())), sum=("ret_pct", "sum"), mean=("ret_pct", "mean")).round(1).to_string())
print()
print(R.groupby(["expiry", "c20_9y_then"]).agg(n=("ret_pct", "size"), winners=("ret_pct", lambda s: int((s > 0).sum())), sum=("ret_pct", "sum")).round(1).to_string())

print("\npool against c20_9y alone, by day:")
print("day         expiry  pool    9y_alone  diff   pool_trades  9y_trades")
for day in lab.DISCOVERY:
    a, b = base[day]["ret_day_pct"], yal[day]["ret_day_pct"]
    print(f"{day}  {str(day in lab.EXPIRY):6s} {a:+7.1f}  {b:+7.1f}  {b - a:+6.1f}   {base[day]['n']:3d}  {yal[day]['n']:3d}")
print("\nc20_9y alone against the pool:")
lab.compare(yal, base)
ed = [d for d in lab.DISCOVERY if d in lab.EXPIRY]
nd = [d for d in lab.DISCOVERY if d not in lab.EXPIRY]
print("expiry days only:")
lab.compare({d: yal[d] for d in ed}, {d: base[d] for d in ed})
print("normal days only:")
lab.compare({d: yal[d] for d in nd}, {d: base[d] for d in nd})

# trades of c20_9y the pooled account MISSED (occupied by a sibling's trade) on each day
print("\nc20_9y trades the pooled account did not take:")
for day in lab.DISCOVERY:
    took = {(round(t["t_in"]), t["key"]) for t in base[day]["trades"]}
    for _, r in y[y.day == day].iterrows():
        if (round(r.t_in), r.key) not in took:
            print(f"  {day} {r.time_in} {r.rr} entry {r.entry:.1f} ret {r.ret_pct:+.1f} {r.reason}")
