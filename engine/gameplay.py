"""Pitch-by-pitch controller for ranked rosters, local duels and practice."""

import random

import pygame as p

from engine.fielding import FlyBall
from engine.rules import HITS, PITCHES, Match, clamp, computer, make_pitch, swing
from ui import ballpark as park
from ui import style as ui


class Gameplay:
    def __init__(self, game, setup=None):
        self.game = game
        d = setup if setup is not None else game.gamedata
        self.mode = d["mode"]
        self.skill = d["difficulty"]
        self.solo = self.mode in ("DERBY", "PRACTICE", "CHALLENGE")
        self.two = self.mode == "VERSUS"
        self.practice_pitch = False
        self.m = Match(
            d["userteam"],
            d["cputeam"],
            d["innings"],
            lineups=d.get("lineups"),
            starters=d.get("starters"),
        )
        if self.solo:
            self.m.order[0] = d.get("hitter_index", 0)
        self.kind = 0
        self.pitch = None
        self.count = self.hr = self.points = self.longest = self.contacts = 0
        self.seed = d.get("seed", 0)
        self.paused = False
        self.choice = 0
        self.fly = None
        self.replay = None
        self.done = False
        self.last_zone = []
        self.reset()

    def reset(self):
        self.state = "READY"
        self.clock = self.motion = 0
        self.aim = p.Vector2()
        self.target = p.Vector2()
        self.feedback = ""
        self.fly = None
        self.exit_velocity = 0
        self.message = ""
        self.pitch = None
        self.power = False
        self.held = None
        self.batting = not self.practice_pitch if self.solo else self.m.side == 0
        if self.mode == "PRACTICE":
            self.m.side = int(self.practice_pitch)
        self.viewside = self.m.side
        self.start_pitches = self.m.pitch_counts[1 - self.viewside]
        self.start_fatigue = self.m.fatigue
        self.hitter = self.m.hitter
        self.pitcher = self.m.pitcher

    @property
    def attack(self):
        return self.two or self.batting

    @property
    def pitching(self):
        return self.two or not self.batting

    @property
    def can_steal(self):
        return (
            self.mode in ("QUICK", "SEASON", "CUP", "VERSUS")
            and self.state == "READY"
            and self.attack
            and self.m.bases[0] is not None
            and self.m.bases[1] is None
        )

    def steal(self):
        if not self.can_steal:
            return
        runner = self.m.lineups[self.m.side][self.m.bases[0]]
        safe = self.m.steal_second(runner["speed"])
        self.game.sound("safe_call" if safe else "out_call")
        self.message = self.m.last
        self.feedback = runner["name"].upper() + "    /    SPD " + str(runner["speed"])
        self.state = "RESULT"

    def throw(self):
        if self.state != "READY":
            return
        rng = self.m.rng
        if self.mode == "CHALLENGE":
            rng = random.Random(self.seed * 37 + self.count)
        cage = self.solo and not self.pitching
        self.pitch = make_pitch(
            rng,
            self.pitcher,
            self.skill,
            self.target if self.pitching else None,
            self.kind if self.pitching or self.mode == "PRACTICE" else (0 if cage else None),
            self.m.fatigue,
            cage,
        )
        self.state = "WINDUP"
        self.clock = 0
        if self.pitching:
            self.held = (self.kind, self.target.copy())
        self.game.sound("whoosh")

    def act(self, power=False):
        if self.state == "READY":
            self.throw()
        elif self.state == "PITCH" and self.attack and self.motion <= 0:
            self.motion = 0.001
            self.power = power
        elif self.state == "DEFENSE":
            self.fly.dive_for_ball()
        elif self.state == "RESULT":
            if self.m.done or self.mode in ("DERBY", "CHALLENGE") and self.count >= 10:
                self.done = True
            else:
                self.reset()
        elif self.state in ("FIELD", "REPLAY"):
            self.end_flight()

    def end_flight(self):
        self.state = "RESULT"
        self.clock = 0

    def resolve(self):
        m = self.m
        pitch = self.pitch
        if self.attack:
            if self.motion:
                err = self.clock / pitch.seconds - 1
                dist = self.aim.distance_to((pitch.x, pitch.y))
                rng = (
                    random.Random(self.seed * 37 + self.count)
                    if self.mode == "CHALLENGE"
                    else m.rng
                )
                result, q = swing(
                    rng,
                    err,
                    dist,
                    self.hitter,
                    m.teams[1 - m.side]["defense"],
                    self.skill,
                    self.power,
                    self.mode in ("DERBY", "CHALLENGE"),
                )
                self.feedback = (
                    ("EARLY" if err < -0.105 else "LATE" if err > 0.105 else "ON TIME")
                    + "   /   "
                    + ("CENTERED" if dist < 33 else "CLOSE" if dist < 70 else "OFF CENTER")
                )
                if result == "STRIKE":
                    self.feedback += "   /   MISS"
            else:
                result, q = ("STRIKE" if pitch.inside else "BALL"), 0
                self.feedback = "TAKEN"
        else:
            repeat = sum(
                1
                for k, pos in self.last_zone
                if self.kind == k and self.target.distance_to(pos) < 38
            )
            result, q = computer(
                m.rng,
                pitch,
                self.hitter,
                m.teams[1 - m.side]["defense"],
                self.skill,
                m.fatigue,
                repeat,
            )
            self.feedback = (
                "PREDICTABLE" if repeat >= 2 else ("IN THE ZONE" if pitch.inside else "OUTSIDE")
            )
            self.last_zone = (self.last_zone + [self.held])[-3:]
        self.count += 1
        # Hold the pitch open until the user's glove or the turf settles it.
        if (
            self.mode in ("QUICK", "SEASON", "MANAGER", "CUP")
            and not self.attack
            and self.game.profile["fielding"]
            and (result == "FLY OUT" or (result == "SINGLE" and m.rng.random() < 0.30))
        ):
            fielder = m.rng.choice(
                [h for h in m.lineups[0] if h["position"] in ("LF", "CF", "RF", "2B", "SS")]
                or m.lineups[0]
            )
            position = (
                fielder["position"]
                if fielder["position"] in park.SPOTS and fielder["position"] not in ("C", "P")
                else "CF"
            )
            self.fly = FlyBall(position, fielder["speed"], fielder["fielding"], m.rng, self.skill)
            self.state = "DEFENSE"
            self.clock = 0
            self.game.sound("bat_crack")
            return
        before = m.bases[:]
        if not self.solo:
            m.record(result)
            self.message = m.last
            if m.last_scored:
                self.message += f"    +{m.last_scored}"
        else:
            self.message = result
        self.clock = 0
        self.state = "RESULT"
        if result in ("BALL", "FOUL", "STRIKE"):
            self.game.sound(
                {
                    "STRIKEOUT": "strike_three_call",
                    "STRIKE": "strike_call",
                    "BALL": "ball_call",
                    "WALK": "walk_call",
                    "FOUL": "bat_crack",
                }.get(m.last if not self.solo else result, "glove_pop")
            )
            return
        self.contacts += 1
        self.exit_velocity = round(52 + q * 63)
        self.game.sound("bat_crack")
        ft = (
            round(310 + q * 133 + (self.hitter["power"] - 80) * 0.8)
            if result == "HOME RUN"
            else round(82 + q * 297)
        )
        if result == "HOME RUN":
            self.hr += 1
            self.longest = max(self.longest, ft)
            self.points += ft
        self.feedback += f"   /   {self.exit_velocity} MPH   /   {ft} FT"
        self.replay = (park.landing(result, m.rng.uniform(-0.82, 0.82)), result, before)
        self.state = "FIELD"
        self.duration = 2.1 if result == "HOME RUN" else 1.48
        if result in HITS:
            self.game.sound("cheer")

    def move(self, keys, dt):
        for vec, buttons, active in [
            (self.aim, (p.K_a, p.K_d, p.K_w, p.K_s), self.attack),
            (
                self.target,
                (p.K_LEFT, p.K_RIGHT, p.K_UP, p.K_DOWN),
                self.pitching and self.state == "READY",
            ),
        ]:
            if not active:
                continue
            dx = keys[buttons[1]] - keys[buttons[0]]
            dy = keys[buttons[3]] - keys[buttons[2]]
            if not self.two:
                dx = keys[p.K_RIGHT] + keys[p.K_d] - keys[p.K_LEFT] - keys[p.K_a]
                dy = keys[p.K_DOWN] + keys[p.K_s] - keys[p.K_UP] - keys[p.K_w]
            vec.x = clamp(vec.x + dx * 235 * dt, -145, 145)
            vec.y = clamp(vec.y + dy * 235 * dt, -146, 146)

    def update(self, dt):
        if self.paused or self.done:
            return
        if self.state == "DEFENSE":
            caught = self.fly.update(dt, p.key.get_pressed())
            if caught is not None:
                self.m.record("FLY OUT" if caught else "SINGLE")
                self.message = self.m.last if caught else "BASE HIT"
                self.feedback = (
                    "DIVING CATCH"
                    if caught and self.fly.dive
                    else "CATCH"
                    if caught
                    else "OUT OF REACH"
                )
                if self.m.last_scored:
                    self.message += f"    +{self.m.last_scored}"
                self.game.sound("glove_pop" if caught else "safe_call")
                self.state = "RESULT"
                self.clock = 0
            return
        if self.state in ("READY", "WINDUP", "PITCH"):
            self.move(p.key.get_pressed(), dt)
        self.clock += dt
        if self.state == "WINDUP" and self.clock >= 0.44:
            self.state = "PITCH"
            self.clock = 0
        elif self.state == "PITCH":
            if self.motion:
                self.motion += dt
                if self.motion >= 0.085:
                    self.resolve()
            elif self.clock >= self.pitch.seconds + 0.09:
                self.resolve()
        elif self.state in ("FIELD", "REPLAY") and self.clock >= self.duration * (
            1.8 if self.state == "REPLAY" else 1
        ):
            if self.state == "FIELD":
                self.game.sound(
                    "home_run_call"
                    if self.replay[1] == "HOME RUN"
                    else "safe_call"
                    if self.replay[1] in HITS
                    else "out_call"
                )
            self.end_flight()

    def draw(self, s):
        m = self.m
        if self.state == "DEFENSE":
            self.fly.draw(s, m.bases)
        elif self.state in ("FIELD", "REPLAY"):
            end, result, occupied = self.replay
            t = self.clock / self.duration / (1.8 if self.state == "REPLAY" else 1)
            park.overhead(s, park.BASES[0], end, t, result, occupied)
            if self.state == "REPLAY":
                ui.right(s, "REPLAY   /   0.55x", 1230, 48, 32, ui.GOLD, "display")
            park.instructions(s, self.feedback, "SPACE   Skip")
        else:
            pct = -1
            if self.state == "PITCH":
                pct = self.clock / self.pitch.seconds
            if self.state == "RESULT" and self.pitch:
                pct = 1
            park.plate(
                s,
                self.aim if self.attack else self.target,
                self.pitch,
                pct,
                self.clock / 0.44 if self.state == "WINDUP" else 0,
                min(1, self.motion / 0.085),
                self.game.profile["guide"] and not self.two,
                not self.attack,
            )
            if self.state == "RESULT":
                park.callout(s, self.message, self.feedback)
                info = f"{self.pitch.name}    {self.pitch.mph} MPH" if self.pitch else ""
                if m.side != self.viewside and not self.solo:
                    info += (
                        "    /    " + ("BOTTOM " if m.side else "TOP ") + str(m.inning) + " UP NEXT"
                    )
                if m.note and not self.solo:
                    info += "     /     " + m.note
                if self.replay and self.exit_velocity:
                    info += "     /     R   Replay"
                park.instructions(
                    s,
                    info,
                    "SPACE   "
                    + (
                        "Finish"
                        if m.done or self.mode in ("DERBY", "CHALLENGE") and self.count >= 10
                        else "Continue"
                    ),
                )
            else:
                if self.two:
                    help_line = (
                        "Batter   WASD + SPACE      Pitcher   Arrows + ENTER     1–4   Pitch type"
                    )
                elif self.attack:
                    help_line = (
                        "WASD   Aim      SPACE   "
                        + ("Start pitch" if self.state == "READY" else "Swing")
                        + "      X   Power swing"
                    )
                else:
                    help_line = "WASD   Aim      1–4   Choose pitch      SPACE   Throw"
                if self.can_steal:
                    help_line += "      B   Steal 2B"
                park.instructions(
                    s,
                    help_line,
                    "TAB   Swap drills     ESC   Pause"
                    if self.mode == "PRACTICE"
                    else "ESC   Pause",
                )
            ui.panel(s, (930, 526, 323, 119), ui.INK)
            ui.text(s, "AT BAT", 948, 548, 18, ui.AQUA)
            if not self.solo:
                ui.right(s, m.teams[self.viewside]["abbr"], 1234, 548, 18, ui.GOLD)
            ui.text(s, self.hitter["name"].upper(), 948, 578, 30, ui.WHITE, "display", width=280)
            ui.text(
                s,
                f"CON  {self.hitter['contact']}       POW  {self.hitter['power']}       SPD  {self.hitter['speed']}",
                948,
                619,
                19,
                ui.MUTED,
            )
            if self.state not in ("RESULT",) and (self.pitching or self.mode == "PRACTICE"):
                ui.panel(s, (977, 152, 276, 165), ui.INK)
                for i, name in enumerate(PITCHES):
                    ui.button(
                        s,
                        (986, 161 + i * 38, 256, 33),
                        f"{i + 1}    {name}",
                        i == self.kind,
                        size=19,
                    )
            ui.panel(s, (922, 23, 331, 82), ui.INK)
            ui.text(s, "ON THE MOUND", 939, 41, 16, ui.AQUA)
            ui.right(
                s,
                f"{self.start_pitches + int(self.pitch is not None and self.state == 'RESULT')} P"
                if not self.solo
                else "DRILL",
                1235,
                41,
                18,
                ui.MUTED,
            )
            ui.text(s, self.pitcher["name"].upper(), 939, 71, 27, ui.WHITE, "display", width=292)
            ui.meter(
                s,
                939,
                92,
                294,
                100 - 100 * self.start_fatigue,
                color=ui.AQUA if self.start_fatigue < 0.65 else ui.FIRE,
                h=4,
            )
        if self.solo:
            ui.panel(s, (25, 20, 354, 90), ui.INK)
            ui.text(s, self.mode, 45, 43, 23, ui.AQUA, "display")
            ui.right(
                s,
                f"{self.count} PITCHES" if self.mode == "PRACTICE" else f"{self.count} / 10",
                358,
                43,
                23,
            )
            words = (
                f"{self.hr} HR    {self.points} FT"
                if self.mode != "PRACTICE"
                else f"{self.contacts} IN PLAY   /   {self.hr} HR"
            )
            ui.text(s, words, 45, 80, 30, ui.WHITE, "display")
            if self.mode == "CHALLENGE":
                ui.mid(s, f"TARGET  {self.game.gamedata['target']} FT", 640, 48, 24, ui.GOLD)
        else:
            park.score(s, m.teams, m.runs, m.inning, m.side, (m.balls, m.strikes), m.outs, m.bases)
