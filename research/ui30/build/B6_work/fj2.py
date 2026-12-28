p="D:/ApexOptions/apex/static/folds.js"; s=open(p,encoding="utf-8",newline="").read()
a="""    for (const part = whole.split(/(?<=[.;]) /); over() && part.length;) { part.pop(); main.textContent = part.join(' ').replace(/[.;]$/, ''); }
"""
b="""    for (let t = whole; over() && t;) { t = t.slice(0, Math.max(0, t.lastIndexOf('. '), t.lastIndexOf('; '), t.lastIndexOf(' · '))); main.textContent = t; }
"""
assert s.count(a)==1; s=s.replace(a,b); open(p,"w",encoding="utf-8",newline="").write(s)
