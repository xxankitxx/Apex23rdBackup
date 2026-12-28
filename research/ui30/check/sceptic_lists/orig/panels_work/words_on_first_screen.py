# Text read by eye from two builder pictures of the first screen at 1366x768 (25 Dec 12:08 and 12:12), then counted.
# A token with a digit counts as a number, any other token with a letter counts as a word. BUILD.md line 22: 60 words, 40 numbers.
import re
flat = """Paper live | Nifty 25,305.05 −220.80 (−0.87%) | VIX 13.27 | Trade Trades Accounts Scores Panels | 11:06:27 BUYS UNTIL 14:45 | ₹1,34,149 +₹34,149 today | Live | Tab muted
No trade open | NOT BOUGHT | Live | 25350 PUT best candidate | Buys until 14:45
TOTAL SCORE | FOR 39 | AGAINST 9 | +30 TAKE | 3 of 6 answered | −100 0 +100
THE OTHER SIDE | 25350 CALL −38 STAY AWAY | SIGNALS NOT TAKEN TODAY | None
TODAY AFTER CHARGES | +₹34,149 | 2 won 0 lost | No money in a trade
PULLBACK still collecting enough Nifty prices to start.
OPENING RANGE the high and low of the first minutes were not recorded today, so it cannot trade.
Not proven buys nothing
Market evidence +6 | Option forecast −9 | Market push after the buy | Day direction waiting | Other books after the buy | Option chart +33 | Option holding up waiting | Past patterns after the buy | Next 2 minutes waiting
LAST TRADE +₹13,338 25450 PUT | NIFTY LEVELS Waiting for the levels | MARKET Waiting for the stocks No clear buyer or seller
TODAY'S PAPER TRADES | 2 trades 2 won 0 lost +₹34,148.74 after charges
BOUGHT SOLD BOOK OPTION RESULT WHY IT SOLD
10:00 10:26 Break of the first 45 minutes' range 25450 PUT +₹13,338.30 Profit lock"""
held = """Paper live | Nifty 25,337.10 −188.95 (−0.74%) | VIX 13.16 | Trade Trades Accounts Scores Panels | 11:10:25 BUYS UNTIL 14:45 | ₹1,24,804 +₹24,804 with this trade | Live | Tab muted
Pullback after a strong Nifty move | HOLDING | Live | 25400 PUT 13 lots expires 29 Dec | NEAR STOP | Held 3m 30s leaves in 26m 30s
TOTAL SCORE | FOR 39 | AGAINST 0 | +39 HOLD | 5 of 9 answered | −100 0 +100
4 up since bought then +35 | Steady for a minute | +60 −60 | bought 11:06 | high +43 low +28 | now 11:10
PROFIT NOW −₹9,345 | −7.2 % best +₹204 | If sold now, after charges −₹9,789 | Cost in and out ₹338
NOW 143.10 | STOP 138.65 | PAID 154.06 | TARGET 184.86 | Not proven sells nothing
Market evidence +3 | Option forecast 0 | Market push waiting | Day direction waiting | Other books +16 | Option chart +20 | Option holding up waiting | Past patterns 0 | Next 2 minutes waiting
TODAY +₹34,149 2 won 0 lost | NIFTY LEVELS 13 to 25,393 25 to 25,356 | MARKET Many stocks hurt No clear buyer or seller
TODAY'S PAPER TRADES | 2 trades 2 won 0 lost +₹34,148.74 after charges
BOUGHT SOLD BOOK OPTION RESULT WHY IT SOLD
10:00 10:26 Break of the first 45 minutes' range 25450 PUT +₹13,338.30 Profit lock"""
for name, text in (("flat 12:08", flat), ("held 12:12", held)):
    tok = [t for t in re.split(r"[\s|]+", text) if re.search(r"\w", t)]
    num = [t for t in tok if re.search(r"\d", t)]
    print(name, "words", len(tok) - len(num), "numbers", len(num), "| without the trades table:",
          "words", sum(1 for l in text.split("\n")[:-3] for t in re.split(r"[\s|]+", l) if re.search(r"\w", t) and not re.search(r"\d", t)),
          "numbers", sum(1 for l in text.split("\n")[:-3] for t in re.split(r"[\s|]+", l) if re.search(r"\d", t)))
