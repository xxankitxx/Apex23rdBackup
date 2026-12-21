import g2
NW = lambda m, **k: dict({"mins": m, "mode": "nowin"}, **k)
items = [
 ("c_gb75_nw30", {"mins": 75, "giveback": True}, NW(30)), ("c_gb75_nw40", {"mins": 75, "giveback": True}, NW(40)),
 ("c_gb70_adj40", {"mins": 70, "giveback": True}, {"mins": 40}), ("c_gb75_adj45", {"mins": 75, "giveback": True}, {"mins": 45}),
 ("c_40_nw30", {"mins": 40}, NW(30)), ("c_40_nw40", {"mins": 40}, NW(40)), ("c_50_nw40", {"mins": 50}, NW(40)),
 ("c_60_nw35", {"mins": 60}, NW(35)), ("c_60_nw45", {"mins": 60}, NW(45)), ("c_60_nw25", {"mins": 60}, NW(25)),
 ("c_75_nw40", {"mins": 75}, NW(40)), ("c_0_nw30", None, NW(30)), ("c_0_nw40", None, NW(40)),
 ("c_60_sideonly30", {"mins": 60}, {"mins": 30, "same_side": True, "side_only": True}),
 ("c_60_sideonly40", {"mins": 60}, {"mins": 40, "same_side": True, "side_only": True}),
 ("c_60lift30_off", {"mins": 60, "lift": 30}, None), ("c_60gb_off", {"mins": 60, "giveback": True}, None),
 ("c_60u13_off", {"mins": 60, "until": 13.0}, None), ("c_60u14_off", {"mins": 60, "until": 14.0}, None),
 ("c_60lift20_off", {"mins": 60, "lift": 20}, None), ("c_60lift40_off", {"mins": 60, "lift": 40}, None),
 ("placebo_p2_two_wins30", {"mins": 60}, {"mins": 30, "wins": True}),
 ("placebo_p1_other_side", {"mins": 60, "side": "opp"}, {"mins": 30}),
 ("placebo_p1_window_60_120", {"mins": 60, "shift": 60}, {"mins": 30}),
 ("placebo_p2_two_wins30_nop1", None, {"mins": 30, "wins": True}),
]
g2.batch("combo", items)
