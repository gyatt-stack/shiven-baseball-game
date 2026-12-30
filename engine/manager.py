"""Dugout decisions resolved a plate appearance at a time on the same Match."""

from engine.gameplay import Gameplay
from engine.rules import computer, make_pitch
from ui import ballpark as park
from ui import style as u


class Manager(Gameplay):
    def __init__(self, game):
        super().__init__(game)
        self.plan = 0
        self.hint = "Set your approach for the next batter."

    def options(self):
        m = self.m
        if m.side == 0:
            choices = [
                ("SWING AWAY", "Use the hitter’s normal approach."),
                ("WORK THE COUNT", "Take the first pitch. Chase fewer balls with less power."),
                ("SWING FOR POWER", "Give up some contact for extra bases."),
            ]
            if m.bases[0] is not None and m.bases[1] is None:
                speed = m.lineups[0][m.bases[0]]["speed"]
                choices.append(
                    ("STEAL SECOND", f"Runner speed   {speed}    /    A failed steal costs an out.")
                )
            return choices
        return [
            ("MIX PITCHES", "Change speeds and locations."),
            ("ATTACK THE ZONE", "More strikes, with a higher risk of hard contact."),
            ("PAINT THE CORNERS", "Aim for the edges. Expect more walks."),
            ("CALL BULLPEN", "Bring in the next available reliever."),
        ]

    def act(self, power=False):
        m = self.m
        if m.done:
            self.done = True
            return
        batting_side = m.side
        if self.plan == 3:
            if m.side == 1:
                self.hint = m.note if m.relieve(0) else "No more pitchers available."
            else:
                m.steal_second(m.lineups[0][m.bases[0]]["speed"])
                self.hint = m.last
        else:
            self.managed = True
            self.play_batter()
            self.hint = m.last + (f"    /    {m.last_scored} scored" if m.last_scored else "")
            if m.note:
                self.hint += "    /    " + m.note
        self.game.sound(
            "cheer" if self.plan != 3 and m.last_scored and batting_side == 0 else "menu_select"
        )
        self.plan = 0
        self.reset()

    def play_batter(self):
        m = self.m
        hitter = m.hitter.copy()
        if m.side == 0 and self.plan == 2:
            hitter.update(contact=hitter["contact"] - 13, power=hitter["power"] + 22)
        patient = m.side == 0 and self.plan == 1
        if patient:
            hitter["power"] -= 13
        before = len(m.history)
        while not m.done and len(m.history) == before:
            aim = None
            if m.side == 1 and self.plan:
                # Attack concentrates pitches over the plate. Paint risks a walk
                # by targeting both edges. Even an aggressive pitcher can miss.
                if self.plan == 1:
                    if m.rng.random() < 0.48:
                        aim = (m.rng.uniform(-39, 39), m.rng.uniform(-50, 50))
                else:
                    aim = (m.rng.choice((-70, 70)), m.rng.choice((-85, 85)))
            pitch = make_pitch(m.rng, m.pitcher, aim=aim, tired=m.fatigue)
            if patient and (
                m.balls + m.strikes == 0 or (not pitch.inside and m.rng.random() < 0.74)
            ):
                result = "STRIKE" if pitch.inside else "BALL"
            else:
                result, _ = computer(
                    m.rng, pitch, hitter, m.teams[1 - m.side]["defense"], tired=m.fatigue
                )
            m.record(result)

    def update(self, dt):
        # The manager can take as long as needed between batters.
        pass

    def draw(self, s):
        m = self.m
        u.head(s, "FROM THE DUGOUT", "MANAGER    /    9 INNINGS", "diamond")
        u.panel(s, (48, 132, 557, 492), u.NAVY)
        tile = s.subsurface((54, 135, 484, 120))
        park.score(tile, m.teams, m.runs, m.inning, m.side, (m.balls, m.strikes), m.outs, m.bases)
        u.text(s, "AT BAT", 81, 288, 19, u.AQUA)
        u.text(s, m.hitter["name"].upper(), 81, 324, 34, u.WHITE, "display", width=460)
        u.text(
            s,
            f"CON   {m.hitter['contact']}       POW   {m.hitter['power']}       SPD   {m.hitter['speed']}",
            81,
            365,
            21,
            u.MUTED,
        )
        u.text(s, "ON THE MOUND", 81, 444, 19, u.AQUA)
        u.text(s, m.pitcher["name"].upper(), 81, 480, 34, u.WHITE, "display", width=460)
        u.text(
            s,
            f"{m.pitch_counts[1 - m.side]} PITCHES    /    {round(100 * (1 - m.fatigue))}% ENERGY",
            81,
            529,
            21,
            u.MUTED,
        )
        u.meter(s, 81, 560, 477, 100 - 100 * m.fatigue, color=u.AQUA if m.fatigue < 0.7 else u.FIRE)
        u.panel(s, (626, 132, 603, 492), u.NAVY)
        u.text(
            s,
            "FINAL" if m.done else "BATTING PLAN" if m.side == 0 else "PITCHING PLAN",
            655,
            179,
            31,
            u.AQUA,
            "display",
        )
        plans = self.options() if not m.done else [("VIEW FINAL BOX SCORE", "")]
        for i, (label, _) in enumerate(plans):
            u.button(s, (653, 219 + i * 65, 547, 55), label, self.plan == i, size=23)
        u.text(s, plans[self.plan][1], 655, 508, 19, u.MUTED, "body", width=534)
        u.panel(s, (652, 548, 551, 55), u.INK)
        u.text(s, self.hint, 673, 576, 21, u.GOLD, width=510)
        u.foot(
            s, [("W / S", "Approach"), ("ENTER", "Confirm"), ("M", "Sim options"), ("ESC", "Pause")]
        )
