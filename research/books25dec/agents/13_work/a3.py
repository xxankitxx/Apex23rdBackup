import re
for l in open('a2.txt'):
    if l[0]=='#': print(l.strip()[:60]);continue
    m=re.findall(r'(\d+)m end +(\S+) avg +(\S+) rnd +(\S+?)/ *(\S+) exc +(\S+) (\(.*?\))',l)
    if not m: continue
    t=re.search(r'exc10 odd (\S+) even (\S+) exc30 odd (\S+) even (\S+) \| up after30 (\S+)% hi30 (\S+)',l).groups()
    print(l[:38].rstrip(),l[52:62].strip(),*[f"|{b}/{c} r{d}/{e} x{f}{g}".replace('+','') for a,b,c,d,e,f,g in m],'|',*t)
