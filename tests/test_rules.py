"""Regression cases for the common simulation, league and career rules."""

import random
import unittest

from career import progression as prog
from data import schedules as league
from data.teams import getrankedteams
from engine.rules import Match, make_pitch, swing

CLUBS = getrankedteams()


def game(length=1, seed=4):
    return Match(*CLUBS[:2], innings=length, rng=random.Random(seed))


class Baseball(unittest.TestCase):
    def test_pitch_endpoints_timing_and_location(self):
        m = game()
        for kind in range(4):
            p = make_pitch(m.rng, m.pitcher, kind=kind)
            self.assertEqual(p.position(1), (640 + p.x, 446 + p.y))
            self.assertGreater(p.seconds, 0)
        for level in range(4):
            self.assertEqual(swing(m.rng, 0, 0, m.hitter, 85, level, derby=True), ("HOME RUN", 1))
            self.assertEqual(swing(m.rng, 0.50, 0, m.hitter, 85, level)[0], "STRIKE")
            self.assertEqual(swing(m.rng, 0, 175, m.hitter, 85, level)[0], "STRIKE")

    def test_foul_with_two_strikes_and_walk(self):
        m = game()
        for _ in range(4):
            m.record("FOUL")
        self.assertEqual((m.strikes, m.outs), (2, 0))
        for _ in range(4):
            m.record("BALL")
        self.assertEqual(m.bases, [0, None, None])
        self.assertEqual((m.balls, m.strikes, m.order[0]), (0, 0, 1))
        self.assertEqual(m.stats[0][0]["ab"], 0)
        for _ in range(3):
            m.record("STRIKE")
        self.assertEqual(m.starter_stats[1]["k"], 1)
        self.assertEqual(m.stats[0][1]["so"], 1)

    def test_forced_runners_and_grand_slam(self):
        m = game()
        for _ in range(4):
            m.record("WALK")
        self.assertEqual(m.bases, [3, 2, 1])
        self.assertEqual(m.stats[0][0]["r"], 1)
        m.record("HOME RUN")
        self.assertEqual(m.runs, [5, 0])
        self.assertEqual(m.stats[0][4]["rbi"], 4)
        self.assertEqual(m.bases, [None] * 3)

    def test_final_inning_only_counts_winning_run_except_on_homer(self):
        for result, expected in [("TRIPLE", 1), ("HOME RUN", 4)]:
            m = game()
            for _ in range(3):
                m.record("LINE OUT")
            for _ in range(3):
                m.record("WALK")
            m.record(result)
            self.assertTrue(m.done)
            self.assertEqual(m.runs, [0, expected])
            self.assertEqual(m.note, "Walk-off win")
            m.record("HOME RUN")
            self.assertEqual(m.runs, [0, expected])

    def test_extras_and_stolen_base(self):
        m = game()
        for _ in range(6):
            m.record("LINE OUT")
        self.assertEqual((m.inning, m.side, m.bases), (2, 0, [None, 2, None]))
        m.record("WALK")
        self.assertIsNone(m.steal_second(99))
        m = game(seed=2)
        for _ in range(2):
            m.record("LINE OUT")
        m.record("WALK")
        self.assertFalse(m.steal_second(40))
        self.assertEqual((m.side, m.outs, m.starter_stats[1]["outs"]), (1, 0, 3))
        self.assertEqual(m.order[0], 3)

    def test_automatic_reliever_waits_until_plate_appearance_ends(self):
        m = game()
        m.pitch_counts[1] = 96
        m.record("BALL")
        self.assertEqual(m.pitcher_index[1], 0)
        m.record("LINE OUT")
        self.assertEqual((m.pitcher_index[1], m.pitch_counts[1]), (1, 0))
        self.assertEqual(m.starter_stats[1]["pitches"], 2)

    def test_simulated_box_scores_reconcile(self):
        for seed in range(80):
            m = game((1, 3, 5, 7, 9)[seed % 5], seed)
            m.sim(half=True)
            self.assertEqual((m.inning, m.side), (1, 1))
            m.sim()
            self.assertNotEqual(*m.runs)
            for i in (0, 1):
                self.assertEqual(sum(m.lines[i]), m.runs[i])
                for stat, total in [
                    ("r", m.runs[i]),
                    (
                        "rbi",
                        m.runs[i]
                        - sum(
                            n
                            for _, side, _, play, n in m.history
                            if side == i and play == "DOUBLE PLAY"
                        ),
                    ),
                    ("h", m.hits[i]),
                ]:
                    self.assertEqual(sum(r[stat] for r in m.stats[i]), total)
                self.assertTrue(all(row["h"] <= row["ab"] for row in m.stats[i]))


class League(unittest.TestCase):
    def test_every_club_once_a_day_and_all_opponents(self):
        pairs = set()
        for day in range(162):
            games = league.schedule(day)
            self.assertEqual(len(games), 15)
            self.assertEqual({k for pair in games for k in pair}, set(league.CLUBS))
            if day < 29:
                pairs.update(frozenset(pair) for pair in games)
        self.assertEqual(len(pairs), 435)

    def test_season_byes_qualifiers_title_and_elimination(self):
        rng = random.Random(35)
        for club in league.CLUBS:
            d = league.create(club)
            for _ in range(162):
                league.play_day(d, [2, 1], rng)
            self.assertEqual(sum(d["wins"].values()), 162 * 15)
            self.assertEqual(sum(d["diff"].values()), 0)
            for name in league.LEAGUES:
                seeds = league.qualify(d, name)
                self.assertEqual(len(set(seeds)), 6)
                self.assertEqual(len({league.CLUBS[k]["division"] for k in seeds[:3]}), 3)
                self.assertEqual(
                    seeds[3:], [k for k in league.rank(d, name) if k not in seeds[:3]][:3]
                )
            self.assertEqual(d["round"], 1)
            for _ in range(3):
                self.assertTrue(league.opponent(d))
                league.play_day(d, [1, 0], rng)
            self.assertEqual(d["finished"], "WORLD CHAMPIONS")
            cup = league.create(club, True)
            league.play_day(cup, [0, 1], rng)
            self.assertTrue(cup["finished"].startswith("ELIMINATED"))
            league.play_day(cup, [2, 0], rng)
            self.assertEqual(len(cup["history"]), 1)


class Progression(unittest.TestCase):
    def setUp(self):
        self.d = dict(
            tokens=0,
            energy=50,
            notifications=[],
            titles=0,
            year=1,
            draft_stock=62,
            college_interest=80,
        )
        prog.enter(self.d, "REGULAR")

    def games(self, n, won=True, impact=3):
        for _ in range(n):
            prog.advance(self.d, won, impact)

    def test_tournament_college_promotion_title_and_free_agency(self):
        d = self.d
        self.games(6)
        self.assertEqual(d["career_phase"], "DIAMOND1250")
        self.games(10)
        self.assertEqual(d["career_phase"], "DECISION")
        prog.decide(d, 1)
        self.games(5)
        self.assertEqual(d["career_phase"], "DRAFT")
        prog.decide(d, 0)
        original = d["club"]
        self.games(4, impact=1)
        self.assertEqual((d["career_phase"], d["season_game"]), ("A", 1))
        for phase, amount in [("A", 4), ("AA", 5), ("AAA", 6), ("MAJORS", 12), ("POSTSEASON", 2)]:
            self.assertEqual(d["career_phase"], phase)
            self.games(amount)
        self.assertEqual((d["career_phase"], d["titles"]), ("OFFSEASON", 1))
        prog.decide(d, 1)
        self.assertNotEqual(d["club"], original)
        self.assertEqual((d["career_phase"], d["year"]), ("MAJORS", 2))

    def test_losses_do_not_trap_player_in_school(self):
        self.games(6, False)
        self.assertEqual(self.d["career_phase"], "DECISION")
        prog.decide(self.d, 0)
        self.assertEqual(self.d["career_phase"], "A")
        prog.enter(self.d, "DIAMOND1250")
        self.games(1, False)
        self.assertEqual(self.d["career_phase"], "DECISION")
