"""Local laptop policy for the offline campaign only. Never inhibit OS sleep."""
import time
import psutil


class PowerGate:
    def __init__(self, read=psutil.sensors_battery, clock=time.monotonic):
        self.read = read
        self.clock = clock
        self.since = None
        self.high = 0
        self.last = None
        self.reason = ''

    def ready(self):
        now = self.clock()
        try:
            battery = self.read()
        except (OSError, psutil.Error):
            battery = None
        if not battery or battery.power_plugged is not True or not 10 <= battery.percent <= 100:
            self.since = self.high = self.last = None
            self.reason = 'Paused · need confirmed AC and at least 10% battery'
            return False
        pct = battery.percent
        if self.last is None or (self.high is not None and self.high - pct >= 3):
            self.since, self.high = now, pct
        if self.last is not None and pct < self.last and self.reason:
            self.since = now
        self.last = pct
        self.high = max(self.high, pct)
        if now - self.since < 45:
            self.reason = f'Paused · checking stable charge for 45 seconds · {pct}%'
            return False
        self.reason = ''
        return True
