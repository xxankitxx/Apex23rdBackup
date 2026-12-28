"""Agent 08: the 20 morning-only option contracts for the first gap (12:33:28 to 12:50:33). One call 12:30:00 to 12:51:00 each; if a reply is near the 1000-row cap it is refetched in two halves."""
import os,sys,time,json,ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
os.environ.setdefault('APEX_PORT','9580')
sys.path.insert(0,r'D:\ApexOptions'); sys.path.insert(0,r'D:\ApexOptions\data\research\14nov\work')
import pandas as pd, hist1s as H
DAY='2026-12-24'; OUT=rf'D:\ApexOptions\data\recovered\{DAY}\gap1_extra20'; os.makedirs(OUT,exist_ok=True); PACE=1.1; A,B='12:30:00','12:51:00'
CASH={'NIFTY':('NIFTY','NSE'),'BANKNIFTY':('CNXBAN','NSE'),'FINNIFTY':('NIFFIN','NSE'),'INDIAVIX':('INDVIX','NSE')}
S=json.load(open(r'D:\ApexOptions\data\token_cache.json'))['isec']; CASH.update({k:(v,'NSE') for k,v in S.items()})
I=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'extra20.json'))); order={'spot':0,'fut':1,'vix':2,'opt':3}; I.sort(key=lambda x:(x['sym']!='NIFTY',order.get(x['kind'],9)))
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
    def call(a,b):
        global last,made
        time.sleep(max(0,PACE-(time.monotonic()-last))); last=time.monotonic(); H._note_calls(); made+=1
        try: r=bz.get_historical_data_v2(interval='1second',from_date=f'{DAY}T{a}.000Z',to_date=f'{DAY}T{b}.000Z',**kw)
        except Exception as e: r={'Error':type(e).__name__}
        e=str((r or {}).get('Error') or '')
        if any(k in e.lower() for k in('session','authent','unauthor','limit')): sys.exit('STOPPED, the broker said: '+e[:120])
        return (r or {}).get('Success') or [],e
    rows,e=call(A,B)
    if len(rows)>=990:
        r1,e1=call(A,'12:40:29'); r2,e2=call('12:40:30',B); rows=r1+r2; e=e1 or e2
    df=pd.DataFrame(rows)
    if len(df): df=df.drop_duplicates('datetime').sort_values('datetime')
    if not e: df.astype(str).to_parquet(p)
    rep.append((x['key'],len(df))); print(x['key'],len(df),df.datetime.iloc[0] if len(df) else '',df.datetime.iloc[-1] if len(df) else '',e[:80],flush=True)
print('calls',made,'contracts',len(rep),'empty',[k for k,n in rep if not n])
