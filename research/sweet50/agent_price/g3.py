import sys; from fast import *; from core2 import *; core.KEEP=True
a,b=map(int,sys.argv[1].split('/')); PA=W[:2]
for n in list(ALL)[a::b]:
    o=[]
    for q,st in ((PA,None),(W,None),(W,5),(W,10),(W,15)): R=frun(pol2(q,ALL[n],'own',st),q); s=stat(R); o.append(s); s['h']=stat(R,H1)['score'],stat(R,H2)['score']
    w=o[3]; print(f"{w['score']:+.2f} {n:20} halves {w['h'][0]:+.2f} {w['h'][1]:+.2f} L{w['dlost']} {w['lost']}/{w['n']} worst {w['worst']:+.0f} no3 {w['no3']:+.2f} | W5 {o[2]['score']:+.2f} W15 {o[4]['score']:+.2f} Wfree {o[1]['score']:+.2f} pair {o[0]['score']:+.2f}",flush=True)
