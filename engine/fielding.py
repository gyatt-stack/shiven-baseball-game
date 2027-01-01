"""Play a fair ball through the catch or the race to first."""

import pygame as p

from engine.flight import BattedBall, run_time
from engine.rules import clamp
from ui import ballpark as park
from ui import style as u


class FlyBall:
    def __init__(
        self, position, speed, fielding, rng, difficulty, flight=None, arm=80, runner_speed=80
    ):
        self.position = position
        self.speed = speed
        self.fielding = fielding
        self.actors = {name: p.Vector2(pos) for name, pos in park.SPOTS.items()}
        self.player = self.actors[position]
        if flight is None:
            # Career spot plays are hit to the selected position.
            spray = {"LF": -32, "CF": 0, "RF": 32, "3B": -38, "1B": 38, "SS": -19, "2B": 19}[
                position
            ]
            speed_mph = 82 if position.endswith("F") else 52
            flight = BattedBall(speed_mph, 35, clamp(spray + rng.choice((-8, 8)), -44, 44))
        self.flight = flight
        self.target = park.project(flight, flight.field_time)[0]
        self.duration = (
            clamp(flight.field_time * 0.66, 1.25, 2.55) * (1.12, 1, 0.95, 0.88)[difficulty]
        )
        self.phase = "TRACK"
        self.queued = False
        self.throw_at = None
        self.throw_seconds = flight.throw_time(arm)
        self.runner_seconds = run_time(runner_speed)
        self.outcome = ""
        self.elapsed = 0
        self.dive = 0
        self.attempted = False
        self.radius = 16 + fielding * 0.16
        self.helpers = sorted(
            (k for k in self.actors if k != position and k not in ("P", "C")),
            key=lambda k: self.actors[k].distance_to(self.target),
        )[:2]

    @property
    def progress(self):
        return min(1, self.elapsed / self.duration)

    @property
    def depth(self):
        return clamp((360 - self.target.y) / 235, 0, 1)

    @property
    def runner_time(self):
        return self.progress * self.flight.field_time + max(0, self.elapsed - self.duration)

    def throw_first(self):
        if self.flight.roller and self.phase in ("TRACK", "GLOVE"):
            self.queued = True

    def dive_for_ball(self):
        if self.phase == "GLOVE":
            self.throw_first()
            return
        if self.progress >= 0.6 and not self.attempted:
            self.attempted = True
            self.dive = 0.38

    def update(self, dt, keys):
        """None while the play is live, True for an out and False for a hit."""
        self.elapsed += dt
        if self.phase == "GLOVE":
            if self.queued:
                self.phase = "THROW"
                self.throw_at = self.runner_time
            elif self.runner_time >= self.runner_seconds:
                self.outcome = "LATE THROW"
                return False
            return None
        if self.phase == "THROW":
            arrival = self.throw_at + self.throw_seconds
            if self.runner_time >= min(arrival, self.runner_seconds):
                safe = arrival >= self.runner_seconds
                self.outcome = "SAFE AT FIRST" if safe else "OUT AT FIRST"
                return not safe
            return None
        self.dive = max(0, self.dive - dt)
        walk = p.Vector2(
            keys[p.K_RIGHT] + keys[p.K_d] - keys[p.K_LEFT] - keys[p.K_a],
            keys[p.K_DOWN] + keys[p.K_s] - keys[p.K_UP] - keys[p.K_w],
        )
        rate = 59 + self.speed * 0.52
        if keys[p.K_LSHIFT] or keys[p.K_RSHIFT]:
            rate *= 1.55
        if walk:
            self.player += walk.normalize() * dt * rate
            self.player.x = clamp(self.player.x, 75, 1205)
            self.player.y = clamp(self.player.y, 94, 604)
        for k in self.helpers:
            pos = self.actors[k]
            if pos.distance_to(self.target) > 45:
                pos.move_towards_ip(self.target, dt * 63)
        if self.progress == 1:
            fielded = self.player.distance_to(self.target) < self.radius + (28 if self.dive else 0)
            if fielded and self.flight.roller:
                self.phase = "GLOVE"
                self.player.update(self.target)
                return None
            return fielded
        return None

    def draw(self, surface, runners, club, batting_club=None):
        throw = (
            clamp((self.runner_time - self.throw_at) / self.throw_seconds, 0, 1)
            if self.throw_at is not None
            else None
        )
        moves = [(0, 1, False)]
        forced = self.flight.roller
        for i, runner in enumerate(runners, 1):
            forced = forced and runner is not None
            if runner is not None:
                moves.append((i, i + int(forced), False))
        park.overhead(
            surface,
            park.BASES[0],
            self.target,
            self.progress,
            "GROUND OUT" if self.flight.roller else "FLY OUT",
            runners,
            self.actors,
            self.position,
            club=club,
            batting_club=batting_club,
            flight=self.flight,
            throw=throw,
            moves=moves,
            runner_t=min(1, self.runner_time / self.runner_seconds),
        )
        if self.phase != "TRACK":
            title = "THROW TO FIRST" if throw is None else "PLAY AT FIRST"
            u.panel(surface, (896, 24, 350, 85), u.INK)
            u.text(surface, title, 916, 50, 24, u.GOLD)
            u.meter(surface, 916, 83, 310, self.runner_time, self.runner_seconds, color=u.FIRE)
            park.instructions(
                surface,
                "1 or SPACE   Throw to first" if throw is None else "Throw in flight",
                f"Runner     {max(0, self.runner_seconds - self.runner_time):.2f} s",
            )
        elif self.progress < 1:
            in_range = self.player.distance_to(self.target) < self.radius
            u.panel(surface, (940, 24, 304, 76), u.INK)
            u.text(
                surface,
                self.position + "   /   " + ("IN POSITION" if in_range else "TRACK THE BALL"),
                960,
                49,
                23,
                u.AQUA if in_range else u.GOLD,
            )
            u.meter(surface, 960, 76, 264, self.progress, 1, color=u.AQUA if in_range else u.GOLD)
            park.instructions(
                surface,
                (
                    "WASD   Field grounder    SHIFT   Sprint     1   "
                    + ("Throw queued" if self.queued else "Queue throw to first")
                )
                if self.flight.roller
                else "WASD   Run to gold ring     SHIFT   Sprint     SPACE   Dive late",
                "ESC   Pause",
            )
