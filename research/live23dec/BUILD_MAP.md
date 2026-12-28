# Build map for the 23 Dec evening build (verified by a read-only pass at 13:30; re-check lines before editing)

## Pool and priority
- Pool file apex/rules/pool.json (conductor.POOL, conductor.py:57), read by active_entries (:189) in Conductor.__init__ (:319). DO NOT edit pool.json: every shadow derives its pool from it.
- Live account built by live_conductor (conductor.py:1866): from summit.FROM it is ManagedSummit(day, order, "conductor", config.SUMMIT_FEATURES). Members from shadow_members (:1575-1579).
- Same-step priority = self.members order; priority_key (:278); _fired (:828); eligible[0] wins (:627).
- New live account: dated config constant; branch in live_conductor; shadow_members branch returning [apex_edge, spot_orb45]; add policy name to whitelist conductor.py:1635-1637; date-gate account_books(day) (:1028) (feeds agree engine_main.py:2338, alignment.py:79, readiness). account_sim.simulate (apex/conductor/account_sim.py:222) also calls shadow_members.

## Gates from signal to entry (conductor.py unless said)
1 _fired :828 · 2 occupied :582 (_takeover :711) · 3 pending :597 · 4 pool empty/blackout :604-609 · 5 _check :639 (delta_block :648 CONDUCTOR_MIN_DELTA 0.52 config.py:205; bench :649; pool-row guards :651-667) · 6 admit → _summit_admit :1723 → regime_admit :1102 (book list :1128-1141, knife veto on apex_edge :1171-1177, same-side Leader :1225, level rejection :1233-1254) then summit.refuse (summit.py:429; rules_for :70) · 7 ManagedSummit._check (summit_policy.py:215-229) entry-model veto · 8 lost_priority :629 · 9 _await_fill :845, _open :872 (truefill.buy may be unaffordable).
- Rule-free account: subclass whose admit returns None, not a ManagedSummit with "entry". TRAP: base Conductor.admit (:822) runs regime_admit when name == "conductor". Delta line needs a _check override.

## Exits
- spot_orb45 config.py:366 (_PB :323 over _SPOT :303): spot_trail 12, lock_pct 18 (:279), lock_trail_pct 10 (:280), prem_hard_stop 10, pb_flatten (15,0).
- apex_edge config.py:434-442: prem_stop 10, prem_tgt 20, max_hold_s 1800, lock off.
- paper.check_exit paper.py:1824 (spot branch :1879-1901); _premium_lock_exit :1194-1219; _hard_stop_gain_trail :940-1062; _premium_book_exit :885.
- "plan: premium" = ManagedSummit._follow (summit_policy.py:246-262), plan_for (:122), chosen at _open (:239).
- Early floor shadow: subclass _own_exit copying the late take (conductor.py:1688-1721): if pos["best_prem"] >= entry*1.10 and visible bid <= entry*1.03 → paper.close_trade. best_prem copied from source each step (:919). Do NOT use be_arm_pct (dead unless gt_arm_pct > 0, paper.py:962).
- ORB on premium plan shadow: subclass _open to set exit_plan="premium" when src == spot_orb45; needs a rig test.

## Shadow account pattern
- config: VARIANTS["conductor_x"] = dict(_G, conductor=True, shadow_policy="x", twin=True, raw_of="c20_9x") (config.py:729); new param keys → VARIANT_KEYS (:1030).
- Built automatically: engine_main.py:1041-1048 → comparison_conductor (conductor.py:1857) → AdaptiveConductor(policy) (ManagedSummit only for trial_*). Journal automatic (conductor.py:491). Nightly list learning.SHADOW_ACCOUNTS (learning.py:80-84).
- Dashboard four-account panel iterates config.SUMMIT_LIVE_BOOKS (engine_main.py:3310; app.js:2262; insight-model.js:360). Shadow roster written engine_main.py:2350-2361.
- "Yesterday's account" twin: extend comparison_conductor to build ManagedSummit(day, order, name, "entry_plan_pressure"); needs summit_turn book (registered only while "pressure" in SUMMIT_FEATURES, config.py:771).
- Rest after own 2nd loss: admit counts cb.trades with src == book and pnl_rs < 0.
- BIGGEST TRAP: summit_readiness.check_accounts (summit_readiness.py:15-38), run at engine start (engine_main.py:1050) and launcher preflight (run_apex.py:820-830), raises unless "conductor" is a ManagedSummit with exactly {entry, plan, pressure} and members == account_books(day); trial accounts too; check_restored (:66). _live_depth and funded ledger apply only to SUMMIT_LIVE_BOOKS names (conductor.py:522, :906).

## Journal gap
- Full exit row: Conductor._follow conductor.py:970-973. Short row: ManagedSummit._record summit_policy.py:264-267 → add rule and fill_entry, fill_exit, fill_in, fill_out, fees_rs, net_rs when true_fill. Same gap: take-over :769, no-underlying exit :809, late take :1718.

## Per-trade path
- None exists. Add in Conductor._step after _follow returns None (:573), throttled 60 s, self._log(ctx, "path", …).

## Tests that pin things
- len(config.VARIANTS) == 161: tests/test_v2_upgrades_26nov.py:19.
- Readiness/four accounts: test_readiness_166.py, test_trading_169.py:240-250, test_summit_live_21dec.py, test_dashboard_contracts_169.py:96-99, test172_accounts.py, test172_held.py, test_summit_policy_20dec.py.
- Rules/pool: test_live_pick_17dec.py, test_summit_16dec.py, test_summit_engine_16dec.py, test_summit_fixes_17dec.py, test_conductor.py, test_noise_brk_2dec.py:50, test_shadow_pools_12dec.py.
- Rig: tests/test_wp2.py:26 Rig; tests/test_newbooks_engine_17dec.py:19-41.
- Parity: research/summit16dec/parity.py:42 compares conductor_summit and conductor_alpha rule lists.

## Decided for tomorrow (owner's remit, 23 Dec)
Live = apex_edge first, spot_orb45 second, nothing else, no refusals. Shadows: (a) today's account unchanged, (b) pair + floor (+10 → +3), (c) pair + ts_c20_9y + noise_brk each resting after own 2nd loss, (d) pair with ORB on the +20 % premium plan. LIVE panel: one total, hold / cheaper / stay away, own hit count; score valued as a sweep, no flicker. Journal gap, per-trade path, daily scorecard. After 15:45: exit study on tick paths of the 185 live trades (data/ticks/*.jsonl.gz) BEFORE fixing exit numbers.
