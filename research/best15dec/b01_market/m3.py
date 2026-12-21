SPECS = []
for g in ("ALL", "Leader", "Edge", "Breakout", "Leader+Edge", "Edge+Brk", "nonLeader"):
    for sd in ("*", "CE", "PE"):
        for th in (-10, -15, -20, -25, -30, -35, -40): SPECS.append((g, sd, [("mv15", None, th)]))
for g in ("ALL", "Leader+Edge", "Edge"):
    for k in ("mv10", "mv30", "mv5"):
        for th in (-10, -15, -20, -25, -30, -35, -40): SPECS.append((g, "*", [(k, None, th)]))
