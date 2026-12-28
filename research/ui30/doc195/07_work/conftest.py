"""Runs the project's own test fence (tests/conftest.py: throw-away data tree, switches, plain champion) and puts the CHANGED COPIES
of strike_levels.py and engine_main.py in the place of the shipped modules. AG07_OLD=1 leaves both as shipped."""
import importlib.util, os, sys
sys.path.insert(0, "D:/ApexOptions"); sys.path.insert(0, "D:/ApexOptions/tests"); sys.dont_write_bytecode = True
os.environ.setdefault("APEX_PORT", "8907")
import apex.engine
HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
OLD = apex.engine.strike_levels_shipped = _load("apex.engine.strike_levels_shipped", os.path.join(HERE, "orig", "strike_levels.py"))
if not os.environ.get("AG07_OLD"):
    apex.engine.strike_levels = _load("apex.engine.strike_levels", os.path.join(HERE, "new", "strike_levels.py"))
    apex.engine_main = _load("apex.engine_main", os.path.join(HERE, "new" if os.environ.get("AG07_P1") else "new_restart", "engine_main.py"))   # AG07_P1=1: patch 1 alone
_c = _load("project_conftest", "D:/ApexOptions/tests/conftest.py")
for _n in ("_isolated_data_tree", "_engine_switches_per_module", "_plain_champion", "pytest_configure"):
    globals()[_n] = getattr(_c, _n)
def pytest_report_header(config):
    from apex import engine_main
    return ["strike_levels: " + apex.engine.strike_levels.__file__, "engine_main: " + engine_main.__file__]
