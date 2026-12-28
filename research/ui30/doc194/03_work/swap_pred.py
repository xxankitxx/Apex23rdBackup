import importlib.util,sys,apex.engine
s=importlib.util.spec_from_file_location('apex.engine.pred',r'D:/ApexOptions/research/ui30/doc194/03_work/copy/apex/engine/pred.py')
m=importlib.util.module_from_spec(s);sys.modules['apex.engine.pred']=m;s.loader.exec_module(m);apex.engine.pred=m
