from h import *
import sys
R = 2; NB = ["noise_brk"]; C = []
part = os.environ.get("PART", "a")
apos = lambda s, t: (s["pos"] if t["rr"] == "CE" else 1 - s["pos"])
if part == "a":
    for th in (0.05, 0.10, 0.15, 0.20, 0.25, 0.30): C.append(("NB |m15|<%.2f" % th, NB, None, lambda s, t, th=th: abs(s["m15"]) < th))
    for th in (0.10, 0.15, 0.20, 0.30): C.append(("NB |m30|<%.2f" % th, NB, None, lambda s, t, th=th: abs(s["m30"]) < th))
    for th in (0.10, 0.15, 0.20, 0.30): C.append(("NB PE |m30|<%.2f" % th, NB, "PE", lambda s, t, th=th: abs(s["m30"]) < th))
    for th in (0.10, 0.15, 0.20, 0.30): C.append(("ALL PE |m30|<%.2f" % th, None, "PE", lambda s, t, th=th: abs(s["m30"]) < th))
    for th in (0.10, 0.15, 0.20): C.append(("ALL any |m30|<%.2f" % th, None, None, lambda s, t, th=th: abs(s["m30"]) < th))
    for th in (0.10, 0.15, 0.20): C.append(("ALL PE |m15|<%.2f" % th, None, "PE", lambda s, t, th=th: abs(s["m15"]) < th))
    for th in (0.10, 0.15, 0.20): C.append(("ALL PE |m45|<%.2f" % th, None, "PE", lambda s, t, th=th: abs(s["m45"]) < th))
if part == "b":
    for th in (-0.3, -0.15, 0.0, 0.15): C.append(("NB against m30 by %.2f" % th, NB, None, lambda s, t, th=th: al(s, t, "m30") < th))
    for th in (-0.15, 0.0, 0.15): C.append(("NB against m15 by %.2f" % th, NB, None, lambda s, t, th=th: al(s, t, "m15") < th))
    for th in (-0.15, 0.0, 0.15): C.append(("NB against m45 by %.2f" % th, NB, None, lambda s, t, th=th: al(s, t, "m45") < th))
    for th in (2, 4, 6, 9, 12): C.append(("NB cross>%d" % th, NB, None, lambda s, t, th=th: s["cross"] > th))
    for th in (2, 4, 6, 9): C.append(("NB PE cross>%d" % th, NB, "PE", lambda s, t, th=th: s["cross"] > th))
    for th in (0.6, 0.8, 1.0, 1.2, 1.4): C.append(("NB rngrel<%.1f" % th, NB, None, lambda s, t, th=th: s["rngrel"] < th))
    for th in (0.6, 0.8, 1.0): C.append(("NB PE rngrel<%.1f" % th, NB, "PE", lambda s, t, th=th: s["rngrel"] < th))
    for th in (0.6, 0.7, 0.9): C.append(("NB pos<%.1f" % th, NB, None, lambda s, t, th=th: apos(s, t) < th))
    for th in (-0.3, -0.15, 0.0, 0.15): C.append(("NB PE gap<%.2f" % th, NB, "PE", lambda s, t, th=th: s["gap"] < th))
    for th in (0.0, 0.15): C.append(("NB PE gap>%.2f" % th, NB, "PE", lambda s, t, th=th: s["gap"] > th))
    C.append(("NB PE not expiry", NB, "PE", lambda s, t: not s["exp"])); C.append(("NB PE expiry", NB, "PE", lambda s, t: s["exp"]))
    C.append(("NB PE before 12", NB, "PE", lambda s, t: s["sec"] < 9900)); C.append(("NB PE after 12", NB, "PE", lambda s, t: s["sec"] >= 9900))
_a, _b = (os.environ.get("SL", "0:999").split(":")); C = C[int(_a):int(_b)]
for n, b, sd, f in C: ev(n, mk(b, sd, f), R)
