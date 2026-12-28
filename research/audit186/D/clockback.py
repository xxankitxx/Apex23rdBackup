"""Auditor D: a one-second backward step of the observer's wall clock. In-memory patch only."""
import sys, json
sys.path.insert(0, "D:/ApexOptions"); sys.dont_write_bytecode = True
import apex.option_swings as m
from prod_lib import feed, bounce, KEYS, EXP
def stage(h, view): return view["days"]["25000|PE"].get("stages"), view["days"]["25000|PE"]["bars"]
h = m.OptionSwings()
v = feed(h, 66*60+1, bounce(60, under_from=37), back=63*60+30)
print("as shipped  : PE stages", json.dumps(stage(h, v)[0]), "bars kept", stage(h, v)[1])
# proposed: a backward step no larger than GAP is a repeated look, not a new session
orig_update = m.OptionSwings.update
def update(self, elapsed, expiry, generation, samples, previous=None, wide=None):
    if self.day_last is not None and expiry and self.day_key == (expiry, generation) and 0 < self.day_last-int(elapsed) <= m.GAP:
        return self.view(self.day_last//60)
    return orig_update(self, elapsed, expiry, generation, samples, previous, wide)
m.OptionSwings.update = update
h = m.OptionSwings()
v = feed(h, 66*60+1, bounce(60, under_from=37), back=63*60+30)
print("with the fix: PE stages", json.dumps(stage(h, v)[0]), "bars kept", stage(h, v)[1])
