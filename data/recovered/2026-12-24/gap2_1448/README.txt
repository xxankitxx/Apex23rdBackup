24 Dec 2026, second gap: the laptop lost its internet connection. Last price 14:48:07, first price back 14:50:33 (exchange time);
the laptop's own clock, about 1.9 s slow, shows 14:48:06 and 14:50:31.
These files are the broker's own one-second price history, 14:47:00 to 14:51:30, for the 121 contracts streamed at that time.
ALL_gap_144806_145031.parquet holds the lost seconds only (14:48:08 to 14:50:32 exchange time), marked as recovered.
A second in which a contract did not trade has no row; nothing was filled in or invented.
Checked against our own tape in the overlap seconds: research/live24dec/agents/08_work/check.txt
FINNIFTY_FUT came back empty from the broker. NIFTY 24700 CE has no trade in the lost seconds.
NOT recoverable: the order book, bids and asks, and the order of trades inside a second.
The original tape (data/ticks/2026-12-24.p2.jsonl.gz) is untouched; replays still see the gap.
