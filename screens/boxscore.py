'''Full player-by-player final box score.'''

import pygame


class BoxScoreScreen:
    def __init__(self, game):
        self.game = game

        self.titlefont = pygame.font.SysFont(
            "arialblack",
            46,
            bold=True,
        )

        self.normalfont = pygame.font.SysFont(
            "arial",
            20,
            bold=True,
        )

        self.smallfont = pygame.font.SysFont(
            "consolas",
            15,
            bold=True,
        )

        self.options = [
            "PLAY AGAIN",
            "SIM GAME",
            "RETURN TO MENU",
        ]

        self.selected = 0
        self.teamtab = 0

    def handleevent(self, event):
        if event.type != pygame.KEYDOWN:
            return

        if event.key in (
            pygame.K_LEFT,
            pygame.K_a,
            pygame.K_TAB,
        ):
            self.teamtab = (
                self.teamtab + 1
            ) % 2

        elif event.key in (
            pygame.K_RIGHT,
            pygame.K_d,
        ):
            self.teamtab = (
                self.teamtab + 1
            ) % 2

        elif event.key in (
            pygame.K_UP,
            pygame.K_w,
        ):
            self.selected = (
                self.selected - 1
            ) % len(self.options)

        elif event.key in (
            pygame.K_DOWN,
            pygame.K_s,
        ):
            self.selected = (
                self.selected + 1
            ) % len(self.options)

        elif event.key in (
            pygame.K_RETURN,
            pygame.K_SPACE,
        ):
            option = self.options[
                self.selected
            ]

            if option == "PLAY AGAIN":
                self.game.changescreen(
                    "difficulty"
                )

            elif option == "SIM GAME":
                self.game.screens[
                    "quickplay"
                ].simgame()

            else:
                self.game.changescreen(
                    "mainmenu"
                )

    def update(self, deltatime):
        pass

    def draw(self, screen):
        width, height = (
            screen.get_size()
        )

        screen.fill(
            (3, 14, 35)
        )

        data = self.game.gamedata.get(
            "boxscore",
            {},
        )

        title = self.titlefont.render(
            "FINAL BOX SCORE",
            True,
            (245, 247, 250),
        )

        screen.blit(
            title,
            title.get_rect(
                center=(
                    width // 2,
                    48,
                )
            ),
        )

        score = self.normalfont.render(
            data.get(
                "userteam",
                "USER",
            )
            + " "
            + str(
                data.get(
                    "userruns",
                    0,
                )
            )
            + "   -   "
            + data.get(
                "cputeam",
                "CPU",
            )
            + " "
            + str(
                data.get(
                    "cpuruns",
                    0,
                )
            ),
            True,
            (245, 190, 45),
        )

        screen.blit(
            score,
            score.get_rect(
                center=(
                    width // 2,
                    90,
                )
            ),
        )

        players = (
            data.get(
                "userplayers",
                [],
            )
            if self.teamtab == 0
            else data.get(
                "cpuplayers",
                [],
            )
        )

        teamname = (
            data.get(
                "userteam",
                "USER",
            )
            if self.teamtab == 0
            else data.get(
                "cputeam",
                "CPU",
            )
        )

        panel = pygame.Rect(
            width * 0.06,
            height * 0.17,
            width * 0.88,
            height * 0.56,
        )

        pygame.draw.rect(
            screen,
            (8, 27, 54),
            panel,
            border_radius=16,
        )

        pygame.draw.rect(
            screen,
            (245, 190, 45),
            panel,
            width=3,
            border_radius=16,
        )

        tab = self.normalfont.render(
            teamname
            + "   [TAB / LEFT / RIGHT TO SWITCH]",
            True,
            (245, 190, 45),
        )

        screen.blit(
            tab,
            (
                panel.x + 24,
                panel.y + 18,
            ),
        )

        header = self.smallfont.render(
            "PLAYER                 POS  AB   H  HR  RBI   R  2B  3B  SO",
            True,
            (245, 247, 250),
        )

        screen.blit(
            header,
            (
                panel.x + 24,
                panel.y + 58,
            ),
        )

        for index, player in enumerate(
            players[:12]
        ):
            line = (
                f"{player.get('name', 'Player')[:21]:<21} "
                f"{player.get('position', ''):<3} "
                f"{player.get('ab', 0):>3} "
                f"{player.get('h', 0):>3} "
                f"{player.get('hr', 0):>3} "
                f"{player.get('rbi', 0):>4} "
                f"{player.get('r', 0):>3} "
                f"{player.get('double', 0):>3} "
                f"{player.get('triple', 0):>3} "
                f"{player.get('so', 0):>3}"
            )

            text = self.smallfont.render(
                line,
                True,
                (
                    (245, 247, 250)
                    if index % 2 == 0
                    else (175, 188, 205)
                ),
            )

            screen.blit(
                text,
                (
                    panel.x + 24,
                    panel.y + 90 + index * 27,
                ),
            )

        startx = width * 0.16
        buttony = height * 0.79
        buttonwidth = width * 0.21

        for index, option in enumerate(
            self.options
        ):
            rect = pygame.Rect(
                startx
                + index
                * (
                    buttonwidth + 28
                ),
                buttony,
                buttonwidth,
                48,
            )

            selected = (
                index
                == self.selected
            )

            pygame.draw.rect(
                screen,
                (30, 105, 190)
                if selected
                else (10, 31, 58),
                rect,
                border_radius=9,
            )

            pygame.draw.rect(
                screen,
                (245, 190, 45)
                if selected
                else (75, 95, 120),
                rect,
                width=3
                if selected
                else 1,
                border_radius=9,
            )

            text = self.normalfont.render(
                option,
                True,
                (245, 247, 250),
            )

            screen.blit(
                text,
                text.get_rect(
                    center=rect.center
                ),
            )

        winner = self.normalfont.render(
            "Winner: "
            + data.get(
                "winner",
                "TBD",
            ),
            True,
            (245, 190, 45),
        )

        screen.blit(
            winner,
            winner.get_rect(
                center=(
                    width // 2,
                    height - 42,
                )
            ),
        )
