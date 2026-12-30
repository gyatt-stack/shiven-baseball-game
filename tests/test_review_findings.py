"""Review regressions supplied by the game author for build e7b6559 (Claude review)."""

import json
import os
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
import pygame as p

from data import storage
from data.teams import getrankedteams
from engine.rules import Match
from game import Game
from screens import careermode, league
from ui import ballpark


def K(k, u=""):
    return p.event.Event(p.KEYDOWN, key=k, unicode=u, mod=0)


def CLICK(pos):
    return p.event.Event(p.MOUSEBUTTONDOWN, button=1, pos=pos)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        slots = [self.root / f"career_slot_{i}.json" for i in range(1, 4)]
        for target, a, v in (
            (storage, "SAVE", self.root),
            (league, "SAVE", self.root),
            (careermode, "SAVE_DIR", self.root),
            (careermode, "LEGACY_SAVE", self.root / "career.json"),
            (careermode, "SLOT_PATHS", slots),
        ):
            m = patch.object(target, a, v)
            m.start()
            self.addCleanup(m.stop)
        m = patch("game.SAVE", self.root)
        m.start()
        self.addCleanup(m.stop)
        self.slots = slots
        self.g = Game()
        self.g.profile["sound"] = False
        self.c = self.g.screens["careermode"]

    def quick(self, mode="QUICK", **kw):
        t = getrankedteams()
        self.g.gamedata = dict(
            mode=mode, userteam=t[0], cputeam=t[1], innings=3, difficulty=1, **kw
        )
        self.g.start()
        return self.g.screens["quickplay"]

    def match(self):
        t = getrankedteams()
        return Match(t[0], t[1], 9, rng=random.Random(1))


class Controls(Base):
    def test_versus_pitcher_can_see_aim_cursor(self):
        a = self.quick("VERSUS").gameplay
        with patch.object(ballpark, "plate") as plate:
            a.target.update(100, 100)
            a.draw(self.g.screen)
        self.assertEqual(
            tuple(plate.call_args[0][1]), (100, 100), "only the batter cursor is drawn"
        )

    def test_clicking_pitch_button_selects_instead_of_throwing(self):
        q = self.quick()
        a = q.gameplay
        a.m.side = 1
        a.reset()
        q.handleevent(CLICK((1100, 253)))
        self.assertEqual((a.state, a.kind), ("READY", 2))

    def test_mouse_works_in_pause_menu(self):
        q = self.quick()
        q.handleevent(K(p.K_ESCAPE))
        q.handleevent(CLICK((640, 330)))
        self.assertFalse(q.gameplay.paused)

    def test_career_mouse_click_throws_or_swings(self):
        c = self.c
        c.slot_index = 0
        c.career = c.default_career()
        c.career["role"] = "POSITION PLAYER"
        c.start_game()
        c.session.state = "READY"
        c.session.handle(CLICK((640, 446)))
        self.assertNotEqual(c.session.state, "READY")


class Career(Base):
    def two_way(self):
        c = self.c
        c.slot_index = 0
        c.career = c.default_career()
        c.start_game(False)
        return c.session

    def test_user_not_in_outfield_while_pitching(self):
        for seed in range(40):
            with patch(
                "engine.rules.random.Random",
                lambda *a, _r=random.Random, s=seed: _r(s) if not a else _r(*a),
            ):
                s = self.two_way()
            for _ in range(600):
                if s.done:
                    break
                if s.state == "DEFENSE":
                    if s.m.pitcher["name"] == s.name:
                        self.fail(
                            f"seed {seed}: inning {s.m.inning}, user is the pitcher AND the {s.field_pos}"
                        )
                    s.fly.elapsed = s.fly.duration
                    s.update(0.001)
                    s.act()
                    s.seek()
                elif s.state == "STEAL":
                    s.attempt_run(False)
                elif s.batting:
                    s.m.record("GROUND OUT")
                    s.seek()
                else:
                    s.m.record("GROUND OUT")
                    s.throws.add(s.m.inning)
                    s.seek()

    def test_fielding_off_setting_respected(self):
        self.g.profile["fielding"] = False
        states = set()
        s = self.two_way()
        for _ in range(100):
            if s.done:
                break
            states.add(s.state)
            if s.state == "DEFENSE":
                break
            if s.state == "STEAL":
                s.attempt_run(False)
                continue
            s.m.record("GROUND OUT")
            s.throws.add(s.m.inning)
            s.seek()
        self.assertNotIn("DEFENSE", states)

    def test_film_study_does_not_train_arm(self):
        c = self.c
        c.slot_index = 0
        c.career = c.default_career()
        c.stage = "PRACTICE"
        c.practice_selected = 5
        c.handle_practice(K(p.K_RETURN))
        self.assertEqual(c.career["training"]["ARM"], 0)

    def test_corrupt_slot_can_be_deleted_in_game(self):
        self.slots[0].write_text("{broken")
        c = self.c
        c.refresh_slots()
        c.stage = "SLOT_SELECT"
        c.selected = 0
        c.handle_slot_select(K(p.K_d, "d"))
        c.handle_slot_select(K(p.K_y, "y"))
        self.assertFalse(self.slots[0].exists())

    def test_deleted_slot_does_not_resurrect_from_legacy(self):
        c = self.c
        self.slots[0].write_text(json.dumps(c.default_career()))
        (self.root / "career.json").write_text(json.dumps(c.default_career()))
        c.import_legacy_save()
        self.slots[0].unlink()
        c.import_legacy_save()
        self.assertFalse(self.slots[0].exists())

    def test_bad_value_type_is_rejected_not_crashing(self):
        d = self.c.default_career()
        d["energy"] = "full"
        self.slots[0].write_text(json.dumps(d))
        c = self.c
        c.refresh_slots()
        c.load_slot(0) if c.slot_data[0] else None
        if c.slot_data[0]:
            c.stage = "HUB"
            c.draw(self.g.screen)

    def test_original_demo_v3_save_migrates(self):
        old = {
            "save_version": 3,
            "first_name": "Old",
            "career_phase": "DIAMOND1250",
            "diamond_round": 4,
            "season_game": 1,
            "stats": {"games": 3, "innings_pitched": 9.0, "hits": 2, "ab": 6},
        }
        m = self.c.merge_defaults(old)
        self.assertEqual((m["season_game"], m["stats"]["pitch_outs"]), (4, 27))


class Saves(Base):
    def test_backup_survives_a_corrupt_save(self):
        path = self.root / "season.json"
        storage.save(path, {"club": "SEA", "n": 1})
        storage.save(path, {"club": "SEA", "n": 2})
        path.write_text("{truncated")
        storage.save(path, {"club": "SEA", "n": 0})
        json.loads(path.with_suffix(".bak").read_text())

    def test_incomplete_league_save_does_not_crash(self):
        (self.root / "season.json").write_text('{"club": "SEA"}')
        s = self.g.screens["league"]
        s.open("SEASON")
        self.g.draw()


class Exploits(Base):
    def test_quitting_a_season_game_counts(self):
        s = self.g.screens["league"]
        s.mode = "SEASON"
        s.path = self.root / "season.json"
        s.new(getrankedteams()[0])
        s.edit = s.confirm = False
        s.handleevent(K(p.K_RETURN))
        q = self.g.screens["quickplay"]
        q.gameplay.m.runs[1] = 10
        q.handleevent(K(p.K_ESCAPE))
        q.gameplay.choice = len(q.actions()) - 1
        q.handleevent(K(p.K_RETURN))
        self.assertEqual(len(s.state["history"]), 1, "losing game vanished; replay until you win")

    def test_no_reward_for_simming_without_playing(self):
        q = self.quick()
        before = self.g.profile["credits"]
        q.handleevent(K(p.K_ESCAPE))
        q.gameplay.choice = 2
        q.handleevent(K(p.K_RETURN))
        q.update(0.01)
        self.assertEqual(self.g.profile["credits"], before)


class Rules(Base):
    def test_forced_runner_cannot_stay_on_first(self):
        for i in range(50):
            m = self.match()
            m.rng = random.Random(i)
            m.bases = [0, None, None]
            m.record("GROUND OUT")
            if m.last == "GROUND OUT":
                self.assertIsNone(m.bases[0], "batter out, forced runner still on first")
                return

    def test_pitcher_control_matters_in_simulation(self):
        def run(ctl):
            m = self.match()
            for staff in m.staff:
                staff[:] = [dict(x, control=ctl) for x in staff]
            m.sim()
            return m.history

        self.assertNotEqual(run(35), run(99))

    def test_runner_on_third_can_score_on_ground_out(self):
        for i in range(500):
            m = self.match()
            m.rng = random.Random(i)
            m.bases = [None, None, 0]
            m.record("GROUND OUT")
            if m.runs[0]:
                return
        self.fail("0 runs scored in 500 ground outs, runner on 3rd, 0 out")

    def test_runner_on_second_can_tag_on_fly_out(self):
        for i in range(500):
            m = self.match()
            m.rng = random.Random(i)
            m.bases = [None, 0, None]
            m.record("FLY OUT")
            if m.bases[2] == 0:
                return
        self.fail("runner on 2nd never advances")

    def test_challenge_contact_rng_independent_of_pitch_location(self):
        q = self.quick("CHALLENGE", seed=1234, target=0)
        a = q.gameplay
        pairs = []
        for i in range(10):
            a.count = i
            a.reset()
            a.throw()
            first = random.Random(a.seed * 37 + a.count).random()
            pairs.append(abs((a.pitch.x + 62) / 124 - first))
        self.assertGreater(
            max(pairs), 1e-6, "foul roll is the same random number as the pitch's x position"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
