"""Render controlled moments with the actual game draw loop into a temporary directory."""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch


def capture(dest):
    import pygame as p

    from data.teams import getrankedteams
    from engine.flight import BattedBall
    from engine.rules import Pitch
    from game import Game

    dest.mkdir(exist_ok=True, parents=True)
    g = Game()
    teams = getrankedteams()
    g.gamedata = dict(mode="QUICK", userteam=teams[0], cputeam=teams[1], innings=3, difficulty=1)
    g.start()
    a = g.currentscreen.gameplay
    a.m.rng.seed(12)

    def grab(name):
        g.draw()
        p.image.save(g.screen, str(dest / (name + ".png")))

    grab("plate")
    a.throw()
    a.state = "PITCH"
    a.pitch = Pitch("FASTBALL", 27, -36, 96, 1.0)
    a.clock = 0.81
    a.aim.update(19, -20)
    grab("pci")
    a.clock = 0.966
    a.motion = 0.045
    grab("contact")
    a.clock = 1.007
    a.motion = 0.09
    a.resolve()
    a.end_flight()
    grab("hit")
    for name, ball in [("defense", BattedBall(81, 37, -12)), ("grounder", BattedBall(83, -3, -29))]:
        g.start()
        a = g.currentscreen.gameplay
        a.m.side = 1
        a.m.lines = [[0], [0]]
        a.reset()
        a.throw()
        with (
            patch("engine.gameplay.computer", return_value=("CONTACT", 0.65)),
            patch("engine.gameplay.contact", return_value=ball),
        ):
            a.resolve()
        for _ in range(13):
            g.update(0.045)
        grab(name)
    a.fly.player.update(a.fly.target)
    a.fly.throw_first()
    while a.fly.phase != "THROW":
        g.update(0.045)
    for _ in range(13):
        g.update(0.045)
    grab("throw")
    c = g.screens["careermode"]
    c.slot_index = 0
    c.career = c.default_career()
    g.changescreen("careermode")
    c.stage = "HUB"
    grab("career-hub")
    c.stage = "CREATE"
    grab("creator")
    c.stage = "PRACTICE"
    c.practice_selected = 0
    c.handleevent(p.event.Event(p.KEYDOWN, key=p.K_c))
    grab("cage")
    c.handleevent(p.event.Event(p.KEYDOWN, key=p.K_ESCAPE))
    c.start_game()
    grab("school")
    c.stage = "OFFER"
    c.career.update(career_phase="DECISION", college_interest=32)
    c.selected = 1
    grab("offers")
    c.career.update(career_phase="COLLEGE", school="Cascadia University Herons")
    c.start_game()
    grab("college")
    c.career.update(career_phase="AA", club="SEA", team="Seattle Sea Dragons")
    c.start_game()
    grab("minors")
    c.session.m.side = 1
    c.session.reset()
    c.session.throw()
    c.session.clock = 0.31
    grab("delivery")
    options = g.screens["clubhouse"]
    options.open("SETTINGS")
    options.handleevent(p.event.Event(p.KEYDOWN, key=p.K_TAB))
    grab("audio")


if __name__ == "__main__":
    output = Path(tempfile.mkdtemp())
    with tempfile.TemporaryDirectory() as save_dir:
        os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", DDL_SAVE_DIR=save_dir)
        capture(output)
    print(output)
