import hdr
p='D:/ApexOptions/research/ui30/doc195/25.md'; t=open(p,encoding='utf-8').read()
a=t.index("**02's advice to let the account pay the last price"); b=t.index("**06's advice to show \"5 % up before"); 
t=t[:a]+"**02's purchase rule: WAITING.** My first measure of this was not good enough and is withdrawn. The new one is being run; this paragraph will be replaced.\n\n"+t[b:]
open(p,'w',encoding='utf-8',newline='\n').write(t); print(len(t.splitlines()))
