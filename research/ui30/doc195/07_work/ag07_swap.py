"""pytest plugin: puts the changed copies of strike_levels.py and engine_main.py in the place of the shipped modules, for the
project's own tests. Used as: PYTHONPATH=<this folder> pytest -p ag07_swap tests/test_x.py"""
import importlib.util, os, sys
sys.path.insert(0, "D:/ApexOptions"); os.environ.setdefault("APEX_PORT", "8907")
import apex.engine
HERE = os.path.dirname(os.path.abspath(__file__))
def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
apex.engine.strike_levels = _load("apex.engine.strike_levels", os.path.join(HERE, "new", "strike_levels.py"))
apex.engine_main = _load("apex.engine_main", os.path.join(HERE, "new_restart", "engine_main.py"))
def pytest_report_header(config): return ["strike_levels: " + apex.engine.strike_levels.__file__, "engine_main: " + sys.modules["apex.engine_main"].__file__]
