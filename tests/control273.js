'use strict';
// A comparison always needs the real frozen files, even when called by hand.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const root=path.join(__dirname,'..');
const label='A separate Doc 268 control is required. Run pytest tests/test_audit273.py to reconstruct it.';
if(!process.argv[2]||!fs.existsSync(process.argv[2]))throw Error(label);
const folder=fs.realpathSync(process.argv[2]);
if(folder===fs.realpathSync(root))throw Error(label);
const source=fs.readFileSync(path.join(root,'docs/evidence269/source.json'),'utf8').replace(/\r\n/g,'\n');
if(crypto.createHash('sha256').update(source).digest('hex')!=='628bbc7312621673035b05d9537128f19826f86b818548011d418b972bf53c0f')
  throw Error(label+' Wrong source inventory');
const manifest=JSON.parse(source);
for(const [file,hash] of Object.entries(manifest)){
  if(!/^apex\/(static\/[\w-]+\.js|session_evidence\.cjs)$/.test(file))throw Error(label);
  const target=path.join(folder,file);
  if(!fs.existsSync(target))throw Error(label+' Missing '+file);
  const bytes=fs.readFileSync(target,'utf8').replace(/\r\n/g,'\n');
  if(crypto.createHash('sha256').update(bytes).digest('hex')!==hash.before)
    throw Error(label+' Wrong source for '+file);
}
module.exports=folder;
