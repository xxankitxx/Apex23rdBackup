import sys,os; p=sys.argv[1]; W='D:/ApexOptions/research/loss30/agents/27_work/'
exec(open(W+'two.py',encoding='utf-8').read(),{'__name__':'a'}); sys.argv=['agg.py','two',p]; exec(open(W+'agg.py',encoding='utf-8').read(),{'__name__':'b'}); os.remove(W+f'two{p}.pkl')
