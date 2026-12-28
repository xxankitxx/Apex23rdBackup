"""run_pair.py old|new : my test and the existing remark cases against cmt_pair.py as it is, or as patched. No engine, no data."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",APEX_PORT="8921")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import sys, ast, re, importlib.util, pathlib
sys.dont_write_bytecode=True
H=pathlib.Path(__file__).resolve().parent; ROOT=H.parents[4]; sys.path.insert(0,str(ROOT))
import apex.engine
src=H/('new/cmt_pair.py' if sys.argv[1]=='new' else 'cmt_pair.py.orig')
from importlib.machinery import SourceFileLoader
spec=importlib.util.spec_from_loader('apex.engine.cmt_pair',SourceFileLoader('apex.engine.cmt_pair',str(src)))
m=importlib.util.module_from_spec(spec); sys.modules['apex.engine.cmt_pair']=m; spec.loader.exec_module(m); apex.engine.cmt_pair=m
# the existing cases, taken from the project's test by its own text, without importing the engine it needs for other tests
t=ast.parse((ROOT/'tests/test_pair_remarks_25dec.py').read_text(encoding='utf8'))
keep=[n for n in t.body if (isinstance(n,ast.Assign) and getattr(n.targets[0],'id','') in('JARGON','FACTS','CASES')) or (isinstance(n,ast.FunctionDef) and n.name=='say')]
g={'re':re}; exec(compile(ast.Module(keep,[]),'cases','exec'),g)
T={x.key.split('.',1)[1]:x for x in m.TEMPLATES}; bad=0
assert set(T)==set(g['CASES'])
for k,(yes,words,no) in g['CASES'].items():
    f=dict(g['FACTS'],**yes)
    if not(T[k].when(f) and g['say'](T[k],f)==words and not T[k].when(dict(g['FACTS'],**no)) and not T[k].when({})): bad+=1; print('case fails',k)
print(sys.argv[1],'existing remark cases:',len(T)-bad,'of',len(T),'hold')
import pytest
sys.exit(pytest.main(['-q','--noconftest','-p','no:cacheprovider','--rootdir',str(H),str(H/'tests/test_pair_decay_195.py'),'--tb=line']))
