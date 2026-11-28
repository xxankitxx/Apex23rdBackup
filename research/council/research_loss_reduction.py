"""
Research script to evaluate loss reduction and profit maximization for Normal Expansion (adv_expand)
Strictly causal, second-by-second execution on real FastLab tick data across all 18 normal sessions.
No future peak lookups, no overlapping trades, strict Fresh 1 Lakh daily reset.
"""
import copy
import numpy as np
import pandas as pd
from apex import fastlab as FL
from apex.engine.council import adv_expand as A

def simulate_strategy(strat_cls, strat_params=None, max_drawdown_stop=None, whipsaw_pause_s=0):
    """
    Simulates a strategy class across all 18 non-expiry FastLab sessions.
    Evaluates:
      - Strictly single position occupancy (one trade at a time)
      - Fills at ask+1s, exits at bid+1s
      - Daily 1 Lakh fresh start, intra-day whole-lot compounding
      - Round-trip 50 bps friction sensitivity
    """
    all_trades = []
    day_summaries = []

    for day in FL.days():
        D = FL.load_day(day)
        if D.dte0:
            continue
        L = FL.live_day(D)

        # Initialize strategy instance
        params = copy.deepcopy(strat_params) if strat_params else {}
        s = strat_cls(**params)
        
        # Step through session
        N = len(L.hm)
        flat_hm = (15 * 60) if L.dte0 else (15 * 60 + 20)
        black = D.get("black")

        pos = None
        pend = None
        trades = []
        consec_losses = 0
        pause_until = -1
        day_halted = False
        
        # Capital tracking for the day
        cap = 100000.0
        start_cap = 100000.0

        for i in range(N - 2):
            L.i = i
            
            # Check pending order execution
            if pend is not None:
                kind, a, i0 = pend
                if kind == "BUY":
                    k, rr, why = a
                    j = L.col.get((int(k), rr))
                    ask = L.ask[i, j] if j is not None else np.nan
                    live = j is not None and L.age[i, j] < 9e9
                    if live and np.isfinite(ask) and ask > 0 and not day_halted:
                        b = L.bid[i, j]
                        
                        # Size lots based on current capital
                        entry_px = float(ask)
                        lot_size = 65
                        lots = int(cap // (entry_px * lot_size))
                        if lots > 0:
                            qty = lots * lot_size
                            pos = {
                                "rr": rr, "strike": float(k), "j": j, "i_in": i,
                                "entry": entry_px, "qty": qty, "lots": lots,
                                "peak_bid": float(b) if np.isfinite(b) else entry_px,
                                "st": {}, "why": why, "blind_s": 0
                            }
                        pend = None
                    elif j is None or i - i0 >= FL.FILL_MAX_S:
                        pend = None
                elif L.age[i, pos["j"]] < 9e9 or i >= N - 3:
                    bid = float(L.bid[i, pos["j"]])
                    pnl_pts = bid - pos["entry"]
                    pnl_rs = pnl_pts * pos["qty"]
                    
                    # Update capital
                    cap += pnl_rs
                    
                    # Check drawdown stop
                    if max_drawdown_stop and cap <= start_cap * (1.0 - max_drawdown_stop):
                        day_halted = True
                        
                    # Check consecutive losses for whipsaw pause
                    if pnl_pts < 0:
                        consec_losses += 1
                        if whipsaw_pause_s > 0 and consec_losses >= 2:
                            pause_until = i + whipsaw_pause_s
                    else:
                        consec_losses = 0

                    trades.append(dict(
                        day=D["day"], i_in=pos["i_in"], i_out=i,
                        side=pos["rr"], K=pos["strike"],
                        e=pos["entry"], x=bid, qty=pos["qty"],
                        pnl_pts=pnl_pts, pnl_rs=pnl_rs,
                        ret=100.0 * (bid / pos["entry"] - 1.0),
                        why=a, tag=pos["why"],
                        peak=100.0 * (pos["peak_bid"] / pos["entry"] - 1.0)
                    ))
                    pos = None
                    pend = None
                continue

            # Position updates
            if pos is not None:
                b = L.bid[i, pos["j"]]
                if np.isfinite(b):
                    pos["peak_bid"] = max(pos["peak_bid"], float(b))
                if L.hm[i] >= flat_hm:
                    pend = ("SELL", "TIME (forced flat)", i + 1)
                    continue

            # Strategy step
            act = s.on_second(i, L, pos)
            if not act:
                continue

            if act[0] == "BUY" and pos is None:
                if day_halted or i < pause_until:
                    continue
                if black is not None and black[i]:
                    continue
                j = L.col.get((int(act[1]), act[2]))
                if j is not None and abs(L.delta[i, j]) >= 0.5:
                    pend = ("BUY", (act[1], act[2], act[3] if len(act) > 3 else ""), i + 1)
            elif act[0] == "SELL" and pos is not None:
                pend = ("SELL", act[1] if len(act) > 1 else "", i + 1)

        # Day summary
        day_pnl = cap - start_cap
        w = sum(1 for t in trades if t["pnl_pts"] > 0)
        l = sum(1 for t in trades if t["pnl_pts"] < 0)
        pts = sum(t["pnl_pts"] for t in trades)
        day_summaries.append(dict(
            day=D["day"], trades=len(trades), wins=w, losses=l,
            pts=pts, day_pnl=day_pnl, end_cap=cap
        ))
        all_trades.extend(trades)

    # Compute aggregate metrics
    df_trades = pd.DataFrame(all_trades)
    df_days = pd.DataFrame(day_summaries)
    
    total_trades = len(df_trades)
    total_wins = int((df_trades.pnl_pts > 0).sum()) if total_trades > 0 else 0
    total_losses = int((df_trades.pnl_pts < 0).sum()) if total_trades > 0 else 0
    loss_rate = (total_losses / total_trades) if total_trades > 0 else 0.0
    total_pts = float(df_trades.pnl_pts.sum()) if total_trades > 0 else 0.0
    total_pnl = float(df_days.day_pnl.sum())
    green_days = int((df_days.day_pnl > 0).sum())
    red_days = int((df_days.day_pnl < 0).sum())
    worst_day = float(df_days.day_pnl.min())
    best_day = float(df_days.day_pnl.max())
    
    # Friction sensitivity: 50 bps round-trip of entry notional
    if total_trades > 0:
        friction_per_trade = df_trades["e"] * df_trades["qty"] * 0.0050
        net_pts_with_friction = float((df_trades["pnl_pts"] - df_trades["e"] * 0.0050).sum())
        net_pnl_with_friction = total_pnl - float(friction_per_trade.sum())
    else:
        net_pnl_with_friction = 0.0

    return {
        "trades": total_trades,
        "wins": total_wins,
        "losses": total_losses,
        "loss_rate": round(loss_rate * 100, 2),
        "total_pts": round(total_pts, 2),
        "gross_pnl": round(total_pnl, 2),
        "net_pnl_50bp": round(net_pnl_with_friction, 2),
        "green_days": green_days,
        "red_days": red_days,
        "worst_day": round(worst_day, 2),
        "best_day": round(best_day, 2),
        "df_days": df_days,
        "df_trades": df_trades
    }

if __name__ == "__main__":
    res = simulate_strategy(A.Strategy)
    print("Baseline Standalone adv_expand:")
    for k in ["trades", "wins", "losses", "loss_rate", "total_pts", "gross_pnl", "net_pnl_50bp", "green_days", "red_days", "worst_day", "best_day"]:
        print(f"  {k}: {res[k]}")
