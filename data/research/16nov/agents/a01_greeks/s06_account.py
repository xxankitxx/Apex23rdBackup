"""s06: what the near-miss vetoes do to the LIVE ACCOUNT (the five-book pool, first trigger wins), lab.account + lab.compare.

A veto applied to the account is not the same as a veto on c20_9y's own trades: a refused trigger leaves the account
flat, so the next trigger (often another pool book a few seconds later with a slightly different photograph, or a
later trade that would have been 'occupied') is taken instead. Every refusal is logged with the result the refused
trade went on to make (for the report only; the decision never reads it).
"""
import sys
import time
import pandas as pd

t0 = time.time()
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk
lab = gk.lab

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
gk.fast_books()
print("books loaded", round(time.time() - t0, 1), "s")
base = lab.account()
sb = lab.summary(base, show=True)

CANDS = sys.argv[1:] or [
    "range15 <= 35", "m_x10_rng15 >= 0.85", "opt_iv_chg5 <= -0.5", "opt_iv_chg5 <= -1.0", "prem_resp1 <= 0.9", "m_pstop_5 >= 0.4",
    "m_z10_15 >= 1.2", "m_p10_15 <= 0.20", "theta_pct >= 0.6", "e_iv_rv >= 3.0", "m_edge15_pct <= -6", "iv_vs_med >= 2.0",
    "prem_chg5_pct <= -10", "prem_off_hi15_pct >= 15", "spread_be_pts >= 0.7", "m_zstop5 <= 1.0"]
rows = []
for e in CANDS:
    log = []
    res = lab.account(admit=gk.veto_admit(e, log=log))
    s = lab.summary(res)
    c = lab.compare(res, base, show=False)
    ref = pd.DataFrame(log, columns=["book", "time_in", "ret"]) if log else pd.DataFrame(columns=["book", "time_in", "ret"])
    rows.append({"veto": e, "sum": s["sum_pct"], "d_sum": c["sum_diff"], "better": c["better"], "worse": c["worse"], "p_flip": c["p_signflip"],
                 "no_best": s["sum_without_best_day"], "days_up": s["days_up"], "worst": s["worst_day"], "trades": s["trades"],
                 "winners": s["winners"], "losers": s["losers"], "refusals": len(ref), "last5": round(sum(list(s["by_day"].values())[-5:]), 1),
                 "by_day_diff": " ".join(f"{v:+.0f}" for v in c["by_day"].values())})
out = pd.DataFrame(rows)
print(f"\nbaseline: sum {sb['sum_pct']:+.1f}, without best day {sb['sum_without_best_day']:+.1f}, days up {sb['days_up']}, trades {sb['trades']}, "
      f"winners {sb['winners']}, losers {sb['losers']}, last five sessions {sum(list(sb['by_day'].values())[-5:]):+.1f}")
print(out.to_string(index=False))
print("seconds", round(time.time() - t0, 1))
