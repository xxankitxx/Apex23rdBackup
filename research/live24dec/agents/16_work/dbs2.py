import sqlite3
c=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/mythos.db?mode=ro",uri=True)
for n,s in c.execute("select name,sql from sqlite_master where type='table'"): print(n,str(s)[:260].replace("\n"," "),flush=True)
