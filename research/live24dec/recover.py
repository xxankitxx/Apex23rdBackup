"""24 Dec, owner: "Correct all taped data lost during this period". The laptop was off 12:33:28 to 12:50:33.
Fetches the broker's own ONE-SECOND history of every contract the feed streams, for 12:33:00 to 12:51:00 (the minutes at both ends
overlap the tape, so the recovered prices can be checked against it). Read-only history calls, one every 1.1 s, resumable, counted.
Kept apart from the tape in data/recovered/2026-12-24/: no live file is touched, nothing is invented, an empty reply stays empty.
What history cannot give: the order book, bids and asks, traded quantity per tick.   py -3.13 recover.py [--only KEY]"""
import os,sys,time,json,datetime as dt,ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sys.path.insert(0,r'D:\ApexOptions'); sys.path.insert(0,r'D:\ApexOptions\data\research\14nov\work')
import pandas as pd, hist1s as H
DAY='2026-12-24'; OUT=rf'D:\ApexOptions\data\recovered\{DAY}'; os.makedirs(OUT,exist_ok=True); PACE=1.1
WIN=(('12:33:00','12:41:59'),('12:42:00','12:51:00'))
CASH={'NIFTY':('NIFTY','NSE'),'BANKNIFTY':('CNXBAN','NSE'),'FINNIFTY':('NIFFIN','NSE'),'INDIAVIX':('INDVIX','NSE')}
kinds=sys.argv[sys.argv.index("--kinds")+1].split(",") if "--kinds" in sys.argv else None
S=json.load(open(r'D:\ApexOptions\data\token_cache.json'))['isec']; CASH.update({k:(v,'NSE') for k,v in S.items()})
only=sys.argv[sys.argv.index('--only')+1] if '--only' in sys.argv else None
I=json.load(open(r'D:\ApexOptions\data\instruments.json',encoding='utf-8'))['items']; last=0.; made=0; rep=[]; bz=None
order={'spot':0,'fut':1,'vix':2,'opt':3}; I.sort(key=lambda x:(x['sym']!='NIFTY',order.get(x['kind'],9)))
for x in I:
    if kinds and x["kind"] not in kinds: continue
    if only and x['key']!=only: continue
    p=os.path.join(OUT,x['key'].replace('|','_')+'.parquet')
    if os.path.exists(p): continue
    code,exch=CASH.get(x['sym'],(x['sym'],'NSE')); kw=dict(stock_code=code,exchange_code=exch,product_type='cash',expiry_date='',right='',strike_price='')
    if x['kind'] in ('fut','sfut'): kw=dict(stock_code=CASH.get(x['sym'],(x['sym'],))[0],exchange_code='NFO',product_type='futures',expiry_date=x['expiry']+'T07:00:00.000Z',right='',strike_price='')
    if x['kind']=='opt': kw=dict(stock_code=CASH.get(x['sym'],(x['sym'],))[0],exchange_code='NFO',product_type='options',expiry_date=x['expiry']+'T07:00:00.000Z',right='call' if x['right'][0].upper()=='C' else 'put',strike_price=str(int(x['strike'])))
    bz=bz or H.session(); rows=[]; errs=[]
    for a,b in WIN:
        time.sleep(max(0,PACE-(time.monotonic()-last))); last=time.monotonic(); H._note_calls(); made+=1
        try: r=bz.get_historical_data_v2(interval='1second',from_date=f'{DAY}T{a}.000Z',to_date=f'{DAY}T{b}.000Z',**kw)
        except Exception as e: r={'Error':type(e).__name__}
        e=str((r or {}).get('Error') or '')
        if any(k in e.lower() for k in('session','authent','unauthor','limit')): sys.exit('STOPPED, the broker said: '+e[:120])
        if e: errs.append(e[:80])
        rows+=(r or {}).get('Success') or []
    df=pd.DataFrame(rows)
    if len(df): df=df.drop_duplicates('datetime').sort_values('datetime')
    if len(df) or not errs: df.astype(str).to_parquet(p)
    rep.append((x['key'],len(df))); print(x['key'],len(df),df.datetime.iloc[0] if len(df) else '',df.datetime.iloc[-1] if len(df) else '',errs,flush=True)
print('calls',made,'contracts',len(rep),'empty',[k for k,n in rep if not n])
