import sqlite3
c=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
for n,s in c.execute("select name,sql from sqlite_master"): print(n,str(s)[:300].replace("\n"," "),flush=True)
k=c.execute("select min(kind) from bars").fetchone()[0]
while k is not None:
    print(k,c.execute("select interval,ts,expiry,strike from bars where kind=? limit 1",(k,)).fetchone(),flush=True)
    k=c.execute("select min(kind) from bars where kind>?",(k,)).fetchone()[0]
