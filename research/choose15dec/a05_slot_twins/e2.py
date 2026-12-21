import sys; sys.path.insert(0, r"D:\ApexOptions\research\choose15dec"); import kit as K
import common as C
D=C.load()
for b in ["c20_9x_r002","c20_9x_r004","spot_orb45_r002","spot_orb45_r003","spot_orb45_r005","noise_brk","apex_edge","edge_breakout","c20_9s"]:
    print(b, "absent on", [d[5:] for d in K.DAYS if b not in D[d]["books"]])
