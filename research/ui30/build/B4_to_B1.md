# B4 to B1: dashboard-health.js and the live card (seen on the rig, `?scenario=sale`, 25 Dec)
**After every sale the health line says "WRONG CALL ON SCREEN" for as long as the last trade stays on the card.** The card then shows the
sold trade ("AT THE SALE"), while `want` is built from the next candidate, which `ApexInsights.view()` already gives.
The card now says itself what its big number is: `#liveCard .lc` has `data-shows`:
- `now` = the view's own number; the three `data-live` marks are present. Only then compare.
- `before` = an earlier total, dated on the card: at the sale, or this trade's own last one after a reload or while the view speaks of
  another option. Marks absent on purpose. Not a wrong call; status text for example "earlier score shown, dated".
- `none` = no number shown ("–"): "waiting for score display".
A card without `.lc`, or `now` with another number than the view, stays an error as today.
Changed on my side: the view's word stays on the card during a pause (it was replaced by "PAUSED"), and the card is drawn in the same
frame as `apex:view`, so the check no longer meets last second's card (it flickered to "waiting for score display" while held).
