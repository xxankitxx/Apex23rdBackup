"""Offline release guard for the trading boundary. Pass the tree your build was based on."""
import ast
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from apex import config


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)


def tree(text):
    return ast.dump(ast.parse(text))


def main(base):
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    base=git("rev-parse","--verify",base+"^{commit}").decode().strip()
    print("Reference",base)
    protected=["apex/engine","apex/rules","apex/predict","apex/table.py","apex/feed_breeze.py"]
    assert not git("diff","--name-only",base,"--",*protected)
    assert not git("ls-files","--others","--exclude-standard","--",*protected)
    path="apex/config.py"
    original=git("show",base+":"+path)
    assert tree(original)==tree((ROOT/path).read_bytes())
    print("Protected paths unchanged",*protected)
    print("Config syntax tree identical",hashlib.sha256(tree(original).encode()).hexdigest())
    for path in ("apex/engine/conductor.py","apex/engine/paper.py","apex/engine/truefill.py"):
        print(path,hashlib.sha256(git("show",base+":"+path)).hexdigest())
    def members(blob):
        return {f.name:ast.dump(f) for f in ast.parse(blob).body if isinstance(f,ast.FunctionDef)}
    old=members(git("show",base+":run_apex.py"))
    new=members((ROOT/"run_apex.py").read_bytes())
    for name in ["live_policy_defaults","child_env","live_policy_gate"]:
        assert old[name]==new[name]
    print("Unchanged live policy defaults, gate and child environment")
    checks=0
    for paise in [5, 550, 4415, 8800, 12085, 12445, 99995, 275505]:
        cost=paise*config.LOT_SIZE
        for balance in [0,1,cost-1,cost,cost+1,2*cost-1,2*cost,10_000_000,15_600_001]:
            lots=config.all_in_lots(balance/100,paise/100)
            assert lots*cost<=balance<(lots+1)*cost
            checks+=1
    print("PASS",checks,"whole-lot maximum-affordability boundaries. No strategy evaluation or market access.")


if __name__=="__main__":
    main(sys.argv[1])
