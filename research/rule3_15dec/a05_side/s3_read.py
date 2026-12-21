import json, side as S
rows = json.load(open(S.HERE + "/s2_grid.json"))
def pick(**kw):
    out = []
    for r in rows:
        k = r["kw"]
        if k is None: continue
        full = dict(minutes=60, lost_side=None, scope="family", block="same", loser_dir=None, loser_when="in", cand_dir=None, level=None, buf=0.0, sig=None, after="loss"); full.update(k)
        r["kw"] = full
        D = dict(minutes=60, lost_side=None, scope="family", block="same", loser_dir=None, loser_when="in", cand_dir=None, level=None, buf=0.0, sig=None, after="loss")
        want = dict(D); want.update(kw)
        if all((full[a] == b) if not callable(b) else b(full[a]) for a, b in want.items()): out.append(r)
    return out
ANY = lambda v: True
def tab(title, rs):
    print("\n" + title)
    for r in rs: print(S.show(r))
tab("CALLS vs PUTS, same side, family, by minutes", sorted(pick(minutes=ANY, lost_side=ANY), key=lambda r: (str(r["kw"]["lost_side"]), r["kw"]["minutes"] or 999)))
tab("FAMILY vs WHOLE ACCOUNT avoids the side, by minutes", sorted(pick(minutes=ANY, scope=ANY), key=lambda r: (r["kw"]["scope"], r["kw"]["minutes"] or 999)))
tab("LOSER WITH/AGAINST direction at its entry, family, by minutes", sorted(pick(minutes=ANY, loser_dir=lambda v: v is not None), key=lambda r: (str(r["kw"]["loser_dir"]), r["kw"]["minutes"] or 999)))
tab("LEVEL rule, family", sorted(pick(minutes=ANY, level="wrong", buf=ANY), key=lambda r: (r["kw"]["buf"], r["kw"]["minutes"] or 999)))
tab("LEVEL rule, account", sorted(pick(minutes=ANY, level="wrong", buf=ANY, scope="account"), key=lambda r: (r["kw"]["buf"], r["kw"]["minutes"] or 999)))
tab("SIDE x DIRECTION", [r for r in rows if r["group"] == "G5 side x direction"])
tab("CANDIDATE direction now, family", sorted(pick(minutes=ANY, cand_dir=lambda v: v is not None), key=lambda r: (str(r["kw"]["cand_dir"]), r["kw"]["minutes"] or 999)))
