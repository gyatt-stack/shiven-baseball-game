import pygame as p

from data.teams import getrankedteams
from tests.test_review_findings import Base, K


class SeasonRecovery(Base):
    def start_season(self):
        league = self.g.screens["league"]
        league.open("SEASON")
        league.new(getrankedteams()[0])
        league.edit = league.confirm = False
        league.handleevent(K(p.K_RETURN))
        quick = self.g.screens["quickplay"]
        quick.handleevent(K(p.K_SPACE))
        quick.update(0.01)
        self.assertTrue(league.state.get("in_progress"))
        return league, quick

    def test_interruption_counts_once(self):
        league, _ = self.start_season()
        for _ in range(2):
            league.open("SEASON")
            self.assertEqual(len(league.state["history"]), 1)

    def test_final_frames_do_not_restart_game(self):
        league, quick = self.start_season()
        quick.gameplay.m.sim()
        for _ in range(3):
            quick.update(0.01)
        self.assertTrue(quick.gameplay.recorded)
        self.assertFalse(league.state.get("in_progress"))
        league.open("SEASON")
        self.assertEqual(len(league.state["history"]), 1)
