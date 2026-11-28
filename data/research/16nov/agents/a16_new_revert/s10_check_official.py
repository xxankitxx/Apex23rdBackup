"""s10: the hand-over class through lab.play itself (apex.fastlab.live_day built fresh, no cache of mine) on one day,
against the same day through revlib's cached LiveDay. The trades must be identical."""
import os
import pickle
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revlib as R  # noqa: E402
import rev_fbreak as FB  # noqa: E402

day = sys.argv[1] if len(sys.argv) > 1 else "2026-11-13"
off = R.lab.play(FB.Strategy, days=[day])[day]
mine = pickle.load(open(os.path.join(R.HERE, "out_s07.pkl"), "rb"))["fbreak"][day]
key = lambda t: (t["i_in"], t["i_out"], t["side"], t["K"], round(t["e"], 2), round(t["x"], 2), t["why"])  # noqa: E731
print(day, "official lab.play:", [key(t) for t in off])
print(day, "cached path     :", [key(t) for t in mine])
print("IDENTICAL" if [key(t) for t in off] == [key(t) for t in mine] else "DIFFERENT")
