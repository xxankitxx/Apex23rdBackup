"""ensemble step 4: freeze a schedule from specs.json into its own generator file (gen_<name>.py, the spec written in
literally) and score it with arena.evaluate. Usage: py -3.13 evalspec.py <spec name> <split,split> [note]"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import pandas as pd
import arena

TEMPLATE = '''"""ensemble scheduler, schedule {name} (frozen from specs.json; theme ensemble, 14 Nov). One generator, several simple
families, a schedule per day type: units (family, exit variant, window[, gate]) in priority order; see gen_lib.py
and fams.py. Tuned on the found split only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_lib

SPEC = {spec}
signals = gen_lib.make(SPEC, tag="{name}")
'''


def freeze(name):
    sp = json.load(open(os.path.join(HERE, "specs.json")))[name]
    spec = {k: [tuple(u) for u in v] for k, v in sp.items()}
    p = os.path.join(HERE, f"gen_{name}.py")
    open(p, "w").write(TEMPLATE.format(name=name, spec=repr(spec)))
    return p


if __name__ == "__main__":
    name = sys.argv[1]; splits = tuple(sys.argv[2].split(",")); note = sys.argv[3] if len(sys.argv) > 3 else ""
    p = os.path.join(HERE, f"gen_{name}.py")
    if "found" in splits or not os.path.exists(p):
        p = freeze(name)
    R = arena.evaluate(p, name=name, splits=splits, save=os.path.join(HERE, f"trades_{name}_{'_'.join(splits)}.parquet"))
    arena.report(R)
    arena.record("ensemble", f"{name}@{'+'.join(splits)}", R, note)
    R.to_csv(os.path.join(HERE, f"res_{name}_{'_'.join(splits)}.csv"), index=False)
