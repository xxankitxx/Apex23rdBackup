"""s02: version 1 of the five ideas (plus two controls), exactly as written before any result was seen.
For each: trades, days, winners, sum, sum without the best day, by day type, and the live account with the book
appended behind the live pool. Trades are saved in out_s02_v1.pkl."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import runlib as R
import ideas

res = R.run(ideas.V1)
R.save(res, "out_s02_v1.pkl")
T = R.table(res)
print()
for name in res:
    print(R.line(name, T[name]))
    print("    by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in sorted(T[name]["by_day"].items())))
    R.pooled(res[name], "a15_" + name)
    R.show_trades(res[name])
    print()
