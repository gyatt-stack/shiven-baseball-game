"""Exercise failure paths that a healthy desktop cannot reproduce reliably."""

import json
import os
import subprocess
import sys
from unittest.mock import patch

import pygame as p

from data.players import ROSTERS
from data.teams import getrankedteams
from tests.test_review_findings import Base, K


class Interrupted(Base):
    def test_real_signals_finish_the_game(self):
        code = """
import os,signal,sys
from game import Game
from data.teams import getteam
import pygame as p
g=Game()
s=g.screens['league']
s.open('SEASON')
s.new(getteam('SEA'))
s.edit=s.confirm=False
s.handleevent(p.event.Event(p.KEYDOWN, key=p.K_RETURN))
a=g.screens['quickplay'].gameplay
a.throw()
g.update(.01)
assert s.state['in_progress']
first=True
def tick(dt):
    global first
    if first:
        first=False
        os.kill(os.getpid(),getattr(signal,sys.argv[1]))
g.update=tick
g.run()
assert a.m.done
"""
        if os.name != "posix":
            self.skipTest("POSIX signal delivery")
        for sig in ("SIGINT", "SIGHUP", "SIGTERM"):
            with self.subTest(sig=sig):
                folder = self.root / sig
                subprocess.run(
                    [sys.executable, "-c", code, sig],
                    check=True,
                    timeout=12,
                    env=os.environ | {"DDL_SAVE_DIR": str(folder)},
                )
                state = json.loads((folder / "season.json").read_text())
                self.assertNotIn("in_progress", state)
                self.assertNotIn("checkpoint", state)
                self.assertEqual(len(state["history"]), 1)

    def test_failed_saves_keep_last_good_files(self):
        league = self.g.screens["league"]
        league.open("SEASON")
        league.new(getrankedteams()[0])
        self.c.slot_index = 0
        self.c.save()
        self.g.save()
        for path, write in [
            (self.root / "profile.json", self.g.save),
            (self.slots[0], self.c.save),
            (league.path, league.persist),
        ]:
            old = path.read_bytes()
            with (
                patch("data.storage.time.sleep"),
                patch("data.storage.os.replace", side_effect=PermissionError) as swap,
            ):
                self.assertFalse(write())
                self.assertEqual(swap.call_count, 5)
                self.assertIn("Could not save", self.g.notice)
                self.assertEqual(old, path.read_bytes())

    def test_transient_replace_retries(self):
        replace = os.replace

        def swap(*args):
            if mock.call_count == 1:
                raise PermissionError("locked")
            return replace(*args)

        with patch("data.storage.os.replace", side_effect=swap) as mock:
            self.assertTrue(self.g.save())
            self.assertGreaterEqual(mock.call_count, 2)

    def test_amateur_rosters_and_box_scores(self):
        pro = {
            row["name"]
            for roster in ROSTERS.values()
            for group in roster.values()
            if isinstance(group, list)
            for row in group
            if isinstance(row, dict)
        }
        for phase in ("REGULAR", "COLLEGE"):
            self.c.career = self.c.default_career()
            self.c.career.update(career_phase=phase, first_name="Test", last_name="Student")
            teams = []
            for _ in range(2):
                self.c.start_game(True)
                m = self.c.session.m
                teams.append([])
                for i in range(2):
                    self.assertIn(m.teams[i]["name"], m.teams[i]["fullname"])
                    names = [row["name"] for row in m.lineups[i]]
                    self.assertEqual(names, [row["name"] for row in m.stats[i]])
                    names += [row["name"] for row in m.staff[i]]
                    self.assertFalse(pro.intersection(names))
                    teams[-1].append(names)
            self.assertEqual(*teams)

    def test_career_sim_locks_rewards(self):
        self.c.slot_index = 0
        self.c.start_game()
        a = self.c.session
        a.count = 1
        before = self.g.profile["credits"], self.c.career["xp"]
        a.handle(K(p.K_ESCAPE))
        a.choice = 1
        a.handle(K(p.K_RETURN))
        self.c.update(0.01)
        self.assertEqual(before, (self.g.profile["credits"], self.c.career["xp"]))

    def test_completed_live_game_pays(self):
        q = self.quick("MANAGER")
        before = self.g.profile["credits"]
        for _ in range(300):
            q.handleevent(K(p.K_RETURN))
            q.update(0.01)
            if q.gameplay.done:
                break
        self.assertGreater(self.g.profile["credits"], before)
        self.assertEqual(sum(self.g.profile["record"]), 1)
