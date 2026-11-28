"""s08: the account effect (lab.account + lab.compare) of the rules that matter in this aspect.
A veto is applied to EVERY pool book (a veto on c20_9y alone only hands the same entry to a sibling)."""
import sys
import time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import admit_veto, lab

t0 = time.time()
base = lab.account()
print("baseline (first call", round(time.time() - t0, 1), "s):")
lab.summary(base, show=True)
t0 = time.time()
_ = lab.account()
print("second call:", round(time.time() - t0, 2), "s")


def run(title, admit=None, members=None):
    print("\n-----", title)
    r = lab.account(members=members, admit=admit)
    s = lab.summary(r, show=True)
    print(f"  blocked triggers {s['blocked']}")
    c = lab.compare(r, base)
    return r, s, c


# R-019 / R-020 exactly as registered: each on its own book, the other pool books free
run("R-019 on c20_9y only (as registered), other pool books free",
    members=[{"book": "c20_9y", "rule": "R-019"}, "c20_9s", "c20_9v", "c20_9x", "c20_9t"])
run("R-019 on c20_9y and R-020 on c20_9s (as registered), other pool books free",
    members=[{"book": "c20_9y", "rule": "R-019"}, {"book": "c20_9s", "rule": "R-020"}, "c20_9v", "c20_9x", "c20_9t"])

# the family vote for the whole pool: a book is refused when fewer than ALL of the siblings registered before it fired
# in this second or the one before (the line is the book's own maximum: 9y 7, 9s 6, 9v 3, 9t 2, 9x 1)
FULL = {"c20_9y": 7, "c20_9s": 6, "c20_9v": 3, "c20_9t": 2, "c20_9x": 1}


def vote(trig, m, t, taken, books):
    w = t.get("weather_trig") or {}
    a = w.get("agree_same")
    if a is None:
        return None
    return "family vote" if a < FULL[m["book"]] else None


run("family vote on every pool book (agree_same below the book's own full count)", admit=vote)


def vote_ys(trig, m, t, taken, books):
    if m["book"] in ("c20_9y", "c20_9s"):
        return vote(trig, m, t, taken, books)
    return "not c20_9y / c20_9s" if m["book"] in ("c20_9v", "c20_9x", "c20_9t") else None


run("pool reduced to c20_9y + c20_9s, each with its vote (R-019, R-020)", admit=vote, members=["c20_9y", "c20_9s"])
run("pool reduced to c20_9y + c20_9s, no vote (the reference for the line above)", members=["c20_9y", "c20_9s"])

# the pair from s06/s07
run("VETO breadth900_dir < 0.5 and hw_at_ext30 < 0.05 (every pool book)",
    admit=admit_veto(lambda w: w["breadth900_dir"] < 0.5 and w["hw_at_ext30"] < 0.05))
run("VETO breadth900_dir < 0.45 and hw_at_ext30 < 0.05", admit=admit_veto(lambda w: w["breadth900_dir"] < 0.45 and w["hw_at_ext30"] < 0.05))
run("VETO breadth900_dir < 0.55 and hw_at_ext30 < 0.05", admit=admit_veto(lambda w: w["breadth900_dir"] < 0.55 and w["hw_at_ext30"] < 0.05))
run("VETO breadth900_dir < 0.5 and hw_at_ext30 < 0.10", admit=admit_veto(lambda w: w["breadth900_dir"] < 0.5 and w["hw_at_ext30"] < 0.10))

# near-misses of the single-item scan
run("VETO ep_n_cross < 8", admit=admit_veto(lambda w: w["ep_n_cross"] < 8))
run("VETO fn300 < 0", admit=admit_veto(lambda w: w["fn300"] < 0))
run("VETO hw_at_ext30 < 0.05", admit=admit_veto(lambda w: w["hw_at_ext30"] < 0.05))
run("VETO hw_at_ext30 < 0.216", admit=admit_veto(lambda w: w["hw_at_ext30"] < 0.216))
run("VETO breadth_dir < 0.25 (what 16 Nov's loser looked like)", admit=admit_veto(lambda w: w["breadth_dir"] < 0.25))
run("VETO hw_n_with <= 3", admit=admit_veto(lambda w: w["hw_n_with"] <= 3))
run("VETO breadth_net < 0 and bank_z < 0", admit=admit_veto(lambda w: w["breadth_net"] < 0 and w["bank_z"] < 0))
