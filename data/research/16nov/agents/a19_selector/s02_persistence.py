"""s02: does a book's past record in a scenario cell say anything about its next day in that cell?
No account here: every book's own paper trades, walk-forward. On day d each trade is labelled by the verdict of its
(book, cell) record on the EARLIER days: PASS / FAIL / THIN (too few trades or days to judge, or no record).
Then the trades of day d are scored. If PASS trades are no better than FAIL or THIN trades, no selector of this kind
can work, whatever the account does with it.

    py -3.13 -B s02_persistence.py            (about a minute)
"""
import sys

import numpy as np

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a19_selector")
import sel

SPECS = {"S0 none": (), "S1 exp,tod": ("exp", "tod"), "S2 exp,er": ("exp", "er"), "S3 tod,rw": ("tod", "rw"),
         "S4 exp,tod,er": ("exp", "tod", "er"), "S5 exp,tod,er,rw": ("exp", "tod", "er", "rw")}
TESTS = {"T1": sel.T1, "T2": sel.T(8, 4), "T3": sel.T(3, 2, median_day_pos=False), "T4": sel.T(5, 3, min_wr=0.5)}
RNG = np.random.default_rng(7)


def signflip(diff, n=20000):
    if len(diff) < 2:
        return float("nan")
    d = np.asarray(diff, float)
    s = RNG.choice([-1.0, 1.0], size=(n, len(d)))
    return float((np.abs((s * d).mean(axis=1)) >= abs(d.mean()) - 1e-12).mean())


def labelled(cells, test, evidence):
    """[(day, book, group, label, ret)] for every trade from the second session on."""
    V = {day: sel.verdicts(day, cells, test, evidence) for day in sel.DAYS[1:]}
    out = []
    for day, book, g, c, r, _occ in sel.records(cells):
        if day == sel.DAYS[0]:
            continue
        v = V[day].get((book if evidence == "book" else g, c))
        out.append((day, book, g, "PASS" if v is True else ("FAIL" if v is False else "THIN"), r))
    return out


def study(rows, universe):
    out = {"PASS": [], "FAIL": [], "THIN": []}
    by_day = {}
    for day, book, g, k, r in rows:
        if not universe(book, g):
            continue
        out[k].append(r)
        by_day.setdefault(day, {"PASS": [], "FAIL": [], "THIN": []})[k].append(r)
    res = {k: (len(v), float(np.mean(v)) if v else float("nan"), float(np.mean(np.asarray(v) > 0)) if v else float("nan")) for k, v in out.items()}
    diff, diff_pf = [], []
    for day in sorted(by_day):
        d = by_day[day]
        rest = d["FAIL"] + d["THIN"]
        if d["PASS"] and rest:
            diff.append(np.mean(d["PASS"]) - np.mean(rest))
        if d["PASS"] and d["FAIL"]:
            diff_pf.append(np.mean(d["PASS"]) - np.mean(d["FAIL"]))
    res["day_diff"] = (len(diff), float(np.mean(diff)) if diff else float("nan"), int(sum(x > 0 for x in diff)), signflip(diff))
    res["day_diff_pf"] = (len(diff_pf), float(np.mean(diff_pf)) if diff_pf else float("nan"), int(sum(x > 0 for x in diff_pf)), signflip(diff_pf))
    res["pass_day_means"] = {day[5:]: (len(by_day[day]["PASS"]), round(float(np.mean(by_day[day]["PASS"])), 2)) for day in sorted(by_day) if by_day[day]["PASS"]}
    return res


def show(tag, r):
    p, f, t = r["PASS"], r["FAIL"], r["THIN"]
    dd, dp = r["day_diff"], r["day_diff_pf"]
    print(f"{tag:26s} PASS n {p[0]:5d} mean {p[1]:+6.2f} wr {p[2]:.2f} | FAIL n {f[0]:5d} mean {f[1]:+6.2f} wr {f[2]:.2f} | THIN n {t[0]:5d} mean {t[1]:+6.2f} wr {t[2]:.2f} "
          f"| by day PASS-rest {dd[1]:+5.2f} ({dd[0]} d, + on {dd[2]}, p {dd[3]:.3f}) | PASS-FAIL {dp[1]:+5.2f} ({dp[0]} d, + on {dp[2]}, p {dp[3]:.3f})", flush=True)


if __name__ == "__main__":
    reps = set(sel.C20 + sel.REPS)
    ctl = set(sel.CONTROLS)
    U = {"all books": lambda b, g: True, "c20 group": lambda b, g: g == "c20", "not the c20 group": lambda b, g: g != "c20",
         "the 25 reps (no c20)": lambda b, g: b in reps and b not in sel.C20, "the 10 controls": lambda b, g: b in ctl}
    n = 0
    combos = [(sn, "T1") for sn in SPECS] + [("S1 exp,tod", tn) for tn in ("T2", "T3", "T4")]
    L = {}
    for sn, tn in combos:
        L[(sn, tn, "book")] = labelled(SPECS[sn], TESTS[tn], "book")
    for sn in SPECS:
        L[(sn, "T1", "group")] = labelled(SPECS[sn], sel.T1, "group")
    for un, uf in U.items():
        print(f"\n=== universe: {un} ===  (evidence: the book's own record)", flush=True)
        for sn, tn in combos:
            show(f"{sn} / {tn}", study(L[(sn, tn, "book")], uf)); n += 1
    for un in ("all books", "not the c20 group", "the 25 reps (no c20)"):
        print(f"\n=== universe: {un} ===  (evidence pooled over the signal group)", flush=True)
        for sn in SPECS:
            show(f"{sn} / T1 / group", study(L[(sn, "T1", "group")], U[un])); n += 1
    print("\nvariants in this script:", n)
    for un in ("the 25 reps (no c20)", "c20 group", "the 10 controls"):
        r = study(L[("S1 exp,tod", "T1", "book")], U[un])
        print(f"\nprimary (S1/T1/book), {un}: PASS trades by day (n, mean ret %): {r['pass_day_means']}")
