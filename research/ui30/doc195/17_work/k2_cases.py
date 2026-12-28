"""Twenty cases for both languages, and five for what was added later. Expected values are worked out here from counts.json by numpy, not by the function itself."""
from f0 import *
import json
C=json.load(open("counts.json")); s,r,n=np.array(C["steps"],float),np.array(C["reached"],float),C["looks"]
def want(d,mv,mins,us): return float(np.interp(abs(d)/((mv+us)/2*math.sqrt(mins)),s,r)*100/n)
L=[]
for what,d,mv,mins,us in (("option, 14 points up, ordinary half-hour, 10 minutes",14,4.8,10,4.8),("the same target below",-14,4.8,10,4.8),("option, 14 points, fast half-hour",14,8.0,10,4.8),("option, 14 points, slow half-hour",14,2.0,10,4.8),
  ("option, 5 points in 90 seconds",5,4.8,1.5,4.8),("option, 5 points in 20 minutes",5,4.8,20,4.8),("option, 20 % of a 180 option in 20 minutes",36,5.5,20,4.8),("option, no movement at all in the last half-hour",10,0,5,4.8),
  ("NIFTY, 25 points in 10 minutes",25,7.2,10,7.2),("NIFTY, 60 points in 20 minutes, fast",60,11.0,20,7.2),("exactly on a step of the table",4.8*math.sqrt(4),4.8,4,4.8)):
    L.append(dict(what=what,call="chance",args=[d,mv,mins,us],want=want(d,mv,mins,us)))
L.append(dict(what="already there",call="chance",args=[0,4.8,10,4.8],want=100.0))
L.append(dict(what="far beyond the table: the last count",call="chance",args=[500,4.8,5,4.8],want=float(100*r[-1]/n)))
for what,a in (("no movement known",[14,None,10,4.8]),("longer than 20 minutes was never counted",[14,4.8,30,4.8]),("shorter than 90 seconds was never counted",[14,4.8,1,4.8]),("a negative movement is an error",[14,-1,10,4.8])):
    L.append(dict(what=what,call="chance",args=a,want=None))
up=[100+2*i for i in range(40)]
L.append(dict(what="forty prices, two points each minute: only the last 31 count",call="move",args=[up],want=2.0)); L.append(dict(what="up 3, down 1, up 2, no change, down 4",call="move",args=[[100,103,102,104,104,100]],want=2.0)); L.append(dict(what="five prices are too few",call="move",args=[[100,101,102,103,104]],want=None))
assert len(L)==20
# five more for what was added after the judgement: the usual movement must be given, and an option's comes from NIFTY's (worked out by hand: 7.2 x 0.57 x 1.17 = 4.80168, 3.3 x 0.6 x 1.17 = 2.3166)
L.append(dict(what="usual movement not known",call="chance",args=[14,4.8,10,None],want=None))
for what,a,w in (("usual minute of a call, delta 0.57",[7.2,.57],4.80168),("the same for a put, delta -0.57",[7.2,-.57],4.80168),("a quiet market, delta 0.6",[3.3,.6],2.3166),("no delta, no answer",[7.2,0],None)): L.append(dict(what=what,call="usual",args=a,want=w))
assert len(L)==25; json.dump(L,open("cases.json","w"),indent=1); print(len(L)); [print("%-62s %s"%(c["what"],c["want"] if c["want"] is None else round(c["want"],3))) for c in L]
g=np.random.default_rng(5); json.dump([[float(x) for x in t] for t in zip(g.uniform(-60,60,2000),g.uniform(0,12,2000),g.uniform(1.5,20,2000),g.uniform(1,15,2000))],open("random_inputs.json","w"))
