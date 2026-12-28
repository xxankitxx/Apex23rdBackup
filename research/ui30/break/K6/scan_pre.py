# K6: the smallest change of the start's scan: look for the six words first, use the old search only in files that have one.
# Reads the same files as run_apex.scan_credentials (never secrets, data, logs, .git). Prints counts only, never a value.
import os,sys,time
sys.path.insert(0,'D:/ApexOptions'); sys.dont_write_bytecode=True
import run_apex as R
W=("api_key","apikey","api_secret","apisecret","session_token","sessiontoken")
t0,c0=time.time(),time.process_time(); n=b=w=wb=hits=0; slow=0.
for dp,dn,fn in os.walk(R.ROOT):
    rel=os.path.relpath(dp,R.ROOT)
    if rel!='.' and rel.split(os.sep)[0] in R.SCAN_SKIP: dn[:]=[]; continue
    for f in fn:
        if f.endswith(R.SCAN_EXT) or f=='.env' or f.startswith('.env.'):
            try:
                with open(os.path.join(dp,f),encoding='utf-8',errors='ignore') as fh: text=fh.read()
            except Exception: continue
            n+=1; b+=len(text); low=text.lower()
            if any(x in low for x in W):
                w+=1; wb+=len(text); c=time.process_time(); relf=os.path.normpath(os.path.join(rel,f)).replace(os.sep,'/')
                hits+=any((relf,v) not in R.SCAN_ALLOW for v in R.credential_hits(text)); slow+=time.process_time()-c
print(f'{n} files {b/1e6:.0f} MB · with one of the words {w} files {wb/1e6:.1f} MB · old search on those {slow:.1f} s · hits {hits} · processor {time.process_time()-c0:.1f} s · clock {time.time()-t0:.0f} s')
