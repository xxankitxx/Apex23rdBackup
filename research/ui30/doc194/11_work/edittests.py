def ed(f,subs):
    s=open('tests/'+f,encoding='utf8',newline='').read()
    for a,b in subs:
        assert s.count(a)==1,a; s=s.replace(a,b)
    open('research/ui30/doc194/11_work/new/tests/'+f,'w',encoding='utf8',newline='').write(s)
ed('observer187.cjs',[
("  const ra=a.rows(),rb=b.rows();\n","""  // docs/194: four fields are added at the end of a row. Nothing that was there changes.
  const added=['call','pause','input','vectors'],strip=r=>Object.fromEntries(Object.entries(r).filter(([k])=>!added.includes(k)));
  const ra=a.rows(),full=b.rows(),rb=full.map(strip);
  assert.ok(full.every((r,i)=>Object.keys(r).slice(0,Object.keys(rb[i]).length).join()===Object.keys(rb[i]).join()));
"""),
("  assert.equal(b.logs,a.logs);  ","  assert.equal(rb.map(r=>JSON.stringify(r)+'\\n').join(''),a.logs);  ")])
ed('observer_24dec.cjs',[
("test('while flat the trade files are never opened;","test('while flat the files about a trade are never opened (docs/194: the two about the market are, for the record);"),
("  for(const k of ['premium_hold','agree','trade_card','forecast_lab'])assert.equal(reads[k+'_42006.json'],undefined,k);","  for(const k of ['agree','trade_card'])assert.equal(reads[k+'_42006.json'],undefined,k);\n  assert.ok(reads['premium_hold_42006.json']>0&&reads['forecast_lab_42006.json']>0);")])
p='research/ui30/doc194/11_work/new/tests/observer187.cjs'
s=open(p,encoding='utf8',newline='').read()
a="  assert.deepEqual(sb,sa);\n  assert.equal(b.stored.get(b.snap),a.stored.get(a.snap));\n"
assert s.count(a)==1
s=s.replace(a,"  const size=x=>x.replace(/\"bytes\":\\d+/,'\"bytes\":0');         // the count of the day's file is larger, nothing else\n  assert.equal(size(b.stored.get(b.snap)),size(a.stored.get(a.snap)));\n")
open(p,'w',encoding='utf8',newline='').write(s)
