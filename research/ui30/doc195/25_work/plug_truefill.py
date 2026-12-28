"""pytest plugin (agent 25): my patched truefill.py and the patch's new switch (off) stand in for the project's files. Nothing in the tree changes."""
import sys; sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work'); import hdr
import importlib.util,os,re,sys,apex.engine
from apex import config
_t=open('D:/ApexOptions/research/ui30/doc195/25_work/tree/apex/config.py',encoding='utf-8').read()
config.FILL_FLOOR_FROM=os.environ.get('FLOOR_ON') or re.search(r'^FILL_FLOOR_FROM = "([^"]+)"',_t,re.M).group(1)
_s=importlib.util.spec_from_file_location('apex.engine.truefill','D:/ApexOptions/research/ui30/doc195/25_work/tree/apex/engine/truefill.py')
_m=importlib.util.module_from_spec(_s); sys.modules['apex.engine.truefill']=_m; _s.loader.exec_module(_m); apex.engine.truefill=_m
assert hasattr(_m,'_floor')
