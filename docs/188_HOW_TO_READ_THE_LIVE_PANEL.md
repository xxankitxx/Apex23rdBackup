# 188 — How to read the screen

Rewritten 25 December 2026. Everything keeps its place, with a trade on or with none.

## In five seconds

1. **The name** at the top of the card is the book that gave the trade.
2. **The big number** is the total score, −100 to +100. Above zero is for the trade, below zero against it.
3. **The word** beside it: HOLD, SPLIT or AGAINST. With no trade: TAKE, NO CLEAR LEAD or STAY AWAY.
4. **The rupees** are your paper money on this trade. "If sold now" also takes off the charge of selling.
5. **The long bar** shows where the price stands between the stop and the target.

**The score is not proven and it sells nothing.** The account buys and sells by its own rules, whatever the word says.

## The total and its word

| Total | With a trade | With no trade |
|---|---|---|
| +20 or more | HOLD | TAKE |
| in between | SPLIT | NO CLEAR LEAD |
| −20 or less | AGAINST | STAY AWAY |

The number moves at once. Near a line the word waits 10 seconds, so it does not flicker. Under 3 answers it says TOO FEW ANSWERS.

## The nine tiles

Nine readings, always in the same places. Their points add up to the total. ▲ is for the trade, ▼ against it, ● neither.

| Tile | What it looks at |
|---|---|
| Market evidence | price levels, stocks and orders |
| Option forecast | what this option may do next |
| Market push | Nifty, banks and big stocks (only with a trade on) |
| Day direction | the day so far |
| Other books | which side the other books took (only with a trade on) |
| Option chart | the call chart and the put chart |
| Option holding up | whether an option costs more than it should |
| Past patterns | how trades like this one went (only with a trade on) |
| Next 2 minutes | where Nifty leans |

## When something is old

A value that stops stays on the screen and says how old it is. After 60 seconds it says OLD with the time, and the word goes. If the whole screen stops, a red line under the header says why.

## The rest of the page

- **Line under the header**: a warning, or BOUGHT and SOLD. It is empty when all is well.
- **Below the tiles**: today's result, the nearest levels, the market, today's trades, the lights, one remark, the paper accounts.
- **After a sale** the card keeps that trade and its result until the next signal.
- **Closed lines** at the foot open with a click; each shows one live figure. "Panels" in the header opens the right one.

## See it when the market is shut

`py -3.13 -m apex.preview_server` and open http://127.0.0.1:8785: a recorded session with a trade on.
For another moment add `8785 flat`, `8785 sale` or `8785 closed`. For all nine readings on made-up prices, `8785 sample`.
