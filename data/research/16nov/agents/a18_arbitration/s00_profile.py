import sys, time, cProfile, pstats
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
lab.account()
t = time.time(); lab.account(members=["c20_9y"]); print("one book", time.time() - t)
t = time.time(); lab.account(); print("five books", time.time() - t)
pr = cProfile.Profile(); pr.enable(); lab.account(); pr.disable()
pstats.Stats(pr).sort_stats("cumulative").print_stats(18)
