'''Quick Play with sim and box score.'''

import random
import pygame

from engine.gameplay import Gameplay


class QuickPlayScreen:
    def __init__(self, game):
        self.game = game
        self.gameplay = None

    def resetgame(self):
        self.gameplay = None

    def preparegame(self):
        userteam = self.game.gamedata.get("userteam")
        cputeam = self.game.gamedata.get("cputeam")
        difficulty = self.game.gamedata.get("difficulty", "VETERAN")

        if userteam is None or cputeam is None:
            return

        self.gameplay = Gameplay(userteam, cputeam, difficulty)

    def simgame(self):
        userteam = self.game.gamedata["userteam"]
        cputeam = self.game.gamedata["cputeam"]

        userruns = max(
            0,
            int(
                random.gauss(
                    4.2 + (userteam["overall"] - 85) * 0.11,
                    2.1,
                )
            ),
        )

        cpuruns = max(
            0,
            int(
                random.gauss(
                    4.2 + (cputeam["overall"] - 85) * 0.11,
                    2.1,
                )
            ),
        )

        while userruns == cpuruns:
            if random.random() < (
                userteam["overall"]
                / (userteam["overall"] + cputeam["overall"])
            ):
                userruns += 1
            else:
                cpuruns += 1

        self.game.gamedata["boxscore"] = {
            "userteam": userteam["fullname"],
            "cputeam": cputeam["fullname"],
            "userruns": userruns,
            "cpuruns": cpuruns,
            "userhits": userruns + random.randint(3, 8),
            "cpuhits": cpuruns + random.randint(3, 8),
            "userhrs": random.randint(0, max(1, userruns // 2)),
            "cpuhrs": random.randint(0, max(1, cpuruns // 2)),
            "userdoubles": random.randint(0, 3),
            "cpudoubles": random.randint(0, 3),
            "usertriples": random.randint(0, 1),
            "cputriples": random.randint(0, 1),
            "winner": (
                userteam["fullname"]
                if userruns > cpuruns
                else cputeam["fullname"]
            ),
        }

    def handleevent(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.changescreen("teamselect")
                return

            if event.key == pygame.K_m:
                self.simgame()
                self.game.changescreen("boxscore")
                return

        if self.gameplay is None:
            self.preparegame()

        if self.gameplay is not None:
            self.gameplay.handleevent(event)

    def update(self, deltatime):
        if self.gameplay is None:
            self.preparegame()

        if self.gameplay is not None:
            self.gameplay.update(deltatime)

            if self.gameplay.finished:
                self.game.gamedata["boxscore"] = self.gameplay.boxscore()
                self.game.changescreen("boxscore")

    def draw(self, screen):
        if self.gameplay is None:
            self.preparegame()

        if self.gameplay is None:
            screen.fill((3, 14, 35))
            return

        self.gameplay.draw(screen)

        font = pygame.font.SysFont("arial", 16, bold=True)
        text = font.render("M: SIM GAME", True, (245, 190, 45))

        screen.blit(
            text,
            (
                screen.get_width() - text.get_width() - 25,
                25,
            ),
        )
