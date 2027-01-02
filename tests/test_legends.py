"""Integration checks for live art, audio, PCI, pitching and Career practice."""

import json
import random
from unittest.mock import patch

from tests.test_review_findings import Base, K

import pygame as p

from career import progression as prog
from data import storage
from engine.audio import Audio
from engine.rules import Pitch, pci_radius, swing
from ui import ballpark
from ui.motion import TO_CONTACT, WINDUP


class AudioMix(Base):
    def test_simultaneous_channels_and_live_mute(self):
        a = self.g.audio
        self.g.profile["sound"] = True
        self.assertEqual(a.bed[0], "walkup")
        self.assertTrue(a.channels[0].get_busy())
        self.assertTrue(
            all(
                a.sounds[n].get_length() > 0.1
                for n in ("roar", "walkup", "line_drive", "tap", "foul_tip")
            )
        )
        self.quick()
        a.impact(0.74)
        a.react("HOME RUN")
        a.play("home_run_call")
        for i, name in [(1, "crowd"), (2, "roar"), (3, "home_run_call"), (7, "line_drive")]:
            self.assertIs(a.channels[i].get_sound(), a.sounds[name])
            self.assertTrue(a.channels[i].get_busy())
        self.g.profile["crowd"] = 0
        a.refresh()
        self.assertEqual(a.channels[2].get_volume(), 0)
        self.assertGreater(a.channels[3].get_volume(), 0)
        self.g.profile["sound"] = False
        a.refresh()
        self.assertFalse(a.play("bat_crack"))
        self.assertTrue(all(ch.get_volume() == 0 for ch in a.channels))

    def test_instant_start_stops_menu_song(self):
        self.g.profile["sound"] = True
        self.quick()
        p.time.wait(450)
        self.assertFalse(self.g.audio.channels[0].get_busy())
        self.assertTrue(self.g.audio.channels[1].get_busy())
        self.g.changescreen("mainmenu")
        p.time.wait(450)
        self.assertTrue(self.g.audio.channels[0].get_busy())
        self.assertFalse(self.g.audio.channels[1].get_busy())

    def test_event_timing_and_contact_levels(self):
        a = self.quick().gameplay
        audio = self.g.audio
        with patch.object(audio, "play") as play:
            a.throw()
            play.assert_not_called()
            a.update(WINDUP)
            play.assert_called_once_with("whoosh", loops=0)
            a.pitch = Pitch("FASTBALL", 0, 0, 95, 1)
            a.clock = 1 - TO_CONTACT
            a.act()
            a.update(TO_CONTACT)
            self.assertEqual(a.state, "FIELD")
            self.assertIn("bat_crack", [c.args[0] for c in play.call_args_list])
            play.reset_mock()
            for quality in (0.32, 0.6, 0.99):
                audio.impact(quality)
            self.assertEqual(
                [c.args[0] for c in play.call_args_list], ["tap", "line_drive", "bat_crack"]
            )
            audio.react("SINGLE")
            base = play.call_args.args[1]
            audio.react("SINGLE", playoffs=True)
            self.assertGreater(play.call_args.args[1], base)
            audio.react("SINGLE", dramatic=True)
            play.assert_called_with("roar", 1.0)

    def test_missing_device_and_files(self):
        with patch.object(p.mixer, "get_init", return_value=None):
            a = Audio(self.g.profile)
            a.scene(True)
            self.assertFalse(a.play("crowd"))
        bad = self.root / "noise.ogg"
        bad.write_bytes(b"invalid")
        audio = Audio(self.g.profile, self.root)
        self.assertNotIn("noise", audio.sounds)
        self.assertFalse(audio.play("noise"))
        bad.unlink()  # Must be replaceable even while the mixer is alive on Windows.

    def test_mixer_and_pci_settings_survive_relaunch(self):
        self.g.profile["sound"] = True
        menu = self.g.screens["clubhouse"]
        menu.open("SETTINGS")
        for key in (p.K_TAB, p.K_LEFT, p.K_DOWN, p.K_RIGHT, p.K_UP, p.K_UP, p.K_RIGHT):
            menu.handleevent(K(key))
        menu.draw(self.g.screen)
        loaded = storage.profile()
        self.assertEqual((loaded["master"], loaded["music"], loaded["pci"]), (75, 45, "ICE"))
        self.assertFalse(storage.valid_profile({"music": 170}))
        self.assertTrue(storage.valid_profile({"sound": True, "innings": 3}))


class AtBat(Base):
    def test_coverage_and_exit_speed_tradeoff(self):
        def trial(key):
            q = self.quick()
            a = q.gameplay
            a.m.rng.seed(5)
            a.throw()
            a.state = "PITCH"
            a.pitch = Pitch("FASTBALL", 0, 0, 95, 1)
            a.clock = 1 - TO_CONTACT
            q.handleevent(K(key))
            a.update(TO_CONTACT)
            return pci_radius(a.hitter["contact"], a.skill, a.power, a.protect), a.flight.speed

        normal, contact, power = [trial(key) for key in [p.K_SPACE, p.K_c, p.K_x]]
        self.assertGreater(contact[0], normal[0])
        self.assertLess(power[0], normal[0])
        self.assertLess(contact[1], normal[1])
        self.assertGreater(power[1], normal[1])
        hit = dict(contact=80, power=80)
        self.assertEqual(swing(random.Random(0), 0, 130, hit, 80, live=True)[0], "STRIKE")
        self.assertEqual(
            swing(random.Random(0), 0, 130, hit, 80, protect=True, live=True)[0], "FOUL"
        )

    def test_cpu_follow_through_preserves_fielding_time(self):
        a = self.quick().gameplay
        a.m.side = 1
        a.reset()
        a.throw()
        from engine.flight import BattedBall

        with (
            patch("engine.gameplay.computer", return_value=("CONTACT", 0.5)),
            patch("engine.gameplay.contact", return_value=BattedBall(82, 0, -20)),
        ):
            a.resolve()
        a.update(0.1)
        self.assertGreater(a.motion, 0)
        self.assertEqual(a.fly.elapsed, 0)
        a.draw(self.g.screen)
        a.update(0.1)
        self.assertAlmostEqual(a.fly.elapsed, 0.01)

    def test_release_only_changes_location_once(self):
        for t, scale in ((0.72, 0.42), (0.20, 1.60)):
            q = self.quick()
            a = q.gameplay
            a.m.side = 1
            a.reset()
            a.target.update(10, 10)
            a.throw()
            a.pitch = Pitch("FASTBALL", 20, 30, 95, 1)
            a.clock = t * WINDUP
            a.act()
            first = a.pitch
            self.assertAlmostEqual(first.x, 10 + scale * 10)
            self.assertAlmostEqual(first.y, 10 + scale * 20)
            a.clock = 0.43
            a.act()
            self.assertIs(a.pitch, first)
            self.assertEqual((first.mph, first.seconds), (95, 1))

    def test_real_time_poses_through_follow_through(self):
        q = self.quick()
        a = q.gameplay
        a.m.rng.seed(7)
        a.throw()
        a.pitch = Pitch("FASTBALL", 0, 0, 95, 1)
        with (
            patch.object(ballpark, "pitcher", wraps=ballpark.pitcher) as arm,
            patch.object(ballpark, "uniform_batter", wraps=ballpark.uniform_batter) as bat,
        ):
            for _ in range(110):
                if a.state == "PITCH" and a.clock >= 0.91 and not a.motion:
                    a.act()
                q.update(1 / 60)
                q.draw(self.g.screen)
        self.assertEqual(a.state, "FIELD")
        for fn in (arm, bat):
            self.assertEqual(
                list(dict.fromkeys(c.args[0] for c in fn.call_args_list)), list(range(6))
            )

    def test_jersey_numbers_both_sides_and_reticle_themes(self):
        for left in (True, False):
            for f in range(6):
                a, b = [
                    ballpark.uniform_batter(f, left, n, (8, 17, 40), (36, 123, 85)) for n in (9, 18)
                ]
                self.assertNotEqual(p.image.tobytes(a, "RGBA"), p.image.tobytes(b, "RGBA"))
        self.assertEqual(
            len(
                {
                    p.image.tobytes(ballpark.pci_graphic(99, t), "RGBA")
                    for t in ("CLASSIC", "GOLD", "ICE")
                }
            ),
            3,
        )


class Career(Base):
    def setup_drill(self):
        c = self.c
        c.begin_new_career(0)
        c.handleevent(K(p.K_TAB))
        c.stage = "PRACTICE"
        c.practice_selected = 0
        c.handleevent(K(p.K_c))
        self.assertEqual(c.stage, "CAGE")
        self.assertEqual(c.session.hitter["bats"], "L")
        return c

    def test_five_pitches_one_reward_and_reload(self):
        c = self.setup_drill()
        a = c.session
        before = self.g.profile["credits"]
        for _ in range(5):
            self.assertEqual(a.state, "READY")
            c.handleevent(K(p.K_SPACE))
            a.update(WINDUP)
            a.aim.update(a.pitch.x, a.pitch.y)
            a.clock = a.pitch.seconds - TO_CONTACT
            c.handleevent(K(p.K_c))
            c.update(TO_CONTACT)
            self.assertEqual(a.state, "FIELD")
            c.handleevent(K(p.K_SPACE))
            c.handleevent(K(p.K_RETURN))
            c.update(0.01)
        self.assertEqual((c.stage, a.contacts), ("PRACTICE", 5))
        self.assertEqual(
            (c.career["xp"], c.career["training"]["CON"], c.career["energy"]), (50, 1, 85)
        )
        self.assertEqual(c.career["stats"]["games"], 0)
        self.assertEqual(self.g.profile["credits"], before)
        c.refresh_slots()
        c.load_slot(0)
        self.assertEqual(c.career["bats"], "L")
        c.stage = "PRACTICE"
        c.handleevent(K(p.K_c))
        self.assertEqual((c.stage, c.career["xp"]), ("PRACTICE", 50))

    def test_cancel_does_not_spend_workout(self):
        c = self.setup_drill()
        c.handleevent(K(p.K_SPACE))
        c.handleevent(K(p.K_ESCAPE))
        self.assertEqual((c.stage, c.career["energy"], c.career["xp"]), ("PRACTICE", 100, 0))
        self.assertFalse(c.career["practice_used"])

    def test_old_slot_through_two_titles_reloads_at_each_stop(self):
        c = self.c
        c.slot_index = 0
        c.career = c.merge_defaults({"save_version": 3, "first_name": "Ace", "intro_seen": True})
        self.assertEqual(c.career["bats"], "R")
        seen = set()
        for _ in range(90):
            d = c.career
            phase = d["career_phase"]
            if phase in ("DECISION", "DRAFT", "OFFSEASON"):
                prog.decide(d, int(phase != "DRAFT"))
            else:
                c.start_game()
                seen.add(c.session.venue)
                prog.advance(d, True, 3)
            self.assertTrue(c.save())
            old = json.loads(self.slots[0].read_text(encoding="utf-8"))
            c.refresh_slots()
            c.load_slot(0)
            self.assertEqual(c.career, old)
            if c.career["year"] == 3:
                break
        self.assertEqual(seen, {"school", "college", "minors", "lights"})
        self.assertEqual((c.career["year"], c.career["titles"]), (3, 2))

    def test_scholarship_gate_choice_and_school_identity(self):
        c = self.c
        c.slot_index = 0
        c.career = c.default_career()
        c.career.update(career_phase="DECISION", intro_seen=True, college_interest=29)
        self.assertEqual(len(c.offers), 2)
        with self.assertRaises(ValueError):
            prog.decide(c.career, 2)
        c.career["college_interest"] = 30
        self.assertEqual(len(c.offers), 3)
        other = c.career.copy()
        prog.decide(other, 1)
        self.assertEqual(other["tokens"], 2)
        c.stage = "OFFER"
        c.selected = 2
        c.handleevent(K(p.K_RETURN))
        c.refresh_slots()
        c.load_slot(0)
        self.assertEqual((c.career["draft_stock"], c.career["tokens"]), (56, 0))
        c.start_game()
        self.assertEqual(c.career["school"], "Summit State Foxes")
        self.assertEqual(c.session.m.teams[0]["fullname"], c.career["school"])
        self.assertEqual(c.session.m.teams[0]["abbr"], "SUM")
