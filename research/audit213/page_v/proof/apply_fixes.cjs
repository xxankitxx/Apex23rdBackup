// Verifier page_v: the proposed fixes of P1, P3, P4 and the page part of P5, applied to MY copy (tree/apex/static) only.
const fs=require('fs'),dir='D:/ApexOptions/research/audit213/page_v/tree/apex/static/';
const edit=(file,pairs)=>{let s=fs.readFileSync(dir+file,'utf8');for(const [a,b,n] of pairs){const c=s.split(a).length-1;if(c!==(n||1))throw new Error(file+': "'+a.slice(0,50)+'" found '+c+' times, wanted '+(n||1));s=s.split(a).join(b);}fs.writeFileSync(dir+file,s);console.log('edited',file,pairs.length,'replacement(s)');};
edit('insight-model.js',[['    LEVEL_HISTORY_REPAIR: true,      // Doc 198: retain completed tests through ordinary late prints','    LEVEL_HISTORY_REPAIR: false,     // recommended true: an ordinary late print no longer erases the tested levels']]);
edit('panels.js',[['  const STEP4 = ["15m call below", "Futures", "5m bounce", "1m hold"];','  const STEP4 = (side) => ["15m " + (side === "CE" ? "put " : side === "PE" ? "call " : "") + "below", "Futures", "5m bounce", "1m hold"];'],
                  ['STEP4.map((label) => ({ label, state: "wait" }))','STEP4(x?.side).map((label) => ({ label, state: "wait" }))']]);
edit('app.js',[['"RAW-ENTRY": "No rules · buy", "RAW-EXIT": "No rules · sell"','"RAW-ENTRY": "No rules buy", "RAW-EXIT": "No rules sell"']]);
edit('session-panel.js',[['rule price','signal price',4]]);
