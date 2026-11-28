"""
Experiment with Circuit Breaker and Whipsaw Pauses on Baseline adv_expand
"""
from apex.engine.council import adv_expand as A
from research.council.research_loss_reduction import simulate_strategy

print("=== EXPERIMENT 1: GATE 4 DRAWDOWN CIRCUIT BREAKER ===")
for dd in [None, 0.25, 0.20, 0.15, 0.12]:
    res = simulate_strategy(A.Strategy, max_drawdown_stop=dd)
    print(f"Max DD Stop: {dd}")
    print(f"  Trades: {res['trades']} (W: {res['wins']}, L: {res['losses']}, LossRate: {res['loss_rate']}%)")
    print(f"  Gross PnL: Rs {res['gross_pnl']:.2f} | Net (50bp): Rs {res['net_pnl_50bp']:.2f}")
    print(f"  Worst Day: Rs {res['worst_day']:.2f} | Best Day: Rs {res['best_day']:.2f} | Green/Red: {res['green_days']}/{res['red_days']}")

print("\n=== EXPERIMENT 2: GATE 5 WHIPSAW PAUSE ===")
for pause in [0, 900, 1800, 2700]:
    res = simulate_strategy(A.Strategy, whipsaw_pause_s=pause)
    print(f"Pause after 2 losses: {pause}s ({pause//60} min)")
    print(f"  Trades: {res['trades']} (W: {res['wins']}, L: {res['losses']}, LossRate: {res['loss_rate']}%)")
    print(f"  Gross PnL: Rs {res['gross_pnl']:.2f} | Net (50bp): Rs {res['net_pnl_50bp']:.2f}")
    print(f"  Worst Day: Rs {res['worst_day']:.2f} | Best Day: Rs {res['best_day']:.2f} | Green/Red: {res['green_days']}/{res['red_days']}")

print("\n=== EXPERIMENT 3: COMBINED GATE 4 (20%) + GATE 5 (30min) ===")
res = simulate_strategy(A.Strategy, max_drawdown_stop=0.20, whipsaw_pause_s=1800)
print(f"Combined 20% DD Stop + 30min Whipsaw Pause:")
print(f"  Trades: {res['trades']} (W: {res['wins']}, L: {res['losses']}, LossRate: {res['loss_rate']}%)")
print(f"  Gross PnL: Rs {res['gross_pnl']:.2f} | Net (50bp): Rs {res['net_pnl_50bp']:.2f}")
print(f"  Worst Day: Rs {res['worst_day']:.2f} | Best Day: Rs {res['best_day']:.2f} | Green/Red: {res['green_days']}/{res['red_days']}")
