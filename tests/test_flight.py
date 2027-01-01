import math
import random
import unittest
from unittest.mock import patch

import pygame as p

from engine.flight import BattedBall, contact
from engine.rules import pci_radius
from tests.test_review_findings import CLICK, Base, K
from ui import ballpark as park


class Physics(unittest.TestCase):
    def test_launch_spray_and_bounce(self):
        fly = BattedBall(94, 27, 18)
        left = BattedBall(94, 27, -18)
        ground = BattedBall(94, -6, 18)
        self.assertEqual(fly.position(0), (0, 0, 3))
        self.assertAlmostEqual(fly.position(fly.hang)[2], 0)
        self.assertGreater(fly.position(fly.hang / 2)[2], 50)
        self.assertGreater(ground.distance(1), ground.distance(ground.hang))
        self.assertLess(ground.field_time, fly.field_time)
        self.assertAlmostEqual(fly.position(1)[0], -left.position(1)[0])
        self.assertEqual(park.project(fly, 0)[0], park.BASES[0])
        self.assertLess(park.project(left, 1)[0].x, 640)

    def test_outcome_depends_on_exit_speed_and_fence(self):
        short = BattedBall(84, 29, 0)
        long = BattedBall(112, 29, 0)
        self.assertEqual(short.result(85, 85, 85, 85), "FLY OUT")
        self.assertEqual(long.result(85, 85, 85, 85), "HOME RUN")
        self.assertGreater(long.distance(long.hang), long.fence)
        self.assertFalse(BattedBall(110, 2, 15).homer)

    def test_pci_and_timing_change_trajectory(self):
        def hit(timing, under):
            return contact(random.Random(99), 0.89, 80, timing, under)

        self.assertLess(hit(-0.09, 0).spray, hit(0.09, 0).spray)
        self.assertLess(hit(0, -40).launch, hit(0, 40).launch)
        self.assertGreater(pci_radius(95, 1), pci_radius(62, 1))
        self.assertGreater(pci_radius(95, 1), pci_radius(95, 3))
        self.assertGreater(pci_radius(95, 1), pci_radius(95, 1, True))

    def test_singles_are_short_and_no_negative_height(self):
        rng = random.Random(4)
        singles = 0
        for _ in range(3000):
            f = contact(rng, rng.random(), rng.randint(35, 99))
            self.assertGreaterEqual(f.position(f.hang * rng.random() * 2)[2], 0)
            self.assertTrue(math.isfinite(f.field_time))
            if f.result(80, 80, 80, 80) == "SINGLE":
                singles += 1
                self.assertLess(f.distance(f.field_time), 282)
        self.assertGreater(singles, 100)


class LiveDefense(Base):
    def field(self, ball):
        q = self.quick()
        a = q.gameplay
        a.m.side = 1
        a.m.lines = [[0], [0]]
        a.reset()
        a.throw()
        with (
            patch("engine.gameplay.computer", return_value=("CONTACT", 0.63)),
            patch("engine.gameplay.contact", return_value=ball),
        ):
            a.resolve()
        self.assertEqual(a.state, "DEFENSE")
        self.assertFalse(a.m.history)
        self.assertEqual(a.fly.target, park.project(ball, ball.field_time)[0])
        return q, a

    def test_grounder_queue_and_reach_first(self):
        q, a = self.field(BattedBall(85, 1, -23))
        q.handleevent(K(p.K_1))
        a.fly.player.update(a.fly.target)
        for _ in range(140):
            q.update(0.05)
            if a.fly.phase == "THROW":
                self.g.draw()
            if a.state == "RESULT":
                break
        self.assertEqual((a.m.last, a.m.outs), ("GROUND OUT", 1))
        self.assertEqual(len(a.m.history), 1)

    def test_late_or_missed_grounder_is_safe(self):
        for caught in (True, False):
            q, a = self.field(BattedBall(86, 1, 23))
            a.fly.player.update(a.fly.target if caught else (260, 520))
            for _ in range(160):
                q.update(0.05)
                if a.state == "RESULT":
                    break
            self.assertEqual((a.m.last, a.m.outs), ("SINGLE", 0))
            self.assertEqual(a.m.bases[0], 0)

    def test_airborne_ball_can_be_caught_or_missed(self):
        for caught in (True, False):
            q, a = self.field(BattedBall(74, 36, 25))
            a.fly.player.update(a.fly.target if caught else (260, 520))
            for _ in range(80):
                q.update(0.05)
                if a.state == "RESULT":
                    break
            self.assertEqual(a.m.last, "FLY OUT" if caught else "SINGLE")

    def test_hidden_panel_click_advances_result(self):
        q = self.quick()
        a = q.gameplay
        a.m.side = 1
        a.reset()
        a.state = "RESULT"
        q.handleevent(CLICK((1100, 253)))
        self.assertEqual(a.state, "READY")
        self.assertEqual(a.kind, 0)

    def test_all_poses_reflect_number_and_team(self):
        for frame in range(3):
            sprites = [
                park.uniform_batter(frame, False, n, (12, 21, 53), color)
                for n, color in [(4, (232, 45, 65)), (18, (232, 45, 65)), (18, (35, 180, 206))]
            ]
            self.assertEqual(len({p.image.tobytes(s, "RGBA") for s in sprites}), 3)
