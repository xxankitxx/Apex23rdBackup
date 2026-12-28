const {model,held,run,first}=require('./h.cjs');
const m=model().ApexEvidence.create();const f=m.next(held(102),'CE');
console.log('record keys per row',f.current.rows.map(r=>Object.keys(r.facts?.record||{}).length));
const st=first(m);console.log('stage fill bytes',Buffer.byteLength(JSON.stringify(st.fill)),'keys',Object.keys(st.fill).join(','));
console.log('peers bytes',Buffer.byteLength(JSON.stringify(st.fill.peers)));
