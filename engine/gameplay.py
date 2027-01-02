"""Pitch-by-pitch controller for ranked rosters, local duels and practice."""

import random
from dataclasses import replace

import pygame as p

from engine.fielding import FlyBall
from engine.flight import BattedBall, contact, extra_bases
from engine.rules import HITS, PITCHES, Match, clamp, computer, make_pitch, swing
from ui import ballpark as park
from ui import style as ui
from ui.motion import FINISH, TO_CONTACT, WINDUP

PITCH_BOXES = [p.Rect(986, 161 + i * 38, 256, 33) for i in range(4)]


class Gameplay:
    def __init__(self, game, setup=None):
        self.game = game
        self.recorded = self.managed = self.simmed = False
        self.reward = 0
        d = setup if setup is not None else game.gamedata
        self.mode = d["mode"]
        self.skill = d["difficulty"]
        self.venue = "lights"
        self.playoffs = self.mode == "CUP"
        self.solo = self.mode in ("DERBY", "PRACTICE", "CHALLENGE", "CAGE")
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
        self.flight = None
        self.replay = None
        self.exit_velocity = 0
        self.message = ""
        self.pitch = None
        self.power = self.protect = False
        self.finish_time = 0
        self.held = None
        self.release = None
        self.batting = not self.practice_pitch if self.solo else self.m.side == 0
        if self.mode == "PRACTICE":
            self.m.side = int(self.practice_pitch)
        self.viewside = self.m.side
        self.start_pitches = self.m.pitch_counts[1 - self.viewside]
        self.start_fatigue = self.m.fatigue
        self.hitter = self.m.hitter
        self.number = self.hitter.get(
            "number",
            18
            if self.hitter["name"] == "Shiven Storm"
            else (sum(map(ord, self.hitter["name"])) % 98 + 1),
        )
        self.timing = None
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

    def menu_click(self, e, count):
        for i in range(count):
            if ui.board_rect(count, i).collidepoint(e.pos):
                self.choice = i
                return e.type == p.MOUSEBUTTONDOWN and e.button == 1
        return False

    def pointer(self, e):
        if self.two or self.paused:
            return
        click = e.type == p.MOUSEBUTTONDOWN and e.button == 1
        if (
            self.state == "READY"
            and (self.pitching or self.mode == "PRACTICE")
            and p.Rect(977, 152, 276, 165).collidepoint(e.pos)
        ):
            for i, box in enumerate(PITCH_BOXES):
                if click and box.collidepoint(e.pos):
                    self.kind = i
            return
        if self.state == "READY" or (self.attack and self.state in ("WINDUP", "PITCH")):
            v = self.aim if self.attack else self.target
            v.update(clamp(e.pos[0] - 640, -145, 145), clamp(e.pos[1] - 446, -145, 145))
        if click:
            self.act()

    def throw(self):
        if self.state != "READY":
            return
        rng = self.m.rng
        if self.mode == "CHALLENGE":
            rng = random.Random(f"{self.seed}:{self.count}:pitch")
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

    def act(self, power=False, protect=False):
        if self.state == "READY":
            self.throw()
        elif self.state == "WINDUP" and self.pitching and self.release is None:
            # Optional second tap. Reduce or amplify the error already sampled
            # from pitch type, pitcher control and fatigue. No extra RNG draw.
            self.release = self.clock / WINDUP
            miss = min(1.0, abs(self.release - 0.72) / 0.28)
            scale = 0.42 + miss * 1.18
            x, y = self.held[1]
            self.pitch = replace(
                self.pitch,
                x=clamp(x + (self.pitch.x - x) * scale, -155, 155),
                y=clamp(y + (self.pitch.y - y) * scale, -155, 155),
            )
        elif self.state == "PITCH" and self.attack and self.motion <= 0:
            self.motion = 0.001
            self.power = power
            self.protect = protect and not power
            self.game.sound("whoosh")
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
                self.timing = err
                dist = ((self.aim.x - pitch.x) ** 2 + ((self.aim.y - pitch.y) / 0.68) ** 2) ** 0.5
                rng = (
                    random.Random(f"{self.seed}:{self.count}:contact")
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
                    live=True,
                    protect=self.protect,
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
                live=True,
            )
            self.feedback = (
                "PREDICTABLE" if repeat >= 2 else ("IN THE ZONE" if pitch.inside else "OUTSIDE")
            )
            self.last_zone = (self.last_zone + [self.held])[-3:]
            if result in ("CONTACT", "FLY OUT", "FOUL"):
                self.motion = TO_CONTACT
        self.count += 1
        depth = None
        if result in ("CONTACT", "FLY OUT"):
            # The pitch resolves contact quality only. Work out the play from
            # the trajectory and fielding range before committing a box score.
            if result == "FLY OUT":
                self.flight = BattedBall(60 + q * 24, 36, m.rng.uniform(-30, 30))
            else:
                self.flight = contact(
                    rng if self.attack else m.rng,
                    q,
                    self.hitter["power"],
                    self.timing,
                    self.aim.y - pitch.y if self.attack else 0,
                    self.hitter.get("bats") == "L",
                    self.power,
                    self.mode in ("DERBY", "CHALLENGE"),
                )
            flight = self.flight
            field = 1 - m.side
            position = flight.fielder()
            fielder = next(
                (h for h in m.lineups[field] if h["position"] == position), m.lineups[field][0]
            )
            self.fly_arm = fielder["arm"]
            result = flight.result(
                fielder["fielding"], fielder["speed"], self.fly_arm, self.hitter["speed"]
            )
            self.exit_velocity = round(flight.speed)
            ft = round(flight.distance(flight.field_time))
            depth = clamp((ft - 115) / 215, 0, 1)
            self.feedback += (
                f"   /   {self.exit_velocity} MPH   /   {flight.launch:.0f}°   /   {ft} FT"
            )
            self.contacts += 1
            self.game.audio.impact(q)
            if self.motion:
                self.finish_time = FINISH
            if (
                self.mode in ("QUICK", "SEASON", "CUP")
                and not self.attack
                and self.game.profile["fielding"]
                and not flight.homer
                and ft < flight.fence - 0.1
            ):
                self.fly = FlyBall(
                    position,
                    fielder["speed"],
                    fielder["fielding"],
                    m.rng,
                    self.skill,
                    flight,
                    self.fly_arm,
                    self.hitter["speed"],
                )
                self.state = "DEFENSE"
                self.clock = 0
                return
        if not self.solo:
            m.record(result, depth=depth, arm=self.fly_arm if self.flight else None)
            self.message = m.last
            if m.last_scored:
                self.message += f"    +{m.last_scored}"
        else:
            self.message = result
        self.clock = 0
        self.state = "RESULT"
        if result in ("BALL", "FOUL", "STRIKE"):
            if result != "FOUL":
                self.game.sound("glove_pop")
            if not self.solo and m.last in ("WALK", "STRIKEOUT"):
                self.reaction(m.last)
            self.game.sound(
                {
                    "STRIKEOUT": "strike_three_call",
                    "STRIKE": "strike_call",
                    "BALL": "ball_call",
                    "WALK": "walk_call",
                    "FOUL": "foul_tip",
                }.get(m.last if not self.solo else result, "glove_pop")
            )
            return
        if result == "HOME RUN":
            self.hr += 1
            self.longest = max(self.longest, ft)
            self.points += ft
        play = result if self.solo else m.last
        end = park.project(flight, flight.field_time)[0]
        self.replay = (end, play, None if self.solo else m.moves)
        self.state = "FIELD"
        self.duration = clamp(flight.field_time * 0.68, 1.25, 3.8)
        self.reaction(play)

    def reaction(self, play):
        m = self.m
        walkoff = not self.solo and m.done and self.viewside == 1 and m.last_scored > 0
        self.game.audio.react(play, dramatic=walkoff, playoffs=self.playoffs)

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
        if self.state in ("DEFENSE", "FIELD") and self.finish_time > 0:
            used = min(dt, self.finish_time)
            self.finish_time -= used
            dt -= used
            if dt <= 0:
                return
        if self.state == "DEFENSE":
            previous = self.fly.phase
            caught = self.fly.update(dt, p.key.get_pressed())
            if self.fly.phase != previous:
                self.game.sound("whoosh" if self.fly.phase == "THROW" else "glove_pop")
            if caught is not None:
                if caught:
                    result = (
                        "GROUND OUT"
                        if self.flight.roller
                        else "LINE OUT"
                        if self.flight.launch < 18
                        else "FLY OUT"
                    )
                else:
                    result = extra_bases(
                        self.flight.distance(self.flight.field_time), 0, self.hitter["speed"]
                    )
                self.m.record(result, depth=self.fly.depth, arm=self.fly_arm, allow_double=False)
                self.message = self.fly.outcome or self.m.last
                detail = (
                    "DIVING CATCH"
                    if caught and self.fly.dive
                    else "CATCH"
                    if caught
                    else "OUT OF REACH"
                )
                if self.flight.roller:
                    detail = "GROUND BALL"
                self.feedback = (
                    f"{detail}   /   {self.exit_velocity} MPH   /   {self.flight.launch:.0f}°"
                )
                if self.m.last_scored:
                    self.message += f"    +{self.m.last_scored}"
                self.game.sound("glove_pop" if caught else "safe_call")
                self.reaction(self.m.last)
                self.state = "RESULT"
                self.clock = 0
            return
        if self.state in ("READY", "WINDUP", "PITCH"):
            self.move(p.key.get_pressed(), dt)
        self.clock += dt
        if self.state == "WINDUP" and self.clock >= WINDUP:
            self.game.sound("whoosh")
            self.state = "PITCH"
            self.clock = 0
        elif self.state == "PITCH":
            if self.motion:
                self.motion += dt
                if self.motion >= TO_CONTACT:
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

    def swing_progress(self):
        if not self.motion:
            return 0
        if self.state == "RESULT":
            return 1 + self.clock / TO_CONTACT if self.clock < 0.4 else 0
        return self.motion / TO_CONTACT

    def draw(self, s):
        m = self.m
        if self.state in ("FIELD", "DEFENSE") and self.finish_time > 0:
            # Let the barrel finish across the plate before cutting to the field.
            park.plate(
                s,
                self.aim,
                pct=1,
                swing=1 + (FINISH - self.finish_time) / TO_CONTACT,
                show_zone=False,
                pitching=True,
                club=m.teams[1 - self.viewside],
                batting_club=m.teams[self.viewside],
                number=self.number,
                left=self.hitter.get("bats") == "L",
                venue=self.venue,
            )
            park.instructions(
                s, self.feedback, "GET READY" if self.state == "DEFENSE" else "SPACE   Skip"
            )
        elif self.state == "DEFENSE":
            self.fly.draw(s, m.bases, m.teams[0], m.teams[1])
        elif self.state in ("FIELD", "REPLAY"):
            end, result, moves = self.replay
            t = self.clock / self.duration / (1.8 if self.state == "REPLAY" else 1)
            park.overhead(
                s,
                park.BASES[0],
                end,
                t,
                result,
                moves=moves,
                club=m.teams[1 - self.viewside],
                batting_club=m.teams[self.viewside],
                flight=self.flight,
            )
            if self.state == "REPLAY":
                ui.right(s, "REPLAY   /   0.55x", 1230, 48, 32, ui.GOLD, "display")
            park.instructions(s, self.feedback, "SPACE   Skip")
        else:
            pct = -1
            if self.state == "PITCH":
                pct = self.clock / self.pitch.seconds
            if self.state == "RESULT" and self.pitch:
                pct = 1
            show_target = self.pitching and (not self.two or self.state == "READY")
            park.plate(
                s,
                self.target if show_target else self.aim,
                self.pitch,
                pct,
                self.clock / WINDUP if self.state == "WINDUP" else 0,
                self.swing_progress(),
                self.game.profile["guide"] and not self.two,
                show_target,
                club=m.teams[1 - self.viewside],
                batting_club=m.teams[self.viewside],
                number=self.number,
                contact=self.hitter["contact"],
                difficulty=self.skill,
                power=self.power,
                protect=self.protect,
                scheme=self.game.profile["pci"],
                venue=self.venue,
                left=self.hitter.get("bats") == "L",
            )
            if self.two and show_target:
                park.bat_cursor(
                    s,
                    self.aim,
                    self.hitter["contact"],
                    self.skill,
                    self.power,
                    self.protect,
                    self.game.profile["pci"],
                )
            card = 27 if self.hitter.get("bats") == "L" else 930
            if self.attack and self.state == "READY" and not self.two:
                ui.panel(s, (card, 446, 323, 70), ui.INK)
                ui.text(s, "PCI", card + 18, 467, 18, ui.AQUA)
                ui.text(s, "PLATE COVERAGE", card + 65, 467, 17, ui.WHITE)
                ui.text(s, "Line up the dots with the ball", card + 18, 494, 18, ui.GOLD)
            if self.pitching and self.state in ("READY", "WINDUP") and self.mode != "CAGE":
                ui.panel(s, (977, 322, 276, 76), ui.INK)
                key = "ENTER" if self.two else "SPACE"
                ui.text(s, f"{key} AGAIN    /    RELEASE", 994, 344, 18, ui.WHITE)
                ui.meter(s, 995, 369, 240, 100, color=ui.LINE, h=8)
                p.draw.rect(s, ui.AQUA, (1140, 369, 56, 8))
                cursor = self.clock / WINDUP if self.release is None else self.release
                if self.state == "WINDUP":
                    p.draw.rect(s, ui.GOLD, (993 + round(240 * cursor), 363, 5, 20))
            if self.state == "RESULT":
                park.callout(s, self.message, self.feedback)
                if self.timing is not None:
                    ui.panel(s, (30, 143, 273, 91), ui.INK)
                    ui.text(s, "SWING TIMING", 46, 165, 17, ui.AQUA)
                    ui.right(
                        s, f"{round(self.timing * self.pitch.seconds * 1000):+d} ms", 286, 165, 18
                    )
                    ui.panel(s, (48, 185, 236, 7), ui.LINE)
                    ui.panel(s, (145, 185, 42, 7), ui.AQUA)
                    p.draw.circle(
                        s, ui.GOLD, (166 + round(clamp(self.timing, -0.5, 0.5) * 232), 188), 7
                    )
                    ui.text(s, "EARLY", 48, 212, 15, ui.WHITE)
                    ui.right(s, "LATE", 284, 212, 15, ui.WHITE)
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
                        if m.done
                        or self.mode in ("DERBY", "CHALLENGE")
                        and self.count >= 10
                        or self.mode == "CAGE"
                        and self.count >= self.total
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
                        "WASD   Move PCI      SPACE   "
                        + ("Start pitch" if self.state == "READY" else "Swing")
                        + "      C   Contact      X   Power"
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
            ui.panel(s, (card, 526, 323, 119), ui.INK)
            ui.text(s, "AT BAT", card + 18, 548, 18, ui.AQUA)
            if not self.solo:
                ui.right(s, m.teams[self.viewside]["abbr"], card + 304, 548, 18, ui.GOLD)
            ui.text(
                s, self.hitter["name"].upper(), card + 18, 578, 30, ui.WHITE, "display", width=280
            )
            ui.text(
                s,
                f"CON  {self.hitter['contact']}       POW  {self.hitter['power']}       SPD  {self.hitter['speed']}",
                card + 18,
                619,
                19,
                ui.MUTED,
            )
            if self.state == "READY" and (self.pitching or self.mode == "PRACTICE"):
                ui.panel(s, (977, 152, 276, 165), ui.INK)
                for i, name in enumerate(PITCHES):
                    ui.button(
                        s,
                        PITCH_BOXES[i],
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
