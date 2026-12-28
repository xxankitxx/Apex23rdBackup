import importlib.util, sys, apex.engine as P
s = importlib.util.spec_from_file_location("apex.engine.agree", r"D:\ApexOptions\research\ui30\doc194\04_work\copy\apex\engine\agree.py")
m = importlib.util.module_from_spec(s); sys.modules["apex.engine.agree"] = m; s.loader.exec_module(m); P.agree = m
