# Agent 11 plan (written before any result; only the brief, last night's reports and the code were read)
Books: straddle_spike futures_only random_entry premium_momentum fade_switch fade_switch_r002 fade20 fade60 fade60x fade3x. r002 is merged into fade_switch where trades are the same.
YARDSTICK (description, no rule). Every 20 s of every session, buy the nearest in-the-money call and put at the ask one second later.
  a) with four exits: how many lose, how many are STRAIGHT, how dear (same limits as facts.py, without iv_rise, which a tape cannot give).
  b) exit-free test "DIRECT": within 30 minutes the bid is 5 % under the price paid before it was ever 1 % over it. Computed for every real trade of every book too,
     against random buys on the same day, same side, within 60 minutes of the real one. This separates a bad entry from a tight exit.
IDEAS (chosen on odd days, judged on even, and the reverse; then early16; controls: same rule on random_entry, and dropping as many trades at random)
1 UNEXPLAINED PRICE. Refuse if the option rose in the last 60 s by more than 2 / 4 / 6 % beyond what Nifty's own move times delta explains.
  Reason: the part Nifty does not explain is hurried buying and should come back.
2 SPREAD. Refuse if ask-bid is over 0.15 / 0.25 / 0.40 % of the price. Reason: a certain cost.
3 PAYS THE COST. Refuse if 12 Nifty points x delta is under 3 / 5 / 8 % of the price paid. Reason: cost is a fixed ~0.5 %, so a small possible win cannot carry it.
4 CONFIRM. Buy 20 / 60 / 120 s after the signal and only if the option is then above its price at the signal. Reason: straight losers go wrong at once; pay a little more to skip them.
5 FAIL FAST. Sell when the bid is 3 / 5 / 7 % under the price paid and it was never 1 % over. Reason: aims exactly at straight losers.
6 BOTH LEGS (new book). At the signal buy the call AND the put, half the money each, sell both after 5 / 15 / 30 minutes. Reason: these books do not know the side but may know that a move is on.
7 LIMIT FOR FADES (fade_switch and the four fades). Order 0.5 / 1 / 2 % under the signal price, good for 60 s, else no trade. Reason: a fade buys what is falling, so a cheaper price should come.
Fills: ask one second after the decision, bid one second after the sale decision, 0.30 % charges. Ideas 4 and 7 move the buy, so the exit is rebuilt on Nifty and compared with the old buy under the
same rebuilt exit; the four fades keep their recorded sale second.
Two years: only for ideas that survive here and that minute bars can express (3, 5, 6).
