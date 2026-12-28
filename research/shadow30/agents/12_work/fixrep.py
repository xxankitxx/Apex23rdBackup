p='D:/ApexOptions/research/shadow30/agents/12.md'; s=open(p,encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("Seven of them trade 1 to 73 times a day around zero before costs, then pay 0.52 % a trade.","The six busy ones trade 16 to 73 times a day, make about zero before costs (-0.25 to +0.16 %) and then pay 0.52 % a trade.")
r("Two are comparisons for each other's books and stay. Only","Three comparison books stay. Only")
r("249 had been up 5 %","250 had been up 5 %")
r("The opposite happens as often (idea 8)","But skipping that sale did not help overall (idea 8)")
r("Fade and turn: -0.36 to -0.62 %","Fade and turn, held 5 min: -0.58 to 0.00 %")
r("When the signals are rebuilt, a second or so of difference turns the book's own-rule result from -0.65 to +0.70 %, so chance is larger than the effect.","The rebuilt copy of the same book (75 % the same trades) makes +0.70 % where the live trades make -0.65 %, so chance is larger than the effect.")
r("needs about three more months","needs about four more months")
r("| +0.37 % (-0.62 to +1.51) | FAILS |","| +0.37 % (-0.62 to +1.51) | FAILS (without its best two trades -1.25 %) |")
open(p,'w',encoding='utf-8').write(s)
