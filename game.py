"""
Main game controller for Diamond Dynasty Legends.
"""

import pygame

from screens.careermode import CareerModeScreen

from screens.boxscore import BoxScoreScreen

from screens.difficulty import DifficultyScreen

from screens.quickplay import QuickPlayScreen

from screens.teamselect import TeamSelectScreen

from screens.cinematic import CinematicScreen
from screens.mainmenu import MainMenuScreen
from screens.comingsoon import ComingSoonScreen
from settings import (
    FPS,
    FULLSCREEN,
    HEIGHT,
    TITLE,
    WIDTH,
)


class Game:
    def __init__(self):
        pygame.init()

        self.fullscreen = FULLSCREEN

        self.screen = self.createdisplay()

        pygame.display.set_caption(TITLE)

        self.clock = pygame.time.Clock()
        self.running = True

        self.gamedata = {}

        self.screens = {
            "cinematic": CinematicScreen(self),
            "mainmenu": MainMenuScreen(self),
            "careermode": CareerModeScreen(self),
            "teamselect": TeamSelectScreen(self),
            "quickplay": QuickPlayScreen(self),
            "boxscore": BoxScoreScreen(self),
            "difficulty": DifficultyScreen(self),
            "comingsoon": ComingSoonScreen(self),
        }

        self.currentscreenname = "cinematic"
        self.currentscreen = self.screens[
            self.currentscreenname
        ]

    def createdisplay(self):
        if self.fullscreen:
            return pygame.display.set_mode(
                (
                    0,
                    0,
                ),
                pygame.FULLSCREEN,
            )

        return pygame.display.set_mode(
            (
                WIDTH,
                HEIGHT,
            )
        )

    def togglefullscreen(self):
        self.fullscreen = not self.fullscreen
        self.screen = self.createdisplay()

    def changescreen(self, screenname):
        if screenname not in self.screens:
            print(
                "Screen coming soon:",
                screenname,
            )
            return

        self.currentscreenname = screenname
        self.currentscreen = self.screens[
            screenname
        ]

    def handleevents(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    self.togglefullscreen()
                    continue

            self.currentscreen.handleevent(
                event
            )

    def update(self, deltatime):
        self.currentscreen.update(
            deltatime
        )

    def draw(self):
        self.currentscreen.draw(
            self.screen
        )

        pygame.display.flip()

    def run(self):
        while self.running:
            deltatime = (
                self.clock.tick(FPS)
                / 1000.0
            )

            self.handleevents()
            self.update(deltatime)
            self.draw()

        pygame.quit()