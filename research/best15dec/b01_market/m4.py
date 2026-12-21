SPECS = []
for th in (35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 90): SPECS.append(("Breakout", "*", [("r15", th, None)]))
for th in (50, 60, 70, 80, 90, 100, 110, 120): SPECS.append(("Breakout", "*", [("r30", th, None)]))
for th in (5, 7, 9, 11, 13, 15, 18): SPECS.append(("Breakout", "*", [("mv1", th, None)]))
for th in (20, 25, 30, 35, 40, 45, 50): SPECS.append(("Breakout", "*", [("pb30", th, None)]))
for th in (0.75, 0.8, 0.85, 0.9, 0.95):
    SPECS.append(("Leader", "CE", [("pos", th, None)])); SPECS.append(("Leader", "*", [("pos", th, None)])); SPECS.append(("Leader", "PE", [("pos", th, None)]))
for th in (120, 150, 180, 210, 240): SPECS.append(("Leader", "*", [("d_opp", th, None)])); SPECS.append(("Leader", "CE", [("d_opp", th, None)]))
for th in (40, 50, 60, 70): SPECS.append(("Edge", "*", [("pb15", th, None)]))
