import io,re
R='D:/ApexOptions/research/ui30/doc194/04_work/copy/tests/'
def go(f,ps):
    s=io.open(R+f,encoding='utf8',newline='').read()
    for a,b in ps:
        assert a in s,(f,a); s=s.replace(a,b)
    io.open(R+f,'w',encoding='utf8',newline='').write(s)
H="agree:[{held:true},{held:true},{held:true}],disagree:[{held:true}]"
go('live187_panel.cjs',[("agree:['a','b','c'],disagree:['d']",H),
 ("lab:{plain:{rows:[{k:'way',text:'Slight lean up over the next 15 minutes'}]}}","lab:{path:[{h:120,mu:2,sd:10}]}")])
go('observer_24dec.cjs',[("agree:['a','b','c'],disagree:['d']",H),
 ("plain:{rows:[{k:'way',text:'Slight lean up'}]}","path:[{h:120,mu:2,sd:10}]"),("r.versions[3]","r.versions[4]")])
