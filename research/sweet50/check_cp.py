"""The ENGINE's own goal rule (apex.engine.conductor.climb_goal, conductor_cp) run on the bench: must give docs/246's figures for rule A."""
import sys
sys.path[:0] = ["D:/ApexOptions/research/sweet50", "D:/ApexOptions"]
import bench as B
from apex.engine.conductor import climb_goal
def make():
    def p(s):
        for b in ("apex_edge", "spot_orb45"):
            for k, x in enumerate(s.sigs):
                if x.book == b:
                    c = 1e5 * (1 + s.pnl / 100); g = climb_goal(c, c); return k, f"sell +{g:g}, stop -10" if g else "stop -10"
    return p
if __name__ == "__main__":
    for name in sys.argv[1:] or ["old"]:
        P = B.load(name)
        for t, days in ((name, None),) + ((("open 30", [d for d in P["days"] if d not in P["hidden"]]), ("hidden 18", P["hidden"])) if P["hidden"] else ()):
            print(B.line("pair, " + t, B.stat(B.run(B.pair, name), days))); print(B.line("conductor_cp, " + t, B.stat(B.run(make, name), days)))
