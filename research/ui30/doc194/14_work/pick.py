import random,re
L=open('D:/ApexOptions/docs/194_LIVE_UI_SCORES_AND_TRADE_FORENSICS_25DEC.md',encoding='utf8').read().split('\n')
c=[i+1 for i,l in enumerate(L) if len(l)>120 and not l.startswith('| Table')]
random.seed(194)
for i in sorted(random.sample(c,16)): print(i,L[i-1][:170])
print(len(c))
