"""Proposed corrections to Section 1 of document 195, as a patch. The document itself is not touched."""
import difflib
P="D:/ApexOptions/docs/195_FULL_PERIOD_TRADES_AND_DYNAMIC_LEVELS_25DEC.md"
s=open(P,encoding="utf-8",newline="").read(); crlf="\r\n" in s; a=s.replace("\r\n","\n")
R=[
("| Account export and reconstructed path | 318 exported closes on 44 dates, plus 16 separately marked inferences on two dates. | Reconstruct what the account appears to have taken. Never count a second book just because its trade is identical. |",
 "| The live account's own trades | 334 closes on 46 dates. The engine's event log, `data/paper/events_<day>.jsonl`, names the account on every date and prints each sale with the capital after it. All 334 agree with it. 318 are also in the daily export, which was not written on 2 and 9 November. | The account's record. Never count a second book just because its trade is identical. |"),
("**Two missing exports.** The 2 November commentary has four ordered entry identifiers matching c20_9x, c20_9v and RAW. The three ledgers agree on instrument, entry and exit timestamps, prices, P&L and units. I used one c20_9x sequence. The 9 November commentary has twelve identifiers matching only conductor. Matching uses rounded entry epoch seconds as in `apex/engine/commentary.py:137`. These 16 are evidence-backed inferences, not exported rows. Three other open book snapshots on 2 November still have no imputed sale. The 17–18 October exports were empty. The extra 20 October tick filename is only 224 bytes and has no corresponding dated closed ledger or archived price table. I found no basis for adding a trade on it.",
 "**Two missing exports, settled by the engine's own event log.** On 2 November `events_2026-11-02.jsonl` says `champion c20_9x` at 08:23:11 and prints four sales ending at ₹143,183. c20_9v and RAW made the same four trades for the same money. On 9 November `events_2026-11-09.jsonl` says `champion conductor` at 08:45:05 and, like the account's journal `conductor_2026-11-09.jsonl`, shows twelve sales ending at ₹159,664. Ten other books share eleven of those twelve purchases but end the day between +₹30,543.50 and +₹107,188.25 before charges, so a near match would have given a wrong figure. These 16 rows are recorded account trades, not inferences. The export is written by the close, and on both days the engine was stopped before it.\n\n**One row was not bought by the account of that moment.** On 29 October the account was t28_cheap until 11:40:20 and t28_gap after it. t28_gap had bought at 10:58:29 (+₹5,986.39), so the account took over an open trade.\n\nThree other open book snapshots on 2 November still have no imputed sale. The 9 November file was last saved at 14:43, so other books' later closes that day are missing. The 17–18 October exports were empty. 20 October was an exchange holiday."),
("Nine previously nonnegative outcomes become negative under this convention.\n",
 "Nine previously nonnegative outcomes become negative under this convention. The last traded price is not a price anyone was offered. At the recorded ask and bid of the same moments, with the same units and charges (`truefill.after_costs`), the 334 trades add up to +₹91,531.18 and the 318 exported ones to +₹1,907.20.\n"),
("| Inferred dates separately | 16 |","| 2 and 9 November, no export written | 16 |"),
("| Combined descriptive sum | 334 |","| All 46 dates | 334 |"),
("The inferred days contribute most of the combined surplus. **Do not quote the combined number without the exported-only result.**",
 "One day, 17 November (+₹276,566), is 196 % of the sum, and the other 45 days lost ₹135,216. Every day starts again with ₹1 lakh. The same ₹1 lakh carried from day to day would have become about ₹3,000. **Do not quote the sum without the losing days (29 of 46, or 30 at the prices on offer), that one day and the carried-forward figure.**"),
("Neither older gains nor losses are a historical test of today's pair.",
 "Neither older gains nor losses are a historical test of today's pair: 39 of the 334 trades came from its two books, the first on 26 November."),
]
b=a
for old,new in R:
    assert b.count(old)==1,(b.count(old),old[:60]); b=b.replace(old,new)
name=P.split("/")[-1]
d="".join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),"a/docs/"+name,"b/docs/"+name,n=1))
open("doc195_section1.patch","w",encoding="utf-8",newline="\n").write(d); print("CRLF in the document:",crlf,"| patch lines",d.count("\n"),"| replacements",len(R))
