'use strict';
// Compare the existing prepared configuration with a separately prepared
// candidate. Do not let the candidate be the only one with cached code.
const fs=require('node:fs'), path=require('node:path'),assert=require('node:assert/strict');
let s=fs.readFileSync(path.join(__dirname,'startup260.cjs'),'utf8');
function sub(k,v){assert.equal(s.split(k).length,2);s=s.replace(k,()=>v);}
assert.ok(process.argv.includes('--primed')&&!process.argv.includes('--experiment')&&!process.argv.includes('--prototype'));
s=s.replaceAll('docs/evidence260','docs/evidence261');
sub('let prepMs;', 'const prepMs={};');
sub("if(primed&&b==='after')", "if(primed)");
sub("path.join(box,'prepared')","path.join(box,'prepared-'+b)");
sub('if(prepMs===undefined)','if(prepMs[b]===undefined)');
sub('prepMs=performance.now()', 'prepMs[b]=performance.now()');
sub('apex-cold260-','apex-cold261-');
sub('rows.push({build:b,n,...tm','rows.push({build:b,n,origin:Number(BigInt(env.TEST_ORIGIN)/1000n)/1000,...tm');
new Function('require','__dirname',s)(require,__dirname);
