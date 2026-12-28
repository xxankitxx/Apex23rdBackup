"""Builds the add-on to agent 8's 08_card.patch on a copy: while the next level is being tested the row says so, and that the odds are even."""
p='D:/ApexOptions/research/ui30/doc195/18_work/fix/insight-levels.js'
b=open(p,'rb').read(); s=b.decode('utf-8'); crlf='\r\n' in s; print('line ends', 'CRLF' if crlf else 'LF', len(b)); s=s.replace('\r\n','\n')
a="""    const when=age>=15?'price '+long(age)+' old':n?'tested '+(ago<60?'just now':long(ago)+' ago'):'';\n"""
assert s.count(a)==1
s=s.replace(a,"""    // A test is running: from the touch until the page's own rule calls it held or broken, 90 seconds at most. Nothing recorded tells
    // which it will be (docs/195 part 18: on the line 50 of 100 held, the same where no level stands). Words only, never a number.
    if(v&&v.z.touch!==null&&age<15)return (up?'▲ ':'▼ ')+whole(v.z.p)+' · futures · on it now · hold or break: even odds';\n"""+a,1)
a="""    const face=map?mapWords(direction>0?map.up:map.down,direction>0,now,now-map.t):'';\n"""
assert s.count(a)==1
s=s.replace(a,"""    // The level under test keeps the row while the price stands a point past it.
    const testing=map&&(map.ladder||[]).find(v=>v.z.touch!==null&&v.z.arm===-direction);
    const face=map?mapWords(testing||(direction>0?map.up:map.down),direction>0,now,now-map.t):'';\n""",1)
open(p,'wb').write((s.replace('\n','\r\n') if crlf else s).encode('utf-8'))
