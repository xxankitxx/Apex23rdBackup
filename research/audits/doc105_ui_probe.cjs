const fs=require('fs'), vm=require('vm');
const code=fs.readFileSync('apex/static/app.js','utf8');
const source=code.slice(code.indexOf('let futHi = null, futLo = null;'),code.indexOf('let liveHoldBase'));
function probe(cached) {
  const label={textContent:''};
  const c={S:null,last:cached?{0:26000}:{},idOf:()=>cached?0:-1,nil:x=>x==null,fmt:(x,n)=>x.toFixed(n),$:()=>label};
  vm.createContext(c); vm.runInContext(source,c);
  c.S={now:'2026-11-23 15:30:00',fut_hi:26000,fut_lo:25400};vm.runInContext('updateDayRange()',c);
  c.S={now:'2026-11-24 09:20:00',fut_hi:25550,fut_lo:25500};vm.runInContext('updateDayRange()',c);
  return label.textContent;
}
const out={fresh_state_only:probe(false),previous_session_tick_cached:probe(true),expected:'H 25550.00  ·  L 25500.00'};
fs.writeFileSync('research/audits/doc105_results/ui_reset.json',JSON.stringify(out,null,2));
console.log(JSON.stringify(out,null,2));
