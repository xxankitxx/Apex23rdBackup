#!/bin/sh
# one piece after the other, never two at a time
cd "$(dirname "$0")"
for x in "apex 09:28:40 09:34:40 3" "apex 09:34:40 09:40:40 3" "apex 09:40:40 09:46:20 3" "orb 09:59:50 10:06:00 4" "orb 10:10:00 10:16:00 4" "orb 10:20:00 10:27:30 4" "ce 11:52:00 11:58:00 4" "ce 12:02:00 12:08:00 4" "ce 12:10:00 12:16:50 4"; do node every.mjs $x 2>&1; done
