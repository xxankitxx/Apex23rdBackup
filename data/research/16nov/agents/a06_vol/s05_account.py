"""s05: what the near-misses of s03 / s04 do to the LIVE ACCOUNT (lab.account + lab.compare), not just to c20_9y's own
trade list. A blocked trigger frees the account for the next pool trigger, so the account effect can differ."""
import pandas as pd
from acct import run, base
from common import lab

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 90)
CANDS = [
    'w["vix_chg5"] < 0',
    'w["vix_chg5"] < -0.01',
    'w["vix_chg5"] < -0.05',
    'w["vix_chg15"] < 0',
    'w["vix_chg15"] < -0.05',
    'w["vix_chg30"] < 0',
    'w["opt_iv_chg5"] < 0',
    'w["atm_iv_chg5"] < 0',
    'w["strad_chg5"] < 0',
    'w["squeeze"] < 0.5',
    'w["squeeze"] < 0.4315',
    'w["range15"] < 38.32',
    'w["range15"] < 47.1',
    'w["atm_iv_day_pos"] < 0.041',
    'w["atm_iv_day_pos"] < 0.2',
    'w["rr100"] < -0.2545',
    'w["range_vs_norm"] > 1',
    'w["range_vs_norm"] > 1.127',
    'w["range_vs_norm"] > 1.2',
    'w["range_vs_strad"] > 1',
    'w["day_move_vs_strad"] > 1',
    'w["vix_spot_same5"] == True',
    'w["rv5_vs_norm"] < 1',
    'w["e_iv_rv"] > 3',
    'w["jump_z"] > 3',
]
print("baseline:"); lab.summary(base(), show=True)
rows = []
for e in CANDS:
    r = run(e)
    b = r["blk"]
    rows.append(dict(block_if=e, acct_sum=r["sum_new"], diff=r["diff"], better=r["better"], worse=r["worse"], p_flip=r["p_signflip"],
                     trades=r["trades"], W=r["winners"], L=r["losers"], days_up=r["days_up"], worst=r["worst"], wo_best=r["wo_best"],
                     base_blk=f'{b["n"]} ({b["win"]}W/{b["lose"]}L, {b["sum"]:+.0f} %, {b["days"]}d)'))
T = pd.DataFrame(rows)
print("\nblock_if = the veto; base_blk = the baseline account's own trades it removes; diff = new - baseline sum over 13 sessions\n")
print(T.to_string(index=False))
T.to_csv(__file__.replace("s05_account.py", "account_tests.csv"), index=False)
print("\nconditions tested at the account level here:", len(CANDS))
