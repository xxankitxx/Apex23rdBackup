"""Read-only prose from the account's actual published decision, never a second strategy."""
import math


def summit_commentary(out, position, ctx, conductor):
    """Describe only the live paper lead. The separate directional panel has no authority."""
    out["summit"] = True
    h, mode = out.get("hold") or {}, out.get("mode")
    if mode in ("OFF", "PAUSED", "STOOD_DOWN", "PENDING") or h.get("stale"):
        out["commentary"] = " ".join(out.get("lines") or [])
        if mode == "PENDING":
            out["commentary"] += " The next eligible print must confirm the fill. The account is still flat."
        return
    if position:
        policy = {"premium": "the premium exit plan", "structure": "the expiry structure exit plan"}.get(
            position.get("exit_plan"), "the source book’s exit rules")
        parts = [f"Summit is managing this trade under {policy}."]
        if h.get("exit_pending") or h.get("exit_requested") or mode == "EXITING":
            parts.append("An exit is pending. The closing price is still unknown.")
        elif position.get("pressure_at") is not None:
            parts.append("Opposing pressure triggered an exit check. It needs a new quote with enough bid depth for the full position within five seconds.")
        else:
            parts.append("A new opposing reversal can also trigger an early exit if the bid is below the entry ask and at least two of Bank Nifty, Fin Nifty and the heavyweight basket move against the trade.")
        if h.get("earned_floor_pct") is not None:
            parts.append(f"The active floor is {h['earned_floor_pct']:+.1f}%. The fill can be worse.")
        out["lines"] = [s for s in out.get("lines", []) if not s.startswith(
            ("Directive:", "Target probabilities", "My floor is above", "Nothing says sell", "I sell at the first"))]
    else:
        parts = []
        if mode == "WAITING" and "Waiting for an eligible" in out.get("headline", ""):
            out["headline"] = "No eligible entry yet. Summit is monitoring the source books."
        peer = ctx.get("summit_peers") or {}
        moves = [f"{name} {peer[k]*100:+.2f}%" for k,name in
                 (("bank","Bank Nifty"),("fin","Fin Nifty"),("basket","heavyweights"))
                 if peer.get(k) is not None and (k!="basket" or (peer.get("coverage") or 0)>=.70)]
        if moves:
            parts.append("One-minute moves show " + ", ".join(moves) + ".")
        if len(moves)<2:
            parts.append("Fewer than two fresh peer readings are available. The original Summit rules can still take a trade.")
        else:
            parts.append("The lead checks eligible triggers for a weak premium response or an opposing reversal, adverse moves in at least two peers and weak historical paths. All three are needed to reject the entry.")
        parts.append("Without enough option history or full-size quotes, the original entry decision stands.")
        recent = list(getattr(conductor, "refused", ()) or ())
        if recent:
            r = recent[-1]
            parts.append(f"The last skipped signal came from {r.get('book')} at {r.get('time')} because {r.get('why')}.")
        out["lines"] = [s for s in out.get("lines", []) if s != "flat: no eligible trigger"]
    out["commentary"] = " ".join(parts)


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
