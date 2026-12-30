"""An example file, not a contestant."""
def top2_at_10():                                       # the owner's own rule: 10:00, top two by profit with 75 %+ won, out below 75 %
    st = {}
    def p(s):
        if st.get("day") != s.day: st.clear(); st["day"] = s.day; st["ex"] = None
        R = {}
        for x in s.done: R.setdefault(x.book, []).append(x.r)
        won = lambda b: sum(r > 0 for r in R[b]) / len(R[b])
        if s.min >= 45 and st["ex"] is None: st["ex"] = sorted((b for b in R if len(R[b]) >= 2 and won(b) >= .75), key=lambda b: -sum(R[b]))[:2]
        ex = [b for b in st["ex"] or [] if won(b) >= .75]; st["ex"] = ex if st["ex"] is not None else None
        for b in ["apex_edge", "spot_orb45"] + ex:
            for k, x in enumerate(s.sigs):
                if x.book == b: return k, "own"
    return p
MECHS = [dict(name="owner: top two at 10:00", how="example", make=top2_at_10)]
