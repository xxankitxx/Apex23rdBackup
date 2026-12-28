"""Agent 08: copy of research/live24dec/recover.py for the second gap, 14:48:06 to 14:50:31. One history call per contract, 14:47:00 to 14:51:30, one every 1.1 s, resumable, counted.
Contracts = the ones on our own tape's contract list at that time (streamed.json, made by analyse.py). Writes only to data/recovered/2026-12-24/gap2_1448/."""
import os,sys,time,json,ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
os.environ.setdefault('APEX_PORT','9580')
sys.path.insert(0,r'D:\ApexOptions'); sys.path.insert(0,r'D:\ApexOptions\data\research\14nov\work')
import pandas as pd, hist1s as H
DAY='2026-12-24'; OUT=rf'D:\ApexOptions\data\recovered\{DAY}\gap2_1448'; os.makedirs(OUT,exist_ok=True); PACE=1.1; A,B='14:47:00','14:51:30'
CASH={'NIFTY':('NIFTY','NSE'),'BANKNIFTY':('CNXBAN','NSE'),'FINNIFTY':('NIFFIN','NSE'),'INDIAVIX':('INDVIX','NSE')}
S=json.load(open(r'D:\ApexOptions\data\token_cache.json'))['isec']; CASH.update({k:(v,'NSE') for k,v in S.items()})
I=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'streamed.json'))); order={'spot':0,'fut':1,'vix':2,'opt':3}; I.sort(key=lambda x:(x['sym']!='NIFTY',order.get(x['kind'],9)))
lim=int(sys.argv[sys.argv.index('--max')+1]) if '--max' in sys.argv else 10**9; last=0.; made=0; rep=[]; bz=None; t0=time.time()
for x in I:
    p=os.path.join(OUT,x['key'].replace('|','_')+'.parquet')
    if os.path.exists(p): continue
    if made>=lim or time.time()-t0>540: print('PAUSED, run again'); break
    code,exch=CASH.get(x['sym'],(x['sym'],'NSE')); kw=dict(stock_code=code,exchange_code=exch,product_type='cash',expiry_date='',right='',strike_price='')
    if x['kind'] in ('fut','sfut'): kw.update(exchange_code='NFO',product_type='futures',expiry_date=x['expiry']+'T07:00:00.000Z')
    if x['kind']=='opt': kw.update(exchange_code='NFO',product_type='options',expiry_date=x['expiry']+'T07:00:00.000Z',right='call' if x['right'][0].upper()=='C' else 'put',strike_price=str(int(x['strike'])))
    if bz is None:
        try: bz=H.session()
        except Exception as e: sys.exit('STOPPED: the session was refused at login ('+type(e).__name__+')')
    time.sleep(max(0,PACE-(time.monotonic()-last))); last=time.monotonic(); H._note_calls(); made+=1
    try: r=bz.get_historical_data_v2(interval='1second',from_date=f'{DAY}T{A}.000Z',to_date=f'{DAY}T{B}.000Z',**kw)
    except Exception as e: r={'Error':type(e).__name__}
    e=str((r or {}).get('Error') or '')
    if any(k in e.lower() for k in('session','authent','unauthor','limit')): sys.exit('STOPPED, the broker said: '+e[:120])
    df=pd.DataFrame((r or {}).get('Success') or [])
    if len(df): df=df.drop_duplicates('datetime').sort_values('datetime')
    if not e: df.astype(str).to_parquet(p)
    rep.append((x['key'],len(df))); print(x['key'],len(df),df.datetime.iloc[0] if len(df) else '',df.datetime.iloc[-1] if len(df) else '',e[:80],flush=True)
print('calls',made,'contracts',len(rep),'empty',[k for k,n in rep if not n])
