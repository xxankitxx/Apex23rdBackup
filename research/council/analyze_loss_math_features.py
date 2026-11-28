import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from apex.conductor import diary, account_sim
from apex.engine import conductor as cond

days_books, _ = diary.load_days("data/paper")
pool = cond.load_pool()
quant_sim = account_sim.simulate(days_books, pool, asof="all", policy="regime")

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

# Collect all numeric metrics from raw['edge_in'] and raw['signal']
numeric_keys = set()
for _, r in wins + losses:
    edge = r.get("edge_in") or {}
    sig = r.get("signal") or {}
    for k, v in list(edge.items()) + list(sig.items()):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            numeric_keys.add(k)

results = []
for k in sorted(numeric_keys):
    w_vals = []
    for _, r in wins:
        edge = r.get("edge_in") or {}
        sig = r.get("signal") or {}
        v = edge.get(k) if k in edge else sig.get(k)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            w_vals.append(v)
    l_vals = []
    for _, r in losses:
        edge = r.get("edge_in") or {}
        sig = r.get("signal") or {}
        v = edge.get(k) if k in edge else sig.get(k)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            l_vals.append(v)
    if len(w_vals) >= 20 and len(l_vals) >= 15:
        w_mean = sum(w_vals) / len(w_vals)
        l_mean = sum(l_vals) / len(l_vals)
        diff_pct = (w_mean - l_mean) / (abs(l_mean) + 1e-6) * 100.0
        results.append((k, len(w_vals), len(l_vals), w_mean, l_mean, diff_pct))

print(f"{'Metric':18s} | {'W_Count':7s} | {'L_Count':7s} | {'Win Mean':10s} | {'Loss Mean':10s} | {'Diff %':8s}")
print("-" * 75)
for k, nw, nl, wm, lm, diff in sorted(results, key=lambda x: -abs(x[5])):
    print(f"{k:18s} | {nw:7d} | {nl:7d} | {wm:10.3f} | {lm:10.3f} | {diff:+7.1f}%")
