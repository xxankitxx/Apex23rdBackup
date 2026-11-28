import sys, warnings
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
warnings.filterwarnings("ignore")
days = lab.fast_days()
ts = lab.play("c20_9y_ts", days); tp = lab.play("c20_9y_tp60", days); st = lab.play("c20_9y_st15", days)
key = lambda tr: [(t["i_in"], t["i_out"], t["K"], t["side"], round(t["ret"], 2)) for t in tr]
bad = 0
for d in days:
    want = tp[d] if d in lab.EXPIRY else st[d]
    same = key(ts[d]) == key(want)
    bad += not same
    print(d, "E" if d in lab.EXPIRY else " ", "trades", len(ts[d]), "day %+.1f" % lab.day_pct(ts[d]), "matches", "tp" if d in lab.EXPIRY else "st15", same)
print("mismatching days:", bad)
