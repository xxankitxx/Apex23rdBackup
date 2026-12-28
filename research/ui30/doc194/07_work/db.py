import sqlite3
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
for r in con.execute("select name,sql from sqlite_master"): print(r)
print(con.execute("select count(*),min(day),max(day) from expiries").fetchall())
d='2026-09-10'
for r in con.execute("select kind,expiry,count(distinct strike),count(*),sum(v) from bars where interval='1minute' and ts between ? and ? group by 1,2",(d+' 09:15',d+' 15:30')): print(r)
