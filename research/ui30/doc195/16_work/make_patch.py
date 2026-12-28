# The counted record as one quiet badge in the opened LIVE row. Works on a copy, writes a patch made of lines.
import difflib,os
src="D:/ApexOptions/apex/static/insight-levels.js"; raw=open(src,"rb").read(); nl="\r\n" if b"\r\n" in raw else "\n"; a=raw.decode("utf-8"); st=os.stat(src)
old="    const facts={badges:badges.slice(0,10).map(b=>({text:clip(b.text),tone:b.tone})),tables,record,ruler};"; assert a.count(old)==1
new=nl.join(["    // The counted record, last in the list (docs/195 part 16): 947 sessions of the index, Dec 2022 to Oct 2026. 91,884 visits to levels",
"    // held first 50.5 times in 100, 28,074 to plain prices 50.3, levels of strength 40 or more 50.1. Spread and charges ask for 55.",
"    const counted={text:'Levels held 50 in 100, like any price · pays from 55',tone:'quiet'};",
"    const facts={badges:[...badges.slice(0,9),counted].map(b=>({text:clip(b.text),tone:b.tone})),tables,record,ruler};"])
b=a.replace(old,new); d="".join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),"a/apex/static/insight-levels.js","b/apex/static/insight-levels.js",n=2)); open("16_record.patch","wb").write(d.encode("utf-8")); print(len(raw),"bytes",st.st_mtime,"line ends",repr(nl)); print(d)
