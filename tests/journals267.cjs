'use strict';
// Count logical append destinations, with no path or account content in the
// output. Generated 211 states only. Never include this clock in benchmarks.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
let source=fs.readFileSync(path.join(__dirname,'pipe259.cjs'),'utf8').replaceAll('\r','');
function sub(k,v){
  assert.equal(source.split(k).length,2,k);
  source=source.replace(k,()=>v);
}
sub('pipe259-', 'pipe267-destinations-');
sub('const start=Date.now()+2600;', 'const start=Date.now();');
sub("const now=Date.now; Date.now=()=>now()+'+(t0*1000-start)+';", "Date.now=()=>'+(t0*1000)+';");
sub('while(scheduled>Date.now())await delay(scheduled-Date.now());','');
sub('let current;',`let current;
  let when=Date.now();Date.now=()=>when;
  const destinations=new Map();
`);
sub('const r=current;',`const r=current;
      if(field==='append'){
        if(!destinations.has(args[0]))destinations.set(args[0],destinations.size);
        r.destinations.push(destinations.get(args[0]));
      }`);
sub('current={seq,','current={destinations:[],seq,');
sub('rows.push(current);current=null;', 'rows.push(current);current=null;when+=200;');
const bottom=source.indexOf('    console.log(build,v.summary);');
assert.ok(bottom>0);
source=source.slice(0,bottom)+`
  }
  const results=reports.map(v=>{
    let calls=0;
    const rows=v.trace.map(t=>{
      assert.equal(t.destinations.length,t.appends);
      assert.equal(new Set(t.destinations).size,t.appends,'duplicate append destination at '+t.seq);
      calls+=t.appends;
      return t.destinations;
    });
    return {states:v.accepted,calls,entry:rows[73],sale:rows[164],rows};
  });
  assert.deepEqual(results[0],results[1]);
  const {rows,...brief}=results[0];
  assert.equal(brief.entry.length,3);assert.equal(brief.sale.length,3);
  console.log(JSON.stringify(brief));
})().catch(e=>{console.error(e);process.exitCode=1;});`;
new Function('require','__dirname',source)(require,__dirname);
