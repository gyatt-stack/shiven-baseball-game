"""
Team selection screen for Diamond Dynasty Legends.
"""

import pygame

from data.players import gethitters, getrotation
from data.teams import getrankedteams


NAVY = (3, 14, 35)
GOLD = (245, 190, 45)
WHITE = (245, 247, 250)
GRAY = (150, 165, 185)


class TeamSelectScreen:
    def __init__(self, game):
        self.game = game
        self.teams = getrankedteams()
        self.userindex = 0
        self.cpuindex = 1
        self.selecting = "USER"

        self.titlefont = pygame.font.SysFont(
            "arialblack",
            46,
            bold=True,
        )
        self.teamfont = pygame.font.SysFont(
            "arialblack",
            38,
            bold=True,
        )
        self.normalfont = pygame.font.SysFont(
            "arial",
            21,
            bold=True,
        )
        self.smallfont = pygame.font.SysFont(
            "arial",
            16,
            bold=True,
        )

    def handleevent(self, event):
        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_ESCAPE:
            self.game.changescreen("mainmenu")

        elif event.key == pygame.K_TAB:
            self.selecting = (
                "CPU"
                if self.selecting == "USER"
                else "USER"
            )

        elif event.key in (
            pygame.K_LEFT,
            pygame.K_a,
        ):
            self.changeteam(-1)

        elif event.key in (
            pygame.K_RIGHT,
            pygame.K_d,
        ):
            self.changeteam(1)

        elif event.key in (
            pygame.K_RETURN,
            pygame.K_SPACE,
        ):
            self.startgame()

    def changeteam(self, direction):
        if not self.teams:
            return

        if self.selecting == "USER":
            self.userindex = (
                self.userindex + direction
            ) % len(self.teams)

            if self.userindex == self.cpuindex:
                self.cpuindex = (
                    self.cpuindex + direction
                ) % len(self.teams)
        else:
            self.cpuindex = (
                self.cpuindex + direction
            ) % len(self.teams)

            if self.cpuindex == self.userindex:
                self.cpuindex = (
                    self.cpuindex + direction
                ) % len(self.teams)

    def startgame(self):
        if not self.teams:
            return

        self.game.gamedata = {
            "userteam": self.teams[self.userindex],
            "cputeam": self.teams[self.cpuindex],
        }

        self.game.changescreen("difficulty")

    def update(self, deltatime):
        pass

    def draw(self, screen):
        width, height = screen.get_size()
        screen.fill(NAVY)

        pygame.draw.circle(
            screen,
            (10, 43, 78),
            (
                width // 2,
                height // 2,
            ),
            int(width * 0.45),
        )

        pygame.draw.line(
            screen,
            GOLD,
            (
                width // 2,
                int(height * 0.18),
            ),
            (
                width // 2,
                int(height * 0.86),
            ),
            3,
        )

        title = self.titlefont.render(
            "TEAM SELECT",
            True,
            WHITE,
        )

        screen.blit(
            title,
            title.get_rect(
                center=(
                    width // 2,
                    55,
                )
            ),
        )

        versus = self.titlefont.render(
            "VS",
            True,
            GOLD,
        )

        screen.blit(
            versus,
            versus.get_rect(
                center=(
                    width // 2,
                    height // 2,
                )
            ),
        )

        if not self.teams:
            error = self.normalfont.render(
                "No teams found in data/teams.py",
                True,
                WHITE,
            )

            screen.blit(
                error,
                error.get_rect(
                    center=(
                        width // 2,
                        height // 2,
                    )
                ),
            )
            return

        self.drawteampanel(
            screen,
            self.teams[self.userindex],
            pygame.Rect(
                int(width * 0.04),
                int(height * 0.18),
                int(width * 0.43),
                int(height * 0.68),
            ),
            "YOUR TEAM",
            self.selecting == "USER",
        )

        self.drawteampanel(
            screen,
            self.teams[self.cpuindex],
            pygame.Rect(
                int(width * 0.53),
                int(height * 0.18),
                int(width * 0.43),
                int(height * 0.68),
            ),
            "CPU TEAM",
            self.selecting == "CPU",
        )

        controls = self.smallfont.render(
            "LEFT / RIGHT: CHANGE    TAB: SWITCH SIDE    ENTER: START    ESC: BACK",
            True,
            WHITE,
        )

        screen.blit(
            controls,
            controls.get_rect(
                center=(
                    width // 2,
                    height - 28,
                )
            ),
        )

    def drawteampanel(
        self,
        screen,
        team,
        rect,
        label,
        selected,
    ):
        pygame.draw.rect(
            screen,
            (8, 24, 46),
            rect,
            border_radius=18,
        )

        pygame.draw.rect(
            screen,
            GOLD if selected else team["secondary"],
            rect,
            width=5 if selected else 3,
            border_radius=18,
        )

        labeltext = self.smallfont.render(
            label,
            True,
            GOLD if selected else GRAY,
        )

        screen.blit(
            labeltext,
            (
                rect.x + 22,
                rect.y + 18,
            ),
        )

        ranktext = self.normalfont.render(
            "LEAGUE RANK #"
            + str(team["ranking"]),
            True,
            GOLD if team["ranking"] == 1 else WHITE,
        )

        screen.blit(
            ranktext,
            (
                rect.right
                - ranktext.get_width()
                - 22,
                rect.y + 16,
            ),
        )

        logocenter = (
            rect.centerx,
            rect.y + 130,
        )

        pygame.draw.circle(
            screen,
            team["primary"],
            logocenter,
            72,
        )

        pygame.draw.circle(
            screen,
            team["secondary"],
            logocenter,
            72,
            width=10,
        )

        pygame.draw.circle(
            screen,
            team["accent"],
            logocenter,
            58,
            width=4,
        )

        abbreviation = self.teamfont.render(
            team["abbr"],
            True,
            team["accent"],
        )

        screen.blit(
            abbreviation,
            abbreviation.get_rect(
                center=logocenter
            ),
        )

        city = self.normalfont.render(
            team["city"].upper(),
            True,
            GRAY,
        )

        screen.blit(
            city,
            city.get_rect(
                center=(
                    rect.centerx,
                    rect.y + 220,
                )
            ),
        )

        name = self.teamfont.render(
            team["name"].upper(),
            True,
            WHITE,
        )

        screen.blit(
            name,
            name.get_rect(
                center=(
                    rect.centerx,
                    rect.y + 262,
                )
            ),
        )

        stadium = self.smallfont.render(
            team["stadium"],
            True,
            team["secondary"],
        )

        screen.blit(
            stadium,
            stadium.get_rect(
                center=(
                    rect.centerx,
                    rect.y + 304,
                )
            ),
        )

        ratings = [
            ("OVERALL", team["overall"]),
            ("OFFENSE", team["offense"]),
            ("PITCHING", team["pitching"]),
            ("DEFENSE", team["defense"]),
            ("SPEED", team["speed"]),
        ]

        starty = rect.y + 345

        for index, (ratinglabel, value) in enumerate(
            ratings
        ):
            self.drawrating(
                screen,
                rect.x + 28,
                starty + index * 38,
                rect.width - 56,
                ratinglabel,
                value,
                team,
            )

        self.drawstarplayers(
            screen,
            team,
            rect,
        )

    def drawrating(
        self,
        screen,
        x,
        y,
        width,
        label,
        value,
        team,
    ):
        labeltext = self.smallfont.render(
            label,
            True,
            WHITE,
        )

        valuetext = self.smallfont.render(
            str(value),
            True,
            GOLD if value >= 95 else WHITE,
        )

        screen.blit(
            labeltext,
            (x, y),
        )

        screen.blit(
            valuetext,
            (
                x + width - valuetext.get_width(),
                y,
            ),
        )

        pygame.draw.rect(
            screen,
            (35, 48, 65),
            pygame.Rect(
                x,
                y + 22,
                width,
                8,
            ),
            border_radius=4,
        )

        pygame.draw.rect(
            screen,
            team["secondary"],
            pygame.Rect(
                x,
                y + 22,
                int(width * value / 100),
                8,
            ),
            border_radius=4,
        )

    def drawstarplayers(
        self,
        screen,
        team,
        rect,
    ):
        hitters = gethitters(team["abbr"])
        pitchers = getrotation(team["abbr"])

        stars = []

        if hitters:
            stars.extend(
                sorted(
                    hitters,
                    key=lambda player: player["overall"],
                    reverse=True,
                )[:2]
            )

        if pitchers:
            stars.append(pitchers[0])

        title = self.smallfont.render(
            "STAR PLAYERS",
            True,
            GOLD,
        )

        screen.blit(
            title,
            (
                rect.x + 28,
                rect.bottom - 112,
            ),
        )

        for index, player in enumerate(stars[:3]):
            playertext = self.smallfont.render(
                player["name"]
                + "  "
                + str(player["overall"])
                + " OVR",
                True,
                WHITE,
            )

            screen.blit(
                playertext,
                (
                    rect.x + 28,
                    rect.bottom - 82 + index * 23,
                ),
            )
