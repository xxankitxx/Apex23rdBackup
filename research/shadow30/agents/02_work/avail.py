import sqlite3
c=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
print(c.execute("select kind,interval,min(ts),max(ts),count(*) from bars group by 1,2").fetchall())
