import sys, time, g2
u = {"0": None, "13": 13.0, "14": 14.0}[sys.argv[1]]; t0 = time.time()
items = []
for mins in (40, 50, 60, 70, 75, 80):
    for lift in (None, 20, 25, 30, 35, 40):
        for gb in (False, True):
            items.append(("p1_m%d_l%s_gb%d_u%s" % (mins, lift or 0, gb, sys.argv[1]), {"mins": mins, "lift": lift, "giveback": gb, "until": u}, {"mins": 30}))
out = g2.batch("part1_u" + sys.argv[1], items); print("sec", round(time.time() - t0))
