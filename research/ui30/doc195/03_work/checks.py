from record import *
nogap=lambda t:ok(t) and str(t.m['gap'])!='True'
def short(name,out):
    print(f'{name:34s}',end='')
    for h in(30,60,120):
        print(f' | {h}s',*[f"{c} {out[h,c][0]}/{out[h,c][1]}" for c in('0-2','2-5','>5','red','not red') if (h,c) in out],f"red {out[h,'red'][0]/out[h,'red'][1]*100:.0f}% ({out[h,'red'][2][0]:.0f}-{out[h,'red'][2][1]:.0f}) avg {out[h,'red'][3]:+.1f}",end='')
    print(flush=True)
short('MAIN',table('',ok,show=False))
short('(a) no feed pause',table('',nogap,show=False))
short('(b) document screen',table('',lambda t:t.screen,show=False))
short('(c) ask in, bid out',table('',lambda t:True,basis='quotes',show=False))
short('(d) from 12 Nov (30 sessions)',table('',lambda t:ok(t) and t.day>='2026-11-12',show=False))
short('    before 12 Nov',table('',lambda t:ok(t) and t.day<'2026-11-12',show=False))
short('(e) Pullback alone',table('',lambda t:ok(t) and t.book=='apex_edge',show=False))
short('(e) Opening range alone',table('',lambda t:ok(t) and t.book=='spot_orb45',show=False))
short('(f) bid covers the whole order',table('',ok,full=True,show=False))
short('all 146, no price check',table('',lambda t:True,show=False))
