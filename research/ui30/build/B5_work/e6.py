def ed(p,prs):
    P="D:/ApexOptions/apex/static/"+p; s=open(P,encoding="utf8",newline="").read()
    for a,b in prs:
        assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
    open(P,"w",encoding="utf8",newline="").write(s)
ed("panels.js",[("mismatch ? `The minutes in this file do not line up (${v.nb} closed, ${v.hist?.bull?.length ?? 0} in the history). The next good minute replaces it.`","mismatch ? \"This minute's file does not agree with itself. The next good one replaces it.\""),
 ("<summary><b>More</b> <span>today's best books","<summary><b>More</b> <span>· today's best books")])
ed("voice.js",[('({print:"LTP", spot:"spot", bid:"bid"})[x.price_basis]','({print:"option", spot:"Nifty", bid:"bid"})[x.price_basis]'),
 ("    prose + `</div><div class=\"v-right\">` +","    (h ? \"\" : prose) + `</div><div class=\"v-right\">` +"),
 ("    now.more + cond.more +","    (h ? prose : \"\") + now.more + cond.more +"),
 ('<div class="v-body${words && !rest ? " v-one" : ""}">','<div class="v-body${words && (h || !rest) ? " v-one" : ""}">')])
