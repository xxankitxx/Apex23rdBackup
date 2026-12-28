24 Dec 2026: the laptop switched off at 12:33:28 and the feed restarted at 12:50:33.
These files are the broker's own one-second price history for 12:33:00 to 12:51:00, all 121 streamed contracts.
ALL_gap_123328_125033.parquet holds the lost seconds only, marked as recovered.
Checked against our own tape where both exist (research/live24dec/recover_check.txt).
NOT recoverable: the order book, bids and asks, and the order of trades inside a second.
The original tape (data/ticks/2026-12-24.jsonl.gz and .p2) is untouched; replays still see the gap.
