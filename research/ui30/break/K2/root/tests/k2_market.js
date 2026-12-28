const fs=require('fs'),path=require('path');
for(const S of process.argv.slice(2)){const w={performance:{now:()=>0}};for(const f of ['score-trail.js','live-card.js'])new Function('window',fs.readFileSync(path.join(S,f),'utf8'))(w);
const g={};new Function('window',fs.readFileSync(path.join(__dirname,'live_card_25dec_states.js'),'utf8'))(g);const {STATES,RIG}=g,L=w.ApexLiveCard,T=1766554614.2;
w.ApexBooks={name:c=>c,short:c=>c};const box=()=>{const o={};return{getItem:k=>o[k]??null,setItem(k,v){o[k]=v}}};
const f=o=>{const k=L.control({store:box(),clock:()=>0,wall:()=>T});const s=k.step({...STATES.for[0],...o},RIG.trade({})).m.small[2];return s.label+' | '+s.text+' | '+s.more;};
console.log('==',path.basename(path.dirname(S)));
console.log('fresh, stocks waiting    :',f({stocks:{line:'Waiting for the stocks'},queue:{line:'No clear buyer or seller'}}));
console.log('16 s old, stocks waiting :',f({ageMs:16000,state:'paused',stocks:{line:'Waiting for the stocks'},queue:{line:'No clear buyer or seller'}}));
console.log('16 s old, both waiting   :',f({ageMs:16000,state:'paused',stocks:{line:'Waiting for the stocks'},queue:{line:'Waiting for order changes'}}));
console.log('16 s old, both there     :',f({ageMs:16000,state:'paused',queue:{line:'No clear buyer or seller'}}));}
