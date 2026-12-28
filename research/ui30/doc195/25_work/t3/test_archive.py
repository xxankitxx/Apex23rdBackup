"""A made-up tape of one option, seven packets. The quote's own age and the 'known at the purchase' price must be right; the old fields must not change."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import calendar,gzip,importlib.util,json,sys,numpy as np
D='D:/ApexOptions/research/ui30/doc195/25_work/tree/research/books25dec/'
def load(name,path): s=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
KEY='NIFTY|OPT|2026-12-29|25400|CE'; DAY='2026-12-23'; base=calendar.timegm((2026,12,23,9,0,0))-19800
def p(t,last,bid,bq,ask,aq,vol): v=[0]*23; v[0]='4.1!77'; v[2],v[6],v[7],v[8],v[9],v[14]=last,bid,bq,ask,aq,vol; return {'k':'p','t':int((base+t)*1e9),'d':v}
# the real packets of 23 Dec 09:33, moved to 10 s after nine: full, full, price only, price only, full, price only, (silence), full
P=[p(10.2,172.0,172.15,390,172.55,390,100),p(11.57,171.55,171.2,195,171.55,585,200),p(12.11,171.25,171.2,195,171.55,585,200),p(12.94,173.45,171.2,195,171.55,585,200),p(13.18,173.45,173.1,260,173.45,130,300),p(13.92,173.4,173.1,260,173.45,130,300),p(17.0,173.6,173.5,260,173.95,1105,400)]
def run(mod,tmp):
    os.makedirs(tmp+'/data/ticks',exist_ok=True); os.makedirs(tmp+'/h/px',exist_ok=True); mod.R=tmp+'/'; mod.H=tmp+'/h/'
    with gzip.open(tmp+f'/data/ticks/{DAY}.jsonl.gz','wt') as f:
        for r in [{'k':'reg','t':1,'d':[{'token':'4.1!77','key':KEY,'seg':'fo'}]}]+P: f.write(json.dumps(r,separators=(',',':'))+'\n')
    print(mod.day_((DAY,[KEY]))); return np.load(tmp+f'/h/px/{DAY}.npz',allow_pickle=False)
def test_archive(tmp_path):
    a=run(load('px_old','D:/ApexOptions/research/books25dec/px_extract.py'),str(tmp_path/'old')); b=run(load('px_new',D+'px_extract.py'),str(tmp_path/'new'))
    for k in ('keys','a','age','base'): assert np.array_equal(a[k],b[k],equal_nan=(k in('a','age')))                      # the four old fields are the same
    s=slice(10,19); assert b['age'][0,s].tolist()==[0,0,0,0,1,2,3,0,1]                                                     # a packet arrived
    assert b['qage'][0,s].tolist()==[0,0,1,0,1,2,3,0,1]                                                                    # second 12 had two packets and no new quote
    B=load('bench_new',D+'bench.py'); B.H=str(tmp_path/'new')+'/h/'; d=B.Day(DAY); t=base+13.009                             # the purchase instant
    assert np.allclose(d.known(KEY,t),(173.45,171.2,195,171.55,585),atol=.01)                                              # what the engine wrote down that day
    assert abs(float(d.ltp[0,13])-173.4)<.01 and abs(float(d.ask[0,13])-173.45)<.01                                          # the second of the purchase is already the future
    B.H=str(tmp_path/'old')+'/h/'; assert B.Day(DAY).qage is None                                                          # an archive made before still opens
