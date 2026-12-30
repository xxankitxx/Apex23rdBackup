import sys; H="D:/ApexOptions/research/sweet50/"; sys.path[:0]=[H,H+"agent_brakes"]
import importlib
for f in sys.argv[1:]: print(f,len(importlib.import_module(f).T))
