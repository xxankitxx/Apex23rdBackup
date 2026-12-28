"""two-year c20_9y copy of shadow30/07 with the sale minute kept"""
import sys,pickle
s=open('D:/ApexOptions/research/shadow30/agents/07_work/two.py',encoding='utf-8').read()
s=s.replace("put(name,d,m,s,N(r)); tot","put(name,d,m,s,N(r),q); tot").replace("put(nm,d,m,s,N(r)); put(nm+' age'","put(nm,d,m,s,N(r),q); put(nm+' age'")
s=s.replace("pickle.dump((OUT,DF),open(f'two_{mode}.pkl','wb'))","pickle.dump(OUT['base'] if mode=='exp' else OUT['PB'],open(f'D:/ApexOptions/research/loss30/agents/27_work/c9y_{mode}.pkl','wb'))")
s=s.replace("for c in (30,45,90): chain(f'C{c}',clk=c)","").replace("for x in (20,25,35): chain(f'F{x}',sl=x/100)","").replace("for x in (10,25,40): chain(f'D{x}',near=x)","").replace("for x in (.5,.75,1.): chain(f'G{x}',rg=x)","")
assert "tot.append" in s and "c9y_" in s; exec(s)
