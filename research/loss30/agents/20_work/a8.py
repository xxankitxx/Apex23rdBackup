import sim,pickle,csv,re; L=sim.L; OUT=pickle.load(open('wf.pkl','rb'))[1]
for l in open('a5.out',encoding='utf8'):
    m=re.match(r'(\S+ -> \S+) (fresh|grow) (\S+>\S+) chosen',l)
    if m: OUT[f'{m[1]}|4|{m[2]}']=m[3]
D=L.L30; J={'1-15 -> 16-30':D[15:],'16-30 -> 1-15':D[:15],'odd -> even':D[1::2],'even -> odd':D[::2],'early16 -> last30':D}; k=lambda R,d:{(t['a'],t['rr'],t['strike']) for t in R['trades'] if t['day']==d}
base=L.acct(['apex_edge','orb_right']); w=csv.writer(open('rules.csv','a',newline='')); print(len(OUT))
for s,p in OUT.items():
    n=s.split('|')[0]; r=L.acct(p.split('>'),J[n]); print(s,round((1+r['days']/100).prod(),2))
    for d in J[n]: w.writerow(['split: chosen on other days',s,p,d,round(base['days'][d],2),round(r['days'][d],2),len(k(r,d)^k(base,d))])
