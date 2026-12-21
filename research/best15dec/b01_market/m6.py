SPECS = []
for a in (5, 7, 9, 11, 13):
    for b in (15, 20, 25, 30, 35): SPECS.append(("Breakout", "*", [("mv1", a, None), ("pb15", b, None)]))
for b in (15, 20, 25, 30, 35, 40): SPECS.append(("Breakout", "*", [("pb15", b, None)]))
E20 = ("Edge", "*", [("mv15", None, -20)]); E25 = ("Edge", "*", [("mv15", None, -25)]); E15 = ("Edge", "*", [("mv15", None, -15)])
BP = ("Breakout", "*", [("mv1", 9, None), ("pb15", 27, None)]); BP2 = ("Breakout", "*", [("mv1", 9, None), ("pb15", 20, None)]); B40 = ("Breakout", "*", [("pb30", 40, None)]); BR = ("Breakout", "*", [("r15", 60, None)]); BM = ("Breakout", "*", [("mv1", 11, None)])
L9 = ("Leader", "CE", [("pos", 0.9, None)]); L85 = ("Leader", "CE", [("pos", 0.85, None)])
for combo in ([E20, BP], [E25, BP], [E15, BP], [E20, BP2], [E20, B40], [E25, B40], [E20, BR], [E25, BR], [E20, BM], [E20, BP, L9], [E25, BP, L9], [E20, BP, L85], [E25, B40, L9], [E20, BR, L9], [E25, BR, L9], [E20, BM, L9], [BP, L9], [E20, L9], [E25, L9]):
    SPECS.append(("any", combo))
