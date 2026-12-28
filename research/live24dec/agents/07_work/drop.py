# 24 Dec tape around the drop: last/first packet, silences >=3 s in the tape from 12:50, Nifty/option prices across the gap
import gzip,datetime as D
f=lambda t:D.datetime.fromtimestamp(t/1e9).strftime('%H:%M:%S.%f')[:-3]
import json,sys
prev=None;gaps=[];around=[];n=0
try:
  for l in gzip.open('data/ticks/2026-12-24.p2.jsonl.gz','rb'):
    if not l.startswith(b'{"k":"p"'): continue
    i=l.find(b'"t":');t=int(l[i+4:i+23])
    if prev and t-prev>3e9: gaps.append((prev,t))
    s=f(t)
    if '14:47:55'<=s<'14:48:10' or '14:50:28'<=s<'14:50:40': around.append((s,l))
    prev=t;n+=1
except EOFError: pass
print(n,'packets');[print(f(a),f(b),round((b-a)/1e9,1),'s') for a,b in gaps]
for a in around[:1]+around[-1:]: print(a[1][:400])
sel=[(s,l) for s,l in around if b'NIFTY 50' in l or b'4.1!58875' in l]
print(len(around),len(sel)); [print(s,l[:300]) for s,l in sel[-0:][:0]]
b=[x for x in sel if x[0]<'14:49'][-4:];c=[x for x in sel if x[0]>'14:49'][:4]
for s,l in b+c: print(s,l[:330])
