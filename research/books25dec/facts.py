"""One row per saved trade of every book: how dear the entry was, how far it went up, what was kept. Read only."""
import json,glob,os,csv,collections
O='research/books25dec/'
cols='day book rr strike expiry dte t_in t_out hold_min entry bid ask mid over_mid_pct spread_pct exit ret peak_ret gave_back reason regime ep_type iv_in room_up_pct room_dn_pct why'.split()
rows=[];skipped=[]
for p in sorted(glob.glob('data/paper/2026-??-??.json')):
    d=os.path.basename(p)[:10]
    for k,v in json.load(open(p,encoding='utf-8')).items():
        if not isinstance(v,dict): continue
        for t in v.get('trades') or []:
            e=t.get('entry'); r=t.get('ret_pct'); b=t.get('best_prem')
            if not e or r is None: skipped.append((d,k)); continue
            bid,ask=t.get('entry_bid'),t.get('entry_ask'); mid=(bid+ask)/2 if bid and ask else None
            pk=(b/e-1)*100 if b else None; sr=t.get('sr_in') or {}
            rows.append([d,k,t.get('rr'),t.get('strike'),t.get('expiry'),t.get('dte_in'),t.get('t_in'),t.get('t_out'),
              round((t['t_out']-t['t_in'])/60,2) if t.get('t_out') and t.get('t_in') else None,e,bid,ask,mid,
              round((e/mid-1)*100,3) if mid else None,round((ask-bid)/mid*100,3) if mid else None,t.get('exit'),r,
              round(pk,2) if pk is not None else None,round(pk-r,2) if pk is not None else None,t.get('reason'),t.get('regime'),
              t.get('ep_type'),t.get('iv_in'),sr.get('room_up_pct'),sr.get('room_dn_pct'),str(t.get('why'))[:160]])
with open(O+'trades.csv','w',newline='',encoding='utf-8') as f: w=csv.writer(f); w.writerow(cols); w.writerows(rows)
print(len(rows),'trades',len({r[1] for r in rows}),'books',len({r[0] for r in rows}),'days; skipped',len(skipped))
