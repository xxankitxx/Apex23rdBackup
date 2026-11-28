import time; t0=time.time()
import council as C, arena
print("import", round(time.time()-t0,1), flush=True)
days = arena.sessions("found")
ex=[d for d in days if arena.is_expiry(d) and arena.has_wx(d)][:1]; nm=[d for d in days if not arena.is_expiry(d)][:2]
import time as T
for d in nm+ex:
    t1=T.time(); ctx=arena.context(d); t2=T.time()
    fns=C.stream_fns(); out={}
    for s,f in fns.items():
        a=T.time(); sig=f(ctx) or []; b=T.time(); pr=C.price_each(ctx,sig,s); c=T.time()
        out[s]=(len(sig),len(pr),round(b-a,2),round(c-b,2))
    print(d, "ctx", round(t2-t1,1), out, "M", ctx["M"] is not None, flush=True)
