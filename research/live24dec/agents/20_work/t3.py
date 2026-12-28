"""Live fills against the order book, my own reading. Also: would booking at the next book have cost more cash than the account had?"""
import json,pickle,bisect
idx,Q,B,P=pickle.load(open('p1.pkl','rb'))
def walk(bk,q,buy):
    o=4 if buy else 0;left=q;s=0
    for x in bk[:5]:
        n=min(left,int(x[o+1]));s+=n*x[o];left-=n
    return (s+left*bk[4][o])/q
def fee(q,v,buy): return 1.18*(20*-(-q//1755)+v*.0003563)+v*(.00003 if buy else .0015)
seen=set();import glob
D=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json',encoding='utf8'))
for f in sorted(glob.glob('D:/ApexOptions/data/paper/conductor*_2026-12-24.jsonl')):
    b=f.replace('\\','/').split('/')[-1][:-17]
    if b not in('conductor','conductor_y23','conductor_pf','conductor_p4','conductor_pp') or b not in D: continue
    cap=1e5; print('##',b,D[b].get('capital'))
    for t in D[b]['trades']:
        k=''.join(t['key'].split('|')[-2:]); k=k if k in B else k.replace('.0','')
        if k not in B: print('no tape',t['key']);continue
        ts=[x[0] for x in B[k]];q=t['qty'];r=[]
        for T,px,buy in((t['t_in'],t['fill_entry'],1),(t['t_out'],t['fill_exit'],0)):
            i=bisect.bisect_right(ts,T); qi=bisect.bisect_right([x[0] for x in Q[k]],T)-1; z=Q[k][qi]
            r.append((px,walk(B[k][i-1][2],q,buy),walk(B[k][i][2],q,buy),ts[i]-T,z))
        nb=q*r[0][2]; need=nb+fee(q,nb,1); mid_in=(r[0][4][2]+r[0][4][4])/2; mid_out=(r[1][4][2]+r[1][4][4])/2
        gross=(t['exit']/t['entry']-1)*100; net=100*t['net_rs']/(t['entry']*q); netN=100*((r[1][2]-r[0][2])*q-fee(q,nb,1)-fee(q,q*r[1][2],0))/(r[0][2]*q)
        print(t['time_in'],k,q,'buy %.2f lastbook %.2f next %.2f (+%.1fs) print %.2f bid %.2f ask %.2f | sell %.2f last %.2f next %.2f print %.2f bid %.2f ask %.2f'%(r[0][0],r[0][1],r[0][2],r[0][3],r[0][4][1],r[0][4][2],r[0][4][4],r[1][0],r[1][1],r[1][2],r[1][4][1],r[1][4][2],r[1][4][4]),
          '| cash %.0f need at next book %.0f %s'%(cap,need,'SHORT' if need>cap else 'ok'),'| cost v rule price %.2f, next book %.2f, v mid %.2f'%(gross-net,gross-netN,(mid_out/mid_in-1)*100-100*t['net_rs']/(mid_in*q)))
        if b=='conductor' and t.get('trigger_t'):
            T=t['trigger_t'];pr=[x for x in Q[k] if x[0]>T and x[6]>=int(T)][:3]; print('    trigger +%.2f fill; first later prints:'%(t['t_in']-T),[(round(x[0]-T,2),x[1],x[4]) for x in pr])
        cap=t['capital_after']
