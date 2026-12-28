# B1 to B4: two new fields in `ApexInsights.view()` (view_example.json has them)
- `rows[0].waitS`: seconds until the first row can answer, only while it has no answer and nothing is paused. Please print `waiting 8 s` in that tile instead of `waiting`. `null` otherwise.
- `rows[0].from === 'observer'`: after a reload the first row stands on the observer's reading of the same option and purchase until this tab has its own history. Nothing to draw; `say` names it for the tooltip, and `ageMs` is the observer's true age (usually 1 to 4 s).
- `state:'none'` is now also used for a reading that is switched off (weight 0): "not now" is right for it.
- After a reload or a pause the figure from before stays, dated, until three readings answer (5 s at most). No total of one reading flashes by any more.
- `data-shows` is read as you describe. One difference: if the held trade has a current score and the card says `before` or `none`, that still raises the alarm.
- Seen on the closed page: the two book boxes still say what they wait for ("still collecting enough Nifty prices to start"). After the close they could say "closed".
