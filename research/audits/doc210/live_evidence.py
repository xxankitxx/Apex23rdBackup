"""Causal Doc 210 samples from the live engine's irregular observation clock."""

from dataclasses import dataclass

from .observations import Evidence, SECOND, WINDOW, _Frame, _fresh, _index


TOLERANCE_NS = SECOND // 4


@dataclass(frozen=True, slots=True)
class _Sample:
    frame: _Frame
    at: int
    future: float | None
    registered: dict

    def quote(self, i, target):
        # A quote must already exist at the observed step and still be fresh
        # at the requested time. Never search back past a bad quote.
        pair = self.frame.quote(i, target)
        if pair and self.registered.get(i, 0) <= int(self.frame.receipts[i]) <= self.at:
            return pair
        return None


class LiveEvidence(Evidence):
    """Keep the current trigger exact. Only the two lookbacks allow jitter."""

    _retention = WINDOW + TOLERANCE_NS

    def __init__(self):
        super().__init__()
        self._registered = {}

    def _append_only(self, engine):
        day, version, fid = self.identity
        keys = engine.key
        # Registry.add assigns len(items). Any missing, aliased, shifted or
        # recycled row means we cannot establish continuity across the change.
        return (engine.day == day and engine.reg_version > version
                and fid is not None and fid == engine.fut_id == self.keys.get("NIFTY|FUT")
                and len(keys) > len(self.keys)
                and all(keys.get(k) == i and _index(i, len(self.keys)) for k, i in self.keys.items())
                and all(_index(i, len(keys)) for i in keys.values())
                and len(set(keys.values())) == len(keys))

    def observe(self, engine, ctx):
        identity = engine.day, engine.reg_version, engine.fut_id
        if self.identity is not None and (self.identity != identity or self.keys != engine.key):
            if self._append_only(engine):
                # The full quote table includes unused slots even before a
                # contract is added. Ignore earlier frames and stale bytes in
                # those slots until a post-registration receipt is available.
                now = self._observed_at(ctx)
                self._registered.update((i, now) for k, i in engine.key.items() if k not in self.keys)
                self.identity, self.keys = identity, dict(engine.key)
            else:
                self.identity = None
                self._registered.clear()
        # Keep the base gap, blackout, missing-snapshot and backwards-clock guards.
        super().observe(engine, ctx)

    def _observed_at(self, ctx):
        self._now_s = ctx["now_s"]
        if ctx.get("now_ns") is not None:
            return int(ctx["now_ns"])
        # Avoid rounding to a millisecond, or losing low bits by multiplying
        # a full epoch timestamp by 1e9 in floating point.
        whole = int(self._now_s)
        return whole * SECOND + round((self._now_s - whole) * SECOND)

    def _current(self, now_s):
        return self.latest is not None and self._now_s == now_s

    def _samples(self, times):
        # Walk the bounded history once per proposal, newest first. Never
        # use a later frame even when it is closer to the requested time.
        steps = reversed(self.frames)
        at = next(steps, None)
        samples, offsets = [], []
        for target in reversed(times):
            while at is not None and at > target:
                at = next(steps, None)
            limit = 0 if target == self.latest else TOLERANCE_NS
            if at is None or target - at > limit:
                samples.append(None)
                offsets.append(None)
                continue
            frame = self.frames[at]
            future = frame.future
            # Evidence already checked the raw future at the observed step.
            # A receipt can age past five seconds between that step and target.
            if future is not None and not _fresh(frame.receipts[self.keys["NIFTY|FUT"]], target):
                future = None
            samples.append(_Sample(frame, at, future, self._registered))
            offsets.append(target - at)
        return samples[::-1], {"sample_lag_ns": tuple(reversed(offsets))}
