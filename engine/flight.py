"""Fair contact in feet and seconds. No renderer or outcome table needed."""

import math
from dataclasses import dataclass
from functools import cached_property

from engine.rules import clamp

G = 32.17
DRAG = 0.21
MPH = 5280 / 3600
# Positions in feet relative to home plate. Positive x runs toward first.
ALIGNMENT = {
    "1B": (62, 78),
    "2B": (39, 113),
    "SS": (-39, 113),
    "3B": (-62, 78),
    "LF": (-137, 212),
    "CF": (0, 287),
    "RF": (137, 212),
}
FIRST = (90 / math.sqrt(2),) * 2


@dataclass(frozen=True)
class BattedBall:
    speed: float
    launch: float
    spray: float

    @cached_property
    def horizontal(self):
        return self.speed * MPH * math.cos(math.radians(self.launch))

    @cached_property
    def vertical(self):
        return self.speed * MPH * math.sin(math.radians(self.launch))

    @cached_property
    def hang(self):
        # Strike at belt height. Solve 3 + v*t - g*t²/2 = 0.
        v = self.vertical
        return (v + math.sqrt(v * v + 6 * G)) / G

    def distance(self, t):
        t = max(0, t)
        air = min(self.hang, t)
        x = self.horizontal * (-math.expm1(-DRAG * air)) / DRAG
        # Skip off turf, then lose speed rapidly on grass. Steep drives die sooner.
        roll = self.horizontal * math.exp(-DRAG * air) * clamp(0.7 - self.launch / 60, 0.06, 0.68)
        return x + roll * (-math.expm1(-0.41 * (t - air))) / 0.41

    def position(self, t):
        t = max(0, t)
        r = self.distance(t)
        theta = math.radians(self.spray)
        z = max(0, 3 + self.vertical * t - G * t * t / 2)
        if t > self.hang:
            dt = t - self.hang
            z = abs(math.sin(9 * dt)) * 1.6 * math.exp(-2 * dt)
        return r * math.sin(theta), r * math.cos(theta), z

    @cached_property
    def fence(self):
        return 402 - 74 * (self.spray / 45) ** 2

    @cached_property
    def homer(self):
        if self.distance(self.hang) <= self.fence:
            return False
        t = -math.log1p(-self.fence * DRAG / self.horizontal) / DRAG
        return self.position(t)[2] > 8

    @cached_property
    def roller(self):
        return self.launch < 9 or self.distance(self.hang) < 55 and self.launch < 24

    @cached_property
    def field_time(self):
        if self.roller:
            # Time at the infield dirt, or at rest for a dribbler.
            limit = 106 - 12 * abs(self.spray) / 45
            low, high = 0.0, 2.45
            for _ in range(15):
                mid = (low + high) / 2
                if self.distance(mid) < limit:
                    low = mid
                else:
                    high = mid
            return high
        if not self.homer and self.distance(self.hang) > self.fence:
            return -math.log1p(-self.fence * DRAG / self.horizontal) / DRAG
        return self.hang

    def fielder(self):
        target = self.position(self.field_time)[:2]
        pool = ("1B", "2B", "SS", "3B") if self.roller else ALIGNMENT
        return min(pool, key=lambda k: math.dist(ALIGNMENT[k], target))

    def throw_time(self, arm):
        return 0.38 + math.dist(self.position(self.field_time)[:2], FIRST) / (
            (56 + arm * 0.34) * MPH
        )

    def result(self, fielding, speed, arm, runner_speed):
        """Automatic fielders have a reaction delay, running speed and glove reach."""
        if self.homer:
            return "HOME RUN"
        t = self.field_time
        depth = self.distance(t)
        gap = math.dist(self.position(t)[:2], ALIGNMENT[self.fielder()])
        reach = 4 + fielding * 0.055 + max(0, t - 0.36) * (12 + speed * 0.146)
        if self.roller:
            if gap <= reach and t + self.throw_time(arm) < run_time(runner_speed):
                return "GROUND OUT"
            return "SINGLE"
        if depth < self.fence - 0.1 and gap <= reach:
            return "LINE OUT" if self.launch < 18 else "FLY OUT"
        return extra_bases(depth, gap, runner_speed)


def extra_bases(depth, gap, speed):
    if depth > 322 and speed >= 90 and gap > 100:
        return "TRIPLE"
    if depth >= 282 or depth > 224 and gap > 76:
        return "DOUBLE"
    return "SINGLE"


def run_time(speed):
    return 5.05 - speed * 0.012


def contact(rng, quality, power, timing=None, under=0, left=False, strong=False, derby=False):
    """Positive 'under' means the PCI center was below the ball."""
    spray = (
        rng.gauss(0, 24) if timing is None else rng.gauss(timing * 180 * (-1 if left else 1), 17)
    )
    speed = clamp(48 + quality * 57 + (power - 80) * 0.31 + 5 * strong + rng.gauss(0, 4), 42, 116)
    launch = rng.gauss(12 + quality * 6 + under * 0.44 + 5 * strong, 17 if timing is None else 9)
    if derby:
        launch = 27 + under * 0.28 + rng.gauss(0, 3)
        speed = clamp(63 + 53 * quality + (power - 80) * 0.21, 48, 118)
    return BattedBall(speed, clamp(launch, -16, 66), clamp(spray, -44.8, 44.8))
