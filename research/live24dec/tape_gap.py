"""Read-only: where today's tape stops and restarts, whether the power cut damaged its last block, what a line holds."""
import zlib,sys,json,ctypes,re,collections
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
def lines(p):
    d=zlib.decompressobj(31); buf=b''; members=1; raw=0
    with open(p,'rb') as f:
        while True:
            b=f.read(1<<20)
            if not b: break
            try:
                while b:
                    out=d.decompress(b); raw+=len(out); buf+=out
                    if d.eof: b=d.unused_data; d=zlib.decompressobj(31); members+=1
                    else: b=b''
            except zlib.error as e: print('DAMAGED',p,e,'after',raw); break
            i=buf.rfind(b'\n')
            if i>=0: yield buf[:i+1]; buf=buf[i+1:]
    try: buf+=d.flush()
    except Exception as e: print('flush',e)
    print(p,'raw bytes',raw,'members',members,'ended cleanly',d.eof,'left over',len(buf),buf[-150:]); yield buf
for p in('data/ticks/2026-12-24.jsonl.gz','data/ticks/2026-12-24.p2.jsonl.gz'):
    first=last=None;n=0;tail=b''
    for c in lines(p):
        n+=c.count(b'\n')
        if first is None: first=c[:1500]
        if c: tail=(tail+c)[-3000:]
    print(p,'lines',n); print('FIRST',first.decode(errors='replace')[:1300]); print('LAST',tail.decode(errors='replace')[-1200:])
