"""Round 2 tests for 7b2ab7b. Each asserts the DESIRED behavior, so FAIL/ERROR = problem reproduced.
Copy into tests/ and run: python -m unittest tests.test_round2 -v
test_interrupted_leading_game_is_not_a_forfeit encodes a design preference, not a certain bug."""

import json
import random
import unittest
from unittest.mock import patch

import pygame as p

from data.teams import getrankedteams
from engine.manager import Manager
from engine.rules import HITS, Match
from tests.test_review_findings import Base, K
from ui import ballpark


def sim_to_final(q):
    q.handleevent(K(p.K_ESCAPE))
    q.gameplay.choice = 2
    q.handleevent(K(p.K_RETURN))
    q.update(0.01)


class Exploits(Base):
    def test_one_pitch_then_sim_earns_nothing(self):
        q = self.quick()
        a = q.gameplay
        before = self.g.profile["credits"]
        a.throw()
        for _ in range(600):
            q.update(1 / 60)
            if a.state == "RESULT":
                break
        sim_to_final(q)
        self.assertEqual(self.g.profile["credits"], before)

    def test_one_manager_click_then_sim_earns_nothing(self):
        q = self.quick("MANAGER")
        before = self.g.profile["credits"]
        q.handleevent(K(p.K_RETURN))
        sim_to_final(q)
        self.assertEqual(self.g.profile["credits"], before)


class Career(Base):
    def career(self, **kw):
        c = self.c
        c.slot_index = 0
        c.career = c.default_career()
        c.career.update(kw)
        c.stage = "HUB"
        return c

    def test_high_school_opponent_is_not_a_pro_roster(self):
        c = self.career()
        c.start_game(False)
        s = c.session
        from data.players import gethitters

        pro = {h["name"] for t in getrankedteams() for h in gethitters(t["abbr"])}
        self.assertFalse(
            pro & {h["name"] for h in s.m.lineups[1]},
            f"{s.m.teams[1]['fullname']} fields big-league names",
        )

    def test_high_school_team_name_is_consistent(self):
        c = self.career()
        c.start_game(False)
        t = c.session.m.teams[1]
        self.assertIn(t["name"], t["fullname"])

    def test_unknown_phase_is_rejected_not_crashing(self):
        d = self.c.default_career()
        d["career_phase"] = "BOGUS"
        self.slots[0].write_text(json.dumps(d))
        c = self.c
        c.refresh_slots()
        if c.slot_data[0]:
            c.load_slot(0)
            c.stage = "HUB"
            c.draw(self.g.screen)

    def test_bad_nested_training_value_is_rejected(self):
        d = self.c.default_career()
        d["training"]["CON"] = "lots"
        self.slots[0].write_text(json.dumps(d))
        c = self.c
        c.refresh_slots()
        if c.slot_data[0]:
            c.load_slot(0)
            c.stage = "HUB"
            c.draw(self.g.screen)

    def test_pro_save_round_trips(self):  # control
        for phase in ("A", "AA", "AAA", "MAJORS", "POSTSEASON", "OFFSEASON"):
            c = self.career(
                career_phase=phase,
                career_stage=phase,
                club="SEA",
                team="Seattle Sea Dragons",
                draft_pick=5,
                draft_round=1,
            )
            c.save()
            self.assertIsNotNone(c.slot_data[0], phase)


class Saves(Base):
    def test_locked_file_does_not_crash_save(self):
        with patch("data.storage.os.replace", side_effect=PermissionError("locked")):
            self.g.save()


class League(Base):
    def start(self, mode="SEASON"):
        s = self.g.screens["league"]
        s.open(mode)
        s.new(getrankedteams()[0])
        s.edit = s.confirm = False
        s.handleevent(K(p.K_RETURN))
        return s, self.g.screens["quickplay"]

    def test_interrupted_leading_game_is_not_a_forfeit(self):
        s, q = self.start()
        a = q.gameplay
        a.m.runs[0] = 10
        a.throw()
        q.update(0.02)
        s.open("SEASON")  # process died, player relaunches
        self.assertEqual(s.state["wins"]["SEA"], 1, s.state["history"])


class Graphics(Base):
    def test_batter_and_pitcher_wear_team_colors(self):
        self.quick()
        frames = []
        for club in (1, 7):
            ballpark.plate(
                self.g.screen,
                p.Vector2(0, 0),
                batting_club=getrankedteams()[club],
                club=getrankedteams()[club],
            )
            frames.append(
                (
                    p.image.tobytes(self.g.screen.subsurface((300, 300, 120, 200)), "RGB"),
                    p.image.tobytes(self.g.screen.subsurface((610, 235, 60, 110)), "RGB"),
                )
            )
        self.assertNotEqual(frames[0][0], frames[1][0], "batter uniform identical for two clubs")
        self.assertNotEqual(frames[0][1], frames[1][1], "pitcher uniform identical for two clubs")

    def test_catcher_is_drawn_at_the_plate(self):
        with patch.object(ballpark, "figure") as fig:
            ballpark.plate(self.g.screen, p.Vector2(0, 0))
        self.assertIn(3, [c.args[1] for c in fig.call_args_list])


class Manage(unittest.TestCase):
    def rates(self, plan, n=30000):
        T = getrankedteams()
        c = {}
        for i in range(n):
            m = Match(T[i % 30], T[(i * 7 + 3) % 30], 9, rng=random.Random(i))
            g = Manager.__new__(Manager)
            g.m = m
            g.plan = plan
            g.play_batter()
            c[m.last] = c.get(m.last, 0) + 1
        ab = n - c.get("WALK", 0) - c.get("SAC FLY", 0)
        h = sum(c.get(k, 0) for k in HITS)
        return (
            h / ab,
            (h + c.get("WALK", 0)) / n,
            sum(c.get(k, 0) * v for k, v in HITS.items()) / ab,
        )

    def test_power_plan_does_not_dominate_swing_away(self):
        swing, power = self.rates(0), self.rates(2)
        self.assertFalse(all(b > a for a, b in zip(swing, power)), f"swing {swing} power {power}")


if __name__ == "__main__":
    unittest.main()
