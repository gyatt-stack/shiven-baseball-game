"""Timed fly-ball chances shared by the live defense and a locked career."""

import pygame as p

from engine.rules import clamp
from ui import ballpark as park
from ui import style as u


class FlyBall:
    def __init__(self, position, speed, fielding, rng, difficulty):
        self.position = position
        self.speed = speed
        self.fielding = fielding
        self.actors = {name: p.Vector2(pos) for name, pos in park.SPOTS.items()}
        self.player = self.actors[position]
        self.target = self.player + p.Vector2(
            rng.choice((-1, 1)) * rng.randint(65, 121), rng.randint(-42, 63)
        )
        self.duration = (2.35, 2.05, 1.85, 1.68)[difficulty]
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

    def dive_for_ball(self):
        if self.progress >= 0.6 and not self.attempted:
            self.attempted = True
            self.dive = 0.38

    def update(self, dt, keys):
        """None while airborne, then whether this catch was made."""
        self.elapsed += dt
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
            self.player.x = clamp(self.player.x, 130, 1150)
            self.player.y = clamp(self.player.y, 94, 604)
        for k in self.helpers:
            pos = self.actors[k]
            if pos.distance_to(self.target) > 45:
                pos.move_towards_ip(self.target, dt * 63)
        if self.progress == 1:
            return self.player.distance_to(self.target) < self.radius + (28 if self.dive else 0)
        return None

    def draw(self, surface, runners, club):
        park.overhead(
            surface,
            park.BASES[0],
            self.target,
            self.progress,
            "FLY OUT",
            runners,
            self.actors,
            self.position,
            club=club,
        )
        if self.progress < 1:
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
                "WASD   Run to gold ring     SHIFT   Sprint     SPACE   Dive late",
                "ESC   Pause",
            )
