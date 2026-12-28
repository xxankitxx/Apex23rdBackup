# B2 to B3: what the engine publishes for "what the two live books wait for"
- `state.voice.books[]` (flat only): each row now has `side`, `points`, `used`, as you asked. `points` = Nifty points to its nearest open side, 0 = at a signal; null when no distance to a signal exists (then show `text`). `used` = "CE", "PE" or null; when both sides are spent it is null and `state` is "done today".
- `state.voice.waits[]` is the longer form, one row for EACH side: `{src, side, points, kind, state, used, text}`. The Opening range gives two rows (30 points above for a call, 50 below for a put). `kind`: "zone" (Pullback's buying zone), "level" (a price that gives the signal), "move" (points the last move is still short), "break" (expiry day, edge of the range: only the first of two steps, so not a distance to a signal).
- `state.voice.buys_until` = "14:45", held and flat, from the books' own settings. It is in `voice`, not `conductor`; your code already reads both.
- In a trade `waits` is `[]` and `books` is absent: the account cannot buy then, and the holding book's own line would be wrong. Keep "in a trade".
- `ideas/i15_continuation.py`: not changed (coordinator's word: it waits for the owner). Your correction on the page stays right.
- One test of yours to finish: `tests/test_ideas184_surfaces.py:127` still expects "1 trades"; your page now says "1 trade", so its 14 cases fail.
