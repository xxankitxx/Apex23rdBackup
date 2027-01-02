'use strict';
// Both temporary workers use the Doc 260 prepared configuration.
// Keep the full Doc 259 trace, account and delivery assertions intact.
const fs=require('node:fs'), path=require('node:path'),assert=require('node:assert/strict');
let s=fs.readFileSync(path.join(__dirname,'pipe260.cjs'),'utf8');
assert.equal(s.split("if(build==='after'){").length,2);
s=s.replace("if(build==='after'){","{")
   .replace('docs/evidence260','docs/evidence268')
   .replace('pipe260-','pipe268-');
s=s.replace("args.unshift('--no-lazy');", "args.unshift('--no-lazy');if(build==='after')args.push(require('./image268.cjs')(disk,args));");
const tap=require('./filetap265.cjs').toString();
// Inject the same file-operation clocks into both real Windows children.
const hook="fs=require('node:fs'),rl=require('node:readline'),create=rl.createInterface;";
const footer='rows.push(current);current=null;';
const more="replace("+JSON.stringify(hook)+","+JSON.stringify(hook+" const readIO=("+tap+")(fs); const image=process.execArgv.some(k=>k.startsWith('--snapshot-blob='));")+");"+
  "replace('current={seq,','current={seq,image,');"+
  "replace('assert.equal(r.seq,2*i+2);',\"assert.equal(r.image,build==='after');assert.equal(r.seq,2*i+2);\");"+
  "replace("+JSON.stringify(footer)+","+JSON.stringify("current.io=readIO();if(current.io)current.write=current.io.open+current.io.data+current.io.close;"+footer)+");";
s=s.replace("new Function('require','__dirname',code)",()=>more+"new Function('require','__dirname',code)");
new Function('require','__dirname',s)(require,__dirname);
