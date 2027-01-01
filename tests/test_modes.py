"""Exercise real pygame screens using disposable saves and SDL's dummy drivers."""

import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pygame as p

from data import storage
from game import Game
from screens import careermode, league
from ui import style

ENTER, SPACE, DOWN, RIGHT, ESC = p.K_RETURN, p.K_SPACE, p.K_DOWN, p.K_RIGHT, p.K_ESCAPE


class Screens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = patch.dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(p.quit)
        cls.addClassCleanup(style.font.cache_clear)

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        slots = [self.root / f"career_slot_{i}.json" for i in range(1, 4)]
        for target in (storage, league, careermode, "game"):
            self.start_patch(target, "SAVE", self.root)
        self.start_patch(careermode, "SAVE_DIR", self.root)
        self.start_patch(careermode, "LEGACY_SAVE", self.root / "career.json")
        self.start_patch(careermode, "SLOT_PATHS", slots)
        self.g = Game()
        self.g.profile["sound"] = False

    def start_patch(self, target, attr, value):
        if isinstance(target, str):
            mock = patch(target + "." + attr, value)
        else:
            mock = patch.object(target, attr, value)
        mock.start()
        self.addCleanup(mock.stop)

    def press(self, *keys):
        for k in keys:
            self.g.currentscreen.handleevent(p.event.Event(p.KEYDOWN, key=k, unicode=""))
            self.g.update(0.016)

    def screen(self, name):
        self.assertEqual(self.g.currentscreenname, name)
        self.g.draw()

    def test_quick_play_pitch_pause_replay_bullpen_final(self):
        g = self.g
        self.screen("mainmenu")
        self.press(ENTER, RIGHT, p.K_TAB, p.K_r)
        self.screen("teamselect")
        self.assertNotEqual(*g.currentscreen.ids)
        self.press(ENTER, RIGHT)
        self.screen("difficulty")
        self.press(ENTER, SPACE)
        self.screen("quickplay")
        a = g.currentscreen.gameplay
        a.m.rng.seed(50)
        for _ in range(30):
            g.update(0.016)
        self.assertEqual(a.state, "PITCH")
        self.press(ESC)
        t = a.clock
        for _ in range(20):
            g.update(0.016)
        self.assertEqual(a.clock, t)
        self.press(ESC)
        a.aim.update(a.pitch.x, a.pitch.y)
        a.clock = a.pitch.seconds - 0.085
        self.press(SPACE)
        for _ in range(6):
            g.update(0.016)
        self.assertEqual(a.state, "FIELD")
        self.screen("quickplay")
        self.press(SPACE, p.K_r)
        self.assertEqual(a.state, "REPLAY")
        self.press(SPACE, SPACE, ESC, DOWN, ENTER)
        self.assertEqual(a.m.side, 1)
        self.press(ESC, DOWN, DOWN, DOWN, ENTER)
        self.assertEqual(a.m.pitcher_index[0], 1)
        self.press(p.K_3, SPACE)
        self.assertEqual(a.pitch.name, "CHANGEUP")
        with patch("engine.gameplay.computer", return_value=("FLY OUT", 0.5)):
            for _ in range(45):
                g.update(0.05)
        self.assertEqual(a.state, "DEFENSE")
        self.screen("quickplay")
        a.fly.player.update(a.fly.target)
        for _ in range(50):
            g.update(0.05)
        self.assertEqual(a.m.outs, 1)
        self.press(p.K_m, ENTER)
        self.screen("boxscore")
        self.assertTrue(a.m.done)
        # Both Sim Half and Sim to Final disqualify profile stats.
        self.assertEqual(sum(g.profile["record"]), 0)
        self.assertEqual(a.reward, 0)
        self.press(p.K_TAB)
        self.screen("boxscore")
        self.press(p.K_r)
        self.assertEqual(g.currentscreen.gameplay.m.runs, [0, 0])

    def test_all_roles_through_live_moments_and_reload(self):
        g = self.g
        c = g.screens["careermode"]
        for slot, (bats, starts) in enumerate([(True, False), (False, True), (True, True)]):
            g.changescreen("careermode")
            c.begin_new_career(slot)
            self.press(DOWN, DOWN, DOWN)
            for _ in range((slot + 1) % 3):
                self.press(RIGHT)
            self.press(DOWN, DOWN, DOWN, ENTER, ENTER, ENTER)
            if starts:
                self.press(ENTER)
            self.assertEqual(c.stage, "GAME")
            a = c.session
            self.assertEqual((a.bats, a.starts), (bats, starts))
            a.m.rng.seed(21)
            seen = set()
            for _ in range(12000):
                if c.stage != "GAME":
                    break
                if a.state not in seen:
                    self.screen("careermode")
                    seen.add(a.state)
                if a.state == "DEFENSE":
                    a.fly.player.update(a.fly.target)
                elif a.state == "STEAL":
                    self.press(p.K_s)
                elif a.state in ("FIELD_RESULT", "FIELD", "RESULT", "READY"):
                    self.press(ENTER)
                elif (
                    a.state == "PITCH"
                    and a.attack
                    and not a.motion
                    and a.clock >= a.pitch.seconds - 0.11
                ):
                    a.aim.update(a.pitch.x, a.pitch.y)
                    self.press(SPACE)
                g.update(0.05)
            self.assertEqual(c.stage, "POSTGAME")
            self.screen("careermode")
            self.assertEqual(c.career["stats"]["games"], 1)
            self.assertEqual(c.career["stats"]["pitching_appearances"], int(starts))
            self.assertEqual(c.career["stats"]["ab"] > 0, bats)
            self.assertEqual(c.career["stats"]["catches"], len(a.fielded))
            if bats and not starts:
                self.assertEqual(len(a.fielded), 2)
            if not bats:
                self.assertFalse(a.fielded)
            self.press(ENTER, ESC)
        saved = Game().screens["careermode"].slot_data
        for d in saved:
            self.assertEqual(d["season_game"], 2)
        self.assertEqual(len({d["role"] for d in saved}), 3)

    def test_legacy_import_draft_and_reload_without_replacing_bad_json(self):
        source = self.root / "career.json"
        legacy = {
            "first_name": "Test",
            "season_game": 16,
            "intro_seen": True,
            "tokens": 8,
            "xp": 830,
            "stats": {"games": 15, "hits": 16, "innings_pitched": 4.2},
        }
        source.write_text(json.dumps(legacy))
        bad = self.root / "career_slot_2.json"
        bad.write_text("{")
        self.g = Game()
        self.press(RIGHT, ENTER, ENTER)
        c = self.g.currentscreen
        self.assertEqual(c.career["career_phase"], "DECISION")
        self.assertEqual(c.career["stats"]["pitch_outs"], 14)
        self.assertEqual(c.bad_slots, {1})
        self.press(ENTER, ENTER)
        self.assertEqual(c.career["career_phase"], "A")
        self.press(ENTER, ENTER, ESC, DOWN, ENTER)
        self.assertEqual(c.stage, "POSTGAME")
        c2 = Game().screens["careermode"]
        c2.load_slot(0)
        self.assertEqual(c2.career, c.career)
        self.assertEqual(c2.career["stats"]["games"], 16)
        self.assertEqual(json.loads(source.read_text()), legacy)
        self.assertEqual(bad.read_text(), "{")
        self.assertTrue((self.root / "career_slot_1.bak").exists())

    def test_abandon_discards_stats_and_training_is_once_per_game(self):
        self.press(RIGHT, ENTER, ENTER, *([DOWN] * 6), ENTER, ENTER, DOWN, ENTER, ENTER)
        c = self.g.currentscreen
        xp = c.career["xp"]
        self.assertEqual(c.ratings["CON"], 79)
        self.press(ENTER, ESC, p.K_UP, ENTER, ENTER)
        self.assertEqual(c.stage, "GAME")
        self.press(ESC, DOWN, DOWN, ENTER)
        self.assertEqual(c.stage, "HUB")
        self.assertEqual(c.career["xp"], xp)
        self.assertEqual(c.career["stats"]["games"], 0)
        self.press(ESC, p.K_d, ENTER, p.K_n)
        self.assertIsNotNone(c.slot_data[0])

    def test_manager_bench_game_and_independent_league_saves(self):
        g = self.g
        league_screen = g.screens["league"]
        league_screen.open("MANAGER")
        self.press(ENTER, p.K_l, p.K_b)
        self.screen("league")
        self.press(ENTER, ESC, ENTER)
        self.screen("quickplay")
        a = g.currentscreen.gameplay
        self.assertEqual(a.m.hitter["name"], league_screen.roster()[9]["name"])
        self.press(DOWN, ENTER)
        self.assertEqual(len(a.m.history), 1)
        self.press(ESC, DOWN, ENTER)
        self.assertEqual(a.m.side, 1)
        self.press(DOWN, DOWN, DOWN, ENTER)
        self.assertEqual(a.m.pitcher_index[0], 1)
        self.press(p.K_m, ENTER, ENTER)
        self.screen("league")
        self.assertEqual(league_screen.state["day"], 1)
        league_screen.open("SEASON")
        self.press(ENTER, p.K_w)
        self.assertEqual(league_screen.state["day"], 7)
        league_screen.open("CUP")
        self.press(ENTER)
        self.assertEqual(league_screen.state["day"], 162)
        league_screen.open("MANAGER")
        self.assertEqual(league_screen.state["lineup"][0], 9)
        self.assertEqual(league_screen.state["day"], 1)

    def test_local_roles_drills_packs_and_settings(self):
        g = self.g
        t = g.screens["teamselect"]
        t.open("VERSUS")
        self.press(ENTER, ENTER, SPACE)
        self.assertEqual(g.currentscreen.gameplay.state, "READY")
        self.press(ENTER)
        self.assertEqual(g.currentscreen.gameplay.state, "WINDUP")
        t.open("PRACTICE")
        self.press(ENTER, p.K_TAB, p.K_4, SPACE)
        a = g.currentscreen.gameplay
        self.assertTrue(a.pitching)
        self.assertEqual(a.pitch.name, "CURVE")
        g.screens["clubhouse"].open("PACKS")
        self.press(ENTER, ENTER, ENTER, ENTER)
        self.assertEqual(len(set(g.profile["cards"])), 9)
        self.assertEqual(g.profile["credits"], 0)
        g.screens["clubhouse"].open("SETTINGS")
        self.press(RIGHT)
        self.screen("clubhouse")
        self.assertEqual(storage.profile()["difficulty"], 2)

    def test_friend_codes_reproduce_ten_pitch_derby(self):
        def round_of_ten():
            g = self.g
            club = g.screens["clubhouse"]
            club.open("CHALLENGE")
            club.code = "10752000"
            self.press(ENTER)
            a = g.currentscreen.gameplay
            pitches = []
            for _ in range(10):
                self.press(SPACE)
                pitches.append(a.pitch)
                for _ in range(10):
                    g.update(0.05)
                a.aim.update(a.pitch.x, a.pitch.y)
                a.clock = a.pitch.seconds - 0.085
                self.press(SPACE)
                for _ in range(7):
                    g.update(0.016)
                self.press(SPACE, ENTER)
            self.screen("boxscore")
            self.assertEqual(a.hr, 10)
            self.assertGreater(a.points, 2000)
            return pitches, a.points

        self.assertEqual(round_of_ten(), round_of_ten())

    def test_derby_hitter_selection_and_ten_pitch_limit(self):
        g = self.g
        g.screens["teamselect"].open("DERBY")
        self.press(DOWN)
        self.screen("teamselect")
        self.press(ENTER)
        a = g.currentscreen.gameplay
        self.assertEqual(a.hitter, a.m.lineups[0][1])
        for i in range(10):
            self.press(SPACE)
            for _ in range(50):
                g.update(0.05)
            self.assertEqual(a.count, i + 1)
            self.press(ENTER)
        self.screen("boxscore")
        self.assertEqual(a.points, 0)
        self.assertEqual(g.profile["credits"], 4)

    def test_steal_second_from_quick_play(self):
        self.press(ENTER, ENTER, ENTER)
        a = self.g.currentscreen.gameplay
        a.m.record("WALK")
        a.m.rng.seed(1)
        a.reset()
        self.press(p.K_b)
        self.assertEqual(a.message, "STOLEN BASE")
        self.assertEqual(a.m.bases, [None, 0, None])
        self.assertEqual(a.m.order[0], 1)
        self.press(SPACE, p.K_b)
        self.assertEqual(a.state, "READY")

    def test_invalid_preferences_and_focus_pause(self):
        storage.save(
            self.root / "profile.json",
            {"record": [], "cards": [0, 0, -8, 500, 1], "difficulty": 7, "innings": -1},
        )
        self.g = Game()
        self.screen("mainmenu")
        self.assertEqual(self.g.profile["cards"], [0, 1])
        self.assertEqual(self.g.profile["difficulty"], 1)
        self.press(ENTER, ENTER, ENTER, SPACE)
        p.event.post(p.event.Event(p.WINDOWFOCUSLOST))
        self.g.handleevents()
        self.assertTrue(self.g.currentscreen.gameplay.paused)
