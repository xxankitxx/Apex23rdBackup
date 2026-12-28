"""Same closed candles through the option_swings.py of 23 Dec and today's. Only the rule file differs."""
import importlib.util, sys
ROOT = "D:/ApexOptions"
sys.path.insert(0, ROOT)
import os; os.environ["APEX_PORT"] = "9481"
import apex  # package for the relative imports

def load(name, path):
    spec = importlib.util.spec_from_file_location("apex." + name, path, submodule_search_locations=None)
    m = importlib.util.module_from_spec(spec); m.__package__ = "apex"
    spec.loader.exec_module(m)
    return m

old = load("option_swings_23dec", ROOT + "/research/ui30/build/before_mend_1720/apex/option_swings.py")
new = load("option_swings_now", ROOT + "/apex/option_swings.py")

def example(mod, traded):
    d = mod._Day('token')
    for i in range(361):                       # tests/test_avwap202.py example(): a valid 5-minute bounce, then one minute
        px = [102, 101, 99, 101, 103, 104, 104][i // 60]
        qty = i + 1 if traded or i < 300 else 300
        d.observe(i, px, 100., qty, (100., 1e6))
    return d.stage

for traded in (True, False):
    a, b = example(old, traded), example(new, traded)
    print("next minute traded" if traded else "next minute NOT traded",
          "| 23 Dec file: follow =", a["c5"]["follow"], "| today's file: follow =", b["c5"]["follow"],
          "| new keys:", sorted(set(b) - set(a)))
