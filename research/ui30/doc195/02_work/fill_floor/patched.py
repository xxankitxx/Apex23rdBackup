"""pytest plugin: every test in this process sees the patched truefill and the new (switched-off) setting. Nothing in the tree changes."""
import importlib.util,sys,apex.engine
from apex import config
config.FILL_FLOOR_FROM=getattr(config,'FILL_FLOOR_FROM','9999-12-31')
_s=importlib.util.spec_from_file_location('apex.engine.truefill','D:/ApexOptions/research/ui30/doc195/02_work/fill_floor/truefill.py')
_m=importlib.util.module_from_spec(_s); sys.modules['apex.engine.truefill']=_m; _s.loader.exec_module(_m); apex.engine.truefill=_m
