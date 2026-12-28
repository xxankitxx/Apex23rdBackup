"""Runs the project's own test of this number (tests/test_pair_odds_24dec.py, unchanged) against a patched copy: py -3.13 own_tests.py b|c"""
import importlib.util, inspect, sys
from pathlib import Path
H=Path(__file__).parent; ROOT=H.parents[4]; sys.path.insert(0,str(ROOT))
import apex.engine
s=importlib.util.spec_from_file_location('apex.engine.summit_odds',H/sys.argv[1]/'apex/engine/summit_odds.py'); m=importlib.util.module_from_spec(s); sys.modules['apex.engine.summit_odds']=m; s.loader.exec_module(m); apex.engine.summit_odds=m
t=importlib.util.spec_from_file_location('t',ROOT/'tests/test_pair_odds_24dec.py'); T=importlib.util.module_from_spec(t); t.loader.exec_module(T); assert T.O is m
class MP:
    def setattr(self,o,k,v): self.u=(o,k,getattr(o,k)); setattr(o,k,v)
n=0
for k,f in list(vars(T).items()):
    if k.startswith('test_'):
        mp=MP()
        f(**({'monkeypatch':mp} if 'monkeypatch' in inspect.signature(f).parameters else {})); n+=1
        if hasattr(mp,'u'): setattr(*mp.u)
print(sys.argv[1],n,'of the project\'s own tests pass')
