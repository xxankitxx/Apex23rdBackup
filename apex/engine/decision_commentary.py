"""Read-only prose from the account's actual published decision, never a second strategy."""
import math


def paragraph(v, account_reason=None):
    mode = v.get('mode', 'OFF')
    h, tr = v.get('hold') or {}, v.get('trigger') or {}
    if mode in ('OFF', 'PAUSED') or h.get('stale') or tr.get('no_forward'):
        return ('The current action cannot be assessed from a fully current account and price feed. '
                + str(v.get('headline') or 'The account is unavailable.') + ' '
                + ' '.join(v.get('lines') or []) + ' '
                'Any displayed levels must be read with their data-age warning. A pending exit is an intention, '
                'not a confirmed fill. The Forecast Lab is display-only and cannot authorize an entry or exit.')
    parts = [str(v.get('headline') or 'Waiting for an account decision.')]
    if h:
        src = h.get('src') or v.get('lead') or 'the owning book'
        parts.append(f'The account is following {src}; that book owns the entry and the active exit rules.')
        held = h.get('held_s')
        if isinstance(held, (int, float)) and math.isfinite(held):
            parts.append(f'This position has been held for {held / 60:.1f} minutes.')
        earned = h.get('earned_floor_pct')
        if isinstance(earned, (int, float)) and math.isfinite(earned):
            parts.append(f'The earned exit threshold is {earned:+.1f} %. It will not be lowered during this position; the eventual fill may be below it.')
        stall = h.get('stall_s')
        if isinstance(stall, (int, float)) and math.isfinite(stall) and stall > 0:
            parts.append(f'Stall timer: {int(stall)} s elapsed since peak.')
        if h.get('exit_pending') or h.get('exit_requested'):
            parts.append('An exit condition has fired and a sale order is pending execution fill.')
        parts.extend(v.get('lines') or [])
        if h.get('nearest'):
            parts.append(f'The nearest displayed exit condition is {h["nearest"]}; distance alone does not mean it has fired.')
        parts.append('Time in the trade is not, by itself, a new exit instruction. A modest gain is not secured '
                     'unless an active exit rule protects it and the sale actually fills.')
    elif mode == 'PENDING':
        parts.extend(v.get('lines') or [])
        parts.append('The trigger has been accepted but the position is not yet confirmed. The next action is to '
                     'wait for the eligible fill; a lapse, blackout, kill switch or rejected order can leave the account flat.')
    else:
        parts.extend(v.get('lines') or [])
        vetoes = [str(b.get('veto')) for b in v.get('books', []) if b.get('veto')]
        if vetoes:
            parts.append('Current book-specific objections: ' + '; '.join(dict.fromkeys(vetoes)) + '.')
        if account_reason:
            parts.append('Account status: ' + str(account_reason).rstrip('.') + '.')
        parts.append('The trigger and book-readiness indicators show which conditions are still missing. '
                     'A market move without an eligible pool trigger does not become an order, and a ready setup '
                     'still needs a valid contract and an eligible fill.')
    parts.append('The Forecast Lab describes a separate market view; the live Conductor does not read it. '
                 'Heavyweight, sister-index and Greek observations are not additional entry permissions unless '
                 'the owning book or its admitted rule explicitly uses them. No probability of profit is implied by this commentary.')
    return ' '.join(p.strip() for p in parts if p and p.strip())
