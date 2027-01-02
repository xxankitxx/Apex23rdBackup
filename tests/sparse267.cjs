'use strict';
// Generated JS publications. A hole skips Array#every and Array#map,
// unlike an explicit undefined or null. Preserve the other factor indices.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),reference=process.argv[2];
const start=Date.parse('2027-01-04T10:00:00+05:30')/1000;
function load(dir,observer){
  const w={evidenceObserver:observer};
  new Function('window',fs.readFileSync(path.join(dir,'apex/static/insight-research.js'),'utf8'))(w);
  const h=w.ApexResearch.create();
  return (sec,holes,invalid)=>{
    const t=start+sec;
    const s={now:'2027-01-04 10:00:00',published_s:t,atm:25000,w0:'2027-01-05',
      feed:'LIVE',health:{lag_s:0},lot_size:25,slice_limit:50};
    const rows=Array.from({length:6},(_,i)=>({
      value:i===3?NaN:(i+1)*(sec===0?10:sec===5?5:-10),
      quality:i===3?0:1,budget:sec<60?1:10*(i+1)
    }));
    for(const i of holes)delete rows[i];
    if(invalid)rows[1]=invalid.value;
    if(observer)w.observerInputs={state:s};
    const current={at:t,strike:s.atm,side:'CE',qty:25,net:sec<60?0:-0,rows};
    return h.sample(s,{current});
  };
}
let frames=0,comparisons=0,recoveries=0;
for(const observer of [false,true])for(const sparseStart of [false,true]){
  for(const holes of [[0],[1],[2],[0,1,2]]){
    const read=load(root,observer),control=reference&&load(reference,observer);
    const keep=[1,2,3,5,6].filter(n=>!holes.includes(n-1));
    const total=keep.reduce((v,n)=>v+n*n,0),covered=keep.reduce((v,n)=>v+10*n,0);
    function check(...args){
      const out=read(...args);
      if(control){
        const old=control(...args);
        assert.deepStrictEqual(out,old);
        assert.equal(JSON.stringify(out),JSON.stringify(old));
      }
      frames++;
      return out;
    }
    // Leave five seconds between the first two publications. Only the
    // first can qualify at 60–63s, and neither qualifies just after 63s.
    for(const sec of [0,5,10,15,20,25,30,35,40,45,50,55,59.75,60,63,63.25,65]){
      const out=check(sec,sparseStart||sec>=60?holes:[]);
      assert(!out.paused);
      if(sec===60||sec===63||sec===65){
        const before=sec===65?total/2:total;
        assert.deepStrictEqual(out.comparison,{before,after:-total,covered,exactOverlap:false,
          changed:-0,shared:-total-before,mix:total+before});
        comparisons++;
      }else assert.equal(out.comparison,null);
    }
    if(sparseStart){
      // The old reader threw on a restored row. The first dense tick must
      // still compare only the observed rows from the five-second sample.
      const recovered=read(65.25,[]);
      assert.deepStrictEqual(recovered.comparison,{before:total/2,after:-total,covered,
        exactOverlap:false,changed:-0,shared:-1.5*total,mix:1.5*total});
      recoveries++;
    }
    for(const value of [undefined,null])assert.equal(check(66,[],{value}).paused,true);
  }
}
console.log(JSON.stringify({frames,comparisons,recoveries,reference:!!reference}));
