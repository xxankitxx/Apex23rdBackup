"""s20: how often does a RANDOM admission of the retest book clear the README's admission bar? (from s10's 300 draws)"""
import pandas as pd
R = pd.read_csv("s10_random_admit.csv")
ok = (R.dSum > 0) & (R.noBestDiff > 0) & (R.better >= 7)
print("random draws:", len(R), "| account sum up:", round((R.dSum > 0).mean(), 3), "| also positive without the best day:", round(((R.dSum > 0) & (R.noBestDiff > 0)).mean(), 3),
      "| also better on >= 7 of 13 days (clears the bar):", round(ok.mean(), 3))
print("sd of the account's sum under random admission:", round(R.dSum.std(), 1), "| sd of the simple sum of trade returns:", round(R.dSimple.std(), 1))
