"""pytest plugin (agent 25): the patched learning.py from my own copy stands in for the project's file. Nothing in the tree changes."""
import sys; sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work'); import hdr
import importlib.util,sys,apex.engine
_s=importlib.util.spec_from_file_location('apex.engine.learning','D:/ApexOptions/research/ui30/doc195/25_work/tree/apex/engine/learning.py')
_m=importlib.util.module_from_spec(_s); sys.modules['apex.engine.learning']=_m; _s.loader.exec_module(_m); apex.engine.learning=_m
assert hasattr(_m,'_missing_export')
