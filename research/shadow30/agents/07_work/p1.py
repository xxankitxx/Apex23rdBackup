import os,sys; os.environ['APEX_PORT']='9770'; os.environ['APEX_DATA']='D:/ApexOptions/research/shadow30/agents/07_work/apexdata'; sys.path.insert(0,'D:/ApexOptions')
from apex.engine.council import c20_9y as _y; from apex.engine.council.c20_9s import _SIMixin
class Strategy(_SIMixin,_y.Strategy): pass
s=Strategy(); print([c.__name__+':'+c.__module__.split('.')[-1] for c in Strategy.__mro__][:6], sorted(s.parts)); print(Strategy.on_second.__qualname__,Strategy._pullback.__qualname__)
