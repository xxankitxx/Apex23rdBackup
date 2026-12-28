# What the books get wrong (24 December 2026, written at 12:05 during the session)

Each suspected mistake was taken from today's trades and then checked on past trades. A bad result on one trade is not called a mistake unless the past trades agree.

**Where the past trades come from**
- **Two earlier years:** about 1,460 of the pair's trades, rebuilt from real option prices (14 Nov 2024 to 16 Oct 2026).
- **Live weeks:** 189 trades of the live account and 98 trades of the pair (9 Nov to 22 Dec).
- **Today:** 733 trades across all books until 12:00, but only 203 different entries. Most books copy each other.

## 1. Mistakes the past trades confirm

### 1.1 Opening range buys too late, after the move has mostly happened
This is the clearest mistake found. The further Nifty has already gone from its open, the worse the trade.

| Nifty's move from the open, in the trade's direction | Trades | Lost | Average result |
|---|---|---|---|
| Less than 0.4 % | 429 | 232 | **+1.34 %** |
| 0.4 to 0.6 % | 71 | 44 | -0.84 % |
| 0.6 % or more | 38 | 26 | **-4.36 %** |

- It holds in both halves of the two years, under all three ways of assuming the fill, and at every line tried from 0.3 to 1.0 %.
- Caution: it was the one clear result among about 20 checks, and 38 trades is a small group. It needs a live trial before it is trusted.
- Today's 10:00 put was bought at 0.45 %, so a 0.5 % limit would have kept that winner.

### 1.2 Breakout makes small wins and takes big losses
- Live account: 12 trades, 6 lost. Average win **+6.9 %**, average loss **-13.0 %**. It needs about 65 % winners to break even and had 50 %.
- Today it sold three winners at +4.5, +5.0 and +4.0 %. Within 30 minutes of each sale the same option had been +20 to +29 % above the entry. That last part is hindsight, since nobody sells at the best price.
- The cause is its "stalled while in profit" sale, with no equally quick exit for a losing trade.
- Caution: 12 trades is very few.

### 1.3 The Leader's losses are as big as its wins, and it loses more often
- Its current version, live account: 53 trades, **32 lost**. Average win +10.9 %, average loss -10.3 %, average trade -1.9 %.
- Today it bought the 25400 put at 159.90 and sold at 135.40, **-15.3 %**. It has no fixed 10 % stop.
- The live pair does not follow the Leader. "Pair + Leader + Breakout" does, and lost Rs 19,452 on that trade.

### 1.4 Many books are one idea counted many times
- The 11:06 put was bought by 30 books outside the accounts and all 30 lost. The Leader's put at 11:05 was bought by 19, and all 19 lost. The 09:28 put was bought by 28, and 27 won.
- So "many books agree" is not extra evidence. The panel reading "Books on this side" should be read with that in mind.

## 2. Things that looked like mistakes today, but the past trades do not confirm

| Suspected mistake | Today | Past trades |
|---|---|---|
| Pullback buying late in the move | 11:06 put bought with Nifty 0.68 % down, lost | No difference: 59 to 61 of about 105 late trades lost, average about the same as the others |
| Buying against the day | 11:45 call while Nifty is below its open | No clear difference for either book |
| Buying the same side again after a win | 11:06 put after two winning puts | Slightly worse, within chance |
| Opening range buying in its first minute, on a tiny break | 10:00 put, broken by 0.2 points, won | No clear difference |
| No early profit protection on Pullback | 09:28 put went +10.9 %, then below entry, then hit +20 % | Every floor tested lowered Pullback's result. Kept in shadow by your decision |
| Waiting for a cheaper entry | 8 % cheaper two minutes after the 09:28 entry | None of the 39 ways tested reliably helped |
| Bank Nifty against the trade | Flat at the losing entry, and more against both winners | Not tested yet. Set for after today's close |

## 3. The biggest problem is not a single mistake
**Pullback has no shown edge.** Over the two earlier years it averaged between -0.2 and -1.0 % a trade after costs, depending on the fill assumption, and about 60 % of its trades lost. None of the six checks separated its good trades from its bad ones. Its live weeks were good (+3.2 % a trade over 69 trades), and that is why it is in the pair. Fixing small faults will not create an edge that is not there.

## 4. What I would do, in order
1. **Shadow account: the pair, with Opening range refusing to buy once Nifty is 0.5 % or more from its open in that direction.** **Corrected in the evening of 24 Dec:** read at the moment of the signal, as the engine reads it, the rule refuses 79 of 537 trades over two years (53 lost, -3.6 % a trade), not 61. On the live pair it would have refused 9 of 29 trades, only 4 of them losers, and **cost** money. So its support is weaker than this note first said, and it belongs in shadow only (research/live24dec/agents/11.md).
2. **Do not add Breakout or the Leader to the live pair.** Their loss sizes explain why.
3. **Test Bank Nifty at entry after the close,** as already planned.
4. **Leave Pullback's rules alone** and let the scorecard judge it on real fills.

Nothing in the live system was changed. Checks: `research/live24dec/patterns.py`, `patterns.txt`, `late_orb.py`, `late_orb.txt`.
