import sys, g2
part = int(sys.argv[1])
L1 = [0, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80]; L2 = [0, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]
items = [("g_%d_%d" % (a, b), {"mins": a}, {"mins": b}) for a in L1 for b in L2]
n = len(items) // 2
g2.batch("grid%d" % part, items[:n] if part == 0 else items[n:])
