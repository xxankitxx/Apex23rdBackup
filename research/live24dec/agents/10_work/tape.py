"""today's three Pullback options, second by second, from the raw tape (first part, to 12:33:28): last price, bid, ask, Nifty, future, Bank Nifty. Streams."""
import gzip,json,re,os,ctypes,zlib,numpy as np
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
W=os.path.dirname(os.path.abspath(__file__)); want={"NIFTY|SPOT":0,"NIFTY|FUT":1,"BANKNIFTY|SPOT":2,"NIFTY|OPT|2026-12-29|25500|PE":3,"NIFTY|OPT|2026-12-29|25400|PE":4,"NIFTY|OPT|2026-12-29|25350|CE":5}
T0=1798083900; N=12200; L=np.full((N,6),np.nan); B=np.full((N,6),np.nan); A=np.full((N,6),np.nan); H=np.full((N,6),np.nan); tok={}; rx=None
def f(x):
    try: return float(x)
    except Exception: return np.nan
try:
    with gzip.open(r"D:\ApexOptions\data\ticks\2026-12-24.jsonl.gz","rb") as g:
        for l in g:
            if l.startswith(b'{"k":"reg"'):
                tok={x["token"]:want[x["key"]] for x in json.loads(l)["d"] if x.get("key") in want and x.get("token")}
                rx=re.compile(b'\\{"k":"p","t":\\d+,"d":\\["(?:'+b"|".join(re.escape(x.encode()) for x in tok)+b')"') if tok else None; continue
            if rx is None or not rx.match(l): continue
            r=json.loads(l); d=r["d"]; s=int(r["t"]/1e9)-T0; c=tok[d[0]]
            if 0<=s<N:
                p=f(d[2]); L[s,c]=p; H[s,c]=np.nanmax([H[s,c],p]) if H[s,c]==H[s,c] else p
                if c not in(0,2): B[s,c]=f(d[6]); A[s,c]=f(d[8])
except (EOFError,OSError,zlib.error) as e: print("tape ends",type(e).__name__)
np.savez_compressed(os.path.join(W,"today.npz"),L=L,B=B,A=A,H=H)
print({k:(int(np.isfinite(L[:,v]).sum()),L[np.isfinite(L[:,v]),v][-1:]) for k,v in want.items()})
