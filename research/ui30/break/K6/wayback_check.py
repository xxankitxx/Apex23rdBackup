"""K6 part 5: what the start-up check says about a tree. No credentials are read: only dashboard_check(config, runtime=False)
and missing_dashboard_files, both of which open page files and the Nifty roster. Usage: wayback_check.py TREE RUN_APEX_FILE"""
import importlib.util, os, sys
tree, runfile = sys.argv[1:3]
os.environ["APEX_DATA"] = os.path.join(os.path.dirname(tree), "tmpdata")
os.environ["APEX_PORT"] = "9466"
sys.path.insert(0, tree); os.chdir(tree)
s = importlib.util.spec_from_file_location("run_apex_k6", runfile); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
from apex import config
assert os.path.normcase(os.path.abspath(config.STATIC_DIR)).startswith(os.path.normcase(os.path.abspath(tree))), config.STATIC_DIR
print(os.path.basename(tree), "with", runfile.replace("\\", "/").split("scratchpad/")[-1])
print("   missing_dashboard_files:", m.missing_dashboard_files(config.STATIC_DIR))
print("   dashboard_check:", m.dashboard_check(config, runtime=False))
