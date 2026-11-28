"""volnorm_mom finalist A (expiry days only): buy WITH a 15-minute move of at least 1.5 local realised sigmas.

z = mom900 / (rv1800 * sqrt(900)), rv1800 = per-second sigma from 15-s changes of the smoothed forward over the last
30 minutes (vm.local_rv). Read at each minute's last second (60 m + 59); fires every minute the condition holds (the
harness takes the next one when the account is free). Default expiry exits (the champion's expiry ladder).
Every input reads rows <= i."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\volnorm_mom")
import vm

L, TH = 900, 1.5


def signals(ctx):
    D = ctx["D"]
    if not D["dte0"]:
        return []
    z = vm.zser(ctx, L, "R")
    out = []
    for i in vm.minutes(1, 345):
        zi = z[i]
        if zi == zi:
            if zi >= TH:
                out.append((i, "CE", "vnm_exp"))
            elif zi <= -TH:
                out.append((i, "PE", "vnm_exp"))
    return out
