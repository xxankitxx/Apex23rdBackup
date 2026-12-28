# Agent 196 Evidence Dossier — Standalone `S/R extremes` Paper Book

- **Cluster**: `10_standalone_retired_and_crosscut`
- **Code paths**: `apex/static/sr-paper.js`, `apex/static/sr-history.js`, `apex/static/sr-paper-view.js`, `apex/session_evidence.cjs`, `apex/evidence_recorder.py`
- **Key docs to inspect**: `docs/220_LIVE_WATCH_AND_SR_28DEC.md` §2–§3, `docs/221_AUDIT_OF_DOCS_215_TO_220_AND_MENDS_28DEC.md` §1, §3 (#12–#20), §4 (#1–#4)
- **Live status**: ZERO live trading days completed yet (29 Dec is its first real session). Completely isolated inside observer; no live order route.
- **Known facts from Docs 220 & 221**:
  - Normalized S/R score can reach +68 / −62 on <2% coverage (+0.190 / −0.116 of 15 pts).
  - Doc 220's 10 ranks were ALL start-up readings (within 80s of observer start, 1–19% coverage). Doc 221 mended: <20% coverage is no longer ranked; nothing arms until 5 scores stand on a side.
  - Open owner decisions (Doc 221 §4): one burst can fill multiple rank slots (needs spacing rule, e.g. 1 slot/min); unclosed position excluded from day balance; one corrupted journal line disables the book for the day; currently borrows Pullback's stop/target/holding time (-10% stop, +20% target, half-giveback after +10%, 1,800s hold).
  - Uses 15s confirmation (distinct futures print + bid clearing initial ask), 5s pending deadline, whole-lot all-in ₹1,00,000, 5 ask levels, 09:25 start, 14:45 expiry entry end, 15:00 rank freeze.
- **Task**: Audit the full `sr-paper.js` + `sr-history.js` mechanics for structural bugs, adverse selection, thin-coverage distortions, burst capture, exit-rule mismatch, and design an ironclad prospective evaluation rubric before any money or champion weight is ever considered.
