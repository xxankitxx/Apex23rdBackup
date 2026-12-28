24 Dec 2026, first gap (laptop off, 12:33:28 to 12:50:33): the 20 option contracts missing from the first recovery.
They were on the morning contract list only: weekly 25950 to 26150, next week 25550 to 25750, calls and puts.
Broker's own one-second price history, 12:30:00 to 12:51:00.
ALL_gap_123329_125034.parquet holds the lost seconds only (exchange time), marked as recovered: 4,744 rows.
A second in which a contract did not trade has no row; nothing was filled in or invented. Some of these barely trade (fewest: 2 rows).
Checked against our own tape for 12:30:00 to 12:33:27: research/live24dec/agents/08_work/check20.txt. 3 contracts had no tape price to compare.
After the 12:50 restart none of the 20 was streamed until 15:31; that stretch is not in these files.
NOT recoverable: the order book, bids and asks, and the order of trades inside a second.
