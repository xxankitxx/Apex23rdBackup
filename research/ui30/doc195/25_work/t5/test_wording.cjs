// Agent 25: runs agent 06's own 30 checks on the reworded page, then three checks of the words. node test_wording.cjs
const {execFileSync}=require('child_process'),fs=require('fs'),D='D:/ApexOptions/research/ui30/doc195/25_work/';
let out='';try{out=execFileSync('node',[D+'test_page.cjs',D+'t5/195M_wording.html'],{encoding:'utf8'})}catch(e){out=e.stdout||String(e)}
const last=out.trim().split('\n').at(-1),all=out.match(/^ +all: (.*)$/m);console.log(last,'|',all&&all[1]);
// the three words, checked by running the page script with the same stand-in: reuse the test file's classes
const src=fs.readFileSync(D+'test_page.cjs','utf8').split("let pass=0")[0].replace("process.argv[2]||ORIG","'"+D+"t5/195M_wording.html'");
const f=new Function('require','process','console',src+"return {rows,$,doc}");const {rows,$,doc}=f(require,process,console);let p=0,b=0;const ok=(n,c)=>{c?p++:b++;console.log((c?'ok    ':'FAILS ')+n)};
const mine=rows.filter(r=>/event log/.test(r.querySelector('summary').textContent));ok('16 rows carry "event log", all on 2 and 9 November',mine.length===16&&mine.every(r=>['2026-11-02','2026-11-09'].includes(r.dataset.date)));
ok('no row and no card says inferred',rows.every(r=>!/inferred/i.test(r.querySelector('summary').textContent))&&doc.querySelectorAll('.card').every(c=>!/inferred/i.test(c.textContent)));
$('#find').value='event log';$('#find').fire('input');ok('searching "event log" gives those 16',rows.filter(r=>!r.hidden).length===16);console.log(p+' passed, '+b+' failed');
