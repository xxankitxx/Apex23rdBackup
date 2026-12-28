p='inject.js';s=open(p,encoding='utf-8').read()
a="  const K=window.__k3={"
assert s.count(a)==1
s=s.replace(a,"  try{if(!sessionStorage.getItem('k3')){localStorage.clear();sessionStorage.clear();sessionStorage.setItem('k3','1');}}catch{}\n"+a)
b="cost:j.analysis?.cost,held:six(held),keys:held&&Object.keys(held).join(' ')};}"
assert s.count(b)==1
s=s.replace(b,"cost:j.analysis?.cost,held:six(held),rows:(j.analysis?.rows||[]).map(r=>({k:r.k,net:r.net,coverage:r.coverage,at:j.at})),keys:held&&Object.keys(held).join(' ')};}")
open(p,'w',encoding='utf-8',newline='\n').write(s)
