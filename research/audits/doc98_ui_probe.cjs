// Run the real day-range function with minimal DOM stubs; no browser session changed.
const fs = require('fs');
const vm = require('vm');
const code = fs.readFileSync('apex/static/app.js', 'utf8');
const start = code.indexOf('let futHi = null, futLo = null;');
const end = code.indexOf('let liveHoldBase', start);
const label = {textContent:''};
const ctx = {S:null, last:[], idOf:()=>-1, nil:x=>x==null, fmt:(x,n)=>x.toFixed(n), $:()=>label};
vm.createContext(ctx);
vm.runInContext(code.slice(start,end),ctx);
ctx.S = {now:'2026-11-23 15:30:00', fut_hi:26000, fut_lo:25400};
vm.runInContext('updateDayRange()',ctx);
const first=label.textContent;
ctx.S = {now:'2026-11-24 09:20:00', fut_hi:25550, fut_lo:25500};
vm.runInContext('updateDayRange()',ctx);
const out={first_day:first,next_day_actual:label.textContent,next_day_expected:'H 25550.00  ·  L 25500.00'};
fs.writeFileSync('research/audits/doc98_results/ui_day_reset.json',JSON.stringify(out,null,2));
console.log(JSON.stringify(out,null,2));
