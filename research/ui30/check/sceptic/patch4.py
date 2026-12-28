# Equal remainders: agents/05's own code (05_work/paste.js, callShares; the page has it word for word) gives the point to the LOWER rounded-down share first, then to the earlier row.
# The calculator gave it to the earlier row at once: in 212 of 898 held seconds two tiles were a point off against the page (conditions 13 and option chart -13 where the page has 12 and -12).
import os
def edit(name,pairs):
    raw=open(name,'rb').read();s=raw.decode('utf-8');nl='\r\n' if '\r\n' in s else '\n'
    for a,b in pairs:
        a,b=a.replace('\n',nl),b.replace('\n',nl)
        assert s.count(a)==1,(name,s.count(a),a[:90])
        s=s.replace(a,b)
    t=name+'.sceptic.tmp';open(t,'wb').write(s.encode('utf-8'));assert open(name,'rb').read()==raw,'changed meanwhile';os.replace(t,name);print(name,len(raw),'->',len(s.encode()))
edit('oracle.mjs',[
("// to the largest remainders, ties to the earlier row.\n",
 "// to the largest remainders. Equal remainders: the lower share first, then the earlier row (agents/05_work/paste.js, callShares).\n"),
("  const order = share.map((x, i) => x === null ? null : [tidy(x - Math.floor(x)), i]).filter(Boolean).sort((a, b) => b[0] - a[0] || a[1] - b[1]);\n",
 "  const order = share.map((x, i) => x === null ? null : [tidy(x - Math.floor(x)), i, Math.floor(x)]).filter(Boolean).sort((a, b) => b[0] - a[0] || a[2] - b[2] || a[1] - b[1]);\n"),
])
edit('test_oracle.mjs',[
("    assert.deepEqual(points([.5, .5, .5], 50), [17, 17, 16]);",
 "    assert.deepEqual(points([.16, 1, -1, 0, 0, 0, 0, 0], 2), [2, 12, -12, 0, 0, 0, 0, 0]);          // equal remainders of 12.5 and -12.5: the lower share first (agents/05_work/paste.js)\n    assert.deepEqual(points([.5, .5, .5], 50), [17, 17, 16]);"),
])
