#!/bin/bash
# Bring my copy up to the real tree for every file that is not one of my own changed ones. Says which files differed.
R=/d/ApexOptions; C=/d/ApexOptions/research/ui30/break/mend_card/copy
MINE="apex/static/live-card.js apex/static/live-card.css apex/static/score-trail.js apex/static/score-trail.css tests/mend_25dec.cjs tests/live_card_25dec.cjs apex/static/insights.js"
for f in $(cd $R && ls apex/static/* tests/*.cjs tests/*.js tests/*.json apex/session_evidence.cjs 2>/dev/null); do
  [ -f "$R/$f" ] || continue
  case " $MINE " in *" $f "*) cmp -s "$R/$f" "$C/$f" || echo "mine differs: $f"; continue;; esac
  if ! cmp -s "$R/$f" "$C/$f"; then cp "$R/$f" "$C/$f" && echo "updated: $f"; fi
done
