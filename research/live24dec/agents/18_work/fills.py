"""Needs opt.jsonl (21 MB, removed): gzip -dc data/ticks/2026-12-24.jsonl.gz | grep -E '"d":\["4\.[12]!(63989|64020|64036|55329)"' > 18_work/opt.jsonl
Rules fixed before seeing results.
Leg time T = the engine's recorded fill second (t_in / t_out).
A = BOOK AT T: last depth packet received <= T, whole quantity walked through the 5 levels (level sizes as shown, no cap).
    If 5 levels do not cover it: remainder priced at the 5th level, and the shortfall reported.
N = NEXT BOOK: first depth packet received > T (what a real order arriving just after would meet). Same walk.
Q = best bid/ask of the last quote packet <= T.
D1 = book as of T+1 s, D2 as of T+2 s.
Difference in rupees = (engine price - recomputed) signed so that positive = engine was KINDER to the account.
Charges recomputed by own formula: Rs 20 per order slice (1755 max), exchange 0.03553 % and SEBI 0.0001 % (sum .0003563 in the code),
GST 18 % on those three, STT 0.15 % on sale, stamp 0.003 % on purchase."""
import json,bisect
W='D:/ApexOptions/research/live24dec/agents/18_work/'
TOK={'63989':'25350|CE','64020':'25400|PE','64036':'25450|PE','55329':'25500|PE'}
B={v:[] for v in TOK.values()};Q={v:[] for v in TOK.values()}
for l in open(W+'opt.jsonl'):
    r=json.loads(l);h,t=r['d'][0].split('!');k=TOK[t];s=r['t']/1e9
    if h=='4.2':B[k].append((s,r['d'][2]))
    elif len(r['d'])==23:Q[k].append((s,r['d'][6],r['d'][7],r['d'][8],r['d'][9],r['d'][2],r['d'][21]))
def walk(lv,q,buy):
    o=4 if buy else 0;left=q;tot=0
    for x in lv[:5]:
        n=min(left,int(x[o+1]));tot+=n*x[o];left-=n
        if not left:break
    last=lv[min(4,len(lv)-1)][o]
    return (tot+left*last)/q,left
def at(k,T,nxt=0):
    ts=[x[0] for x in B[k]];i=bisect.bisect_right(ts,T)-1+nxt;return B[k][i]
def qat(k,T):
    i=bisect.bisect_right([x[0] for x in Q[k]],T)-1;return Q[k][i]
def charges(q,v,buy):
    n=-(-q//1755);sv=20*n+v*.0003563;return 1.18*sv+v*(.00003 if buy else .0015)
D=json.load(open(W+'trades.json'))['acc'];seen={};R={}
for a,b in D.items():
    cap=100000.;tot=dict(A=0,N=0,D1=0,D2=0)
    print('\n##',a)
    for t in b['trades']:
        k=t['key'].split('|',3)[3];q=t['qty'];row=[]
        legs={}
        for leg,T,px,buy,basis in(('BUY',t['t_in'],t['fill_entry'],1,t['fill_in']),('SELL',t['t_out'],t['fill_exit'],0,t['fill_out'])):
            sg=1 if buy else -1
            bk=at(k,T);nx=at(k,T,1);qq=qat(k,T)
            res={n:walk(x[1],q,buy) for n,x in(('A',bk),('N',nx),('D1',at(k,T+1)),('D2',at(k,T+2)))}
            legs[leg]=res;o=4 if buy else 0
            for n in tot: tot[n]+=(res[n][0]-px)*q*sg
            key=(k,T,q)
            if key not in seen:
                seen[key]=1
                tr=t['trigger_t'] if buy else t.get('exit_trigger_t')
                print(f"{leg} {k} q={q} engine={px:.3f} {basis} | book age {T-bk[0]:.2f}s A={res['A'][0]:.3f} short={res['A'][1]} kind={(res['A'][0]-px)*q*sg:+.0f} | next +{nx[0]-T:.2f}s {res['N'][0]:.3f} {(res['N'][0]-px)*q*sg:+.0f} | +1s {(res['D1'][0]-px)*q*sg:+.0f} +2s {(res['D2'][0]-px)*q*sg:+.0f} | quote age {T-qq[0]:.2f} bid {qq[1]}x{qq[2]} ask {qq[3]}x{qq[4]} ltp {qq[5]} | book after trigger: {None if tr is None else bk[0]>=tr} delay {None if tr is None else round(T-tr,2)}")
                print('    book:',[(x[o],x[o+1]) for x in bk[1]])
        cb=charges(q,q*t['fill_entry'],1);cs=charges(q,q*t['fill_exit'],0)
        net=(t['fill_exit']-t['fill_entry'])*q-cb-cs;prev=cap;cap=cap+net
        qt=(q+65)*t['fill_entry']; more=qt+charges(q+65,qt,1)
        i=qat(k,t['t_in']);x=qat(k,t['t_out'])
        mid_in=(i[1]+i[3])/2;mid_out=(x[1]+x[3])/2
        print(f"  NET {k} q={q} lots={q/65} engine net {t['net_rs']} mine {net:.2f} diff {t['net_rs']-net:+.2f} fees eng {t['fees_rs']} mine {cb+cs:.2f} cap {t['capital_after']} mine {cap:.2f} | cost+fee {q*t['fill_entry']+cb:.0f} of {prev:.0f} idle {prev-q*t['fill_entry']-cb:.0f}, one more lot needs {more:.0f} fits={more<=prev} | mid move {(mid_out-mid_in)*q:+.0f} spread cost {((t['fill_entry']-mid_in)+(mid_out-t['fill_exit']))*q:.0f}")
    print('  ACCOUNT final',b['capital'],'kindness Rs: ',{n:round(v) for n,v in tot.items()})
