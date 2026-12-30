"""
Full-screen main menu for Diamond Dynasty Legends.

Cover athlete:
Shiven Storm

Team:
Seattle Sea Dragons — the strongest team in the league.
"""

import math

import pygame


NAVY = (3, 14, 35)
DARK_BLUE = (7, 29, 61)
SEA_BLUE = (14, 89, 165)
TEAL = (35, 190, 185)
GOLD = (245, 190, 45)
WHITE = (245, 247, 250)
GRAY = (150, 165, 185)
BLACK = (0, 0, 0)


class MainMenuScreen:
    def __init__(self, game):
        self.game = game
        self.timer = 0.0

        self.options = [
            "QUICK PLAY",
            "SEASONS",
            "CAREER",
            "PACK OPENING",
            "CHAMPIONSHIP",
            "PRACTICE",
            "HOME RUN DERBY",
            "MANAGER MODE",
            "ONLINE",
            "SETTINGS",
            "EXIT",
        ]

        self.selected = 0

        self.titlefont = pygame.font.SysFont(
            "arialblack",
            72,
            bold=True,
        )

        self.legendsfont = pygame.font.SysFont(
            "arialblack",
            58,
            bold=True,
        )

        self.buttonfont = pygame.font.SysFont(
            "arial",
            25,
            bold=True,
        )

        self.namefont = pygame.font.SysFont(
            "arialblack",
            43,
            bold=True,
        )

        self.smallfont = pygame.font.SysFont(
            "arial",
            17,
            bold=True,
        )

        self.teamfont = pygame.font.SysFont(
            "arial",
            22,
            bold=True,
        )

    def handleevent(self, event):
        if event.type != pygame.KEYDOWN:
            return

        if event.key in (
            pygame.K_DOWN,
            pygame.K_s,
        ):
            self.selected = (
                self.selected + 1
            ) % len(self.options)

        elif event.key in (
            pygame.K_UP,
            pygame.K_w,
        ):
            self.selected = (
                self.selected - 1
            ) % len(self.options)

        elif event.key in (
            pygame.K_RETURN,
            pygame.K_SPACE,
        ):
            self.activate()

        elif event.key == pygame.K_ESCAPE:
            self.game.running = False

    def activate(self):
        option = self.options[self.selected]

        if option == "EXIT":
            self.game.running = False
            return

        screenmap = {
            "QUICK PLAY": "teamselect",
            "SEASONS": "comingsoon",
            "CAREER": "careermode",
            "PACK OPENING": "comingsoon",
            "CHAMPIONSHIP": "comingsoon",
            "PRACTICE": "comingsoon",
            "HOME RUN DERBY": "comingsoon",
            "MANAGER MODE": "comingsoon",
            "ONLINE": "comingsoon",
            "SETTINGS": "comingsoon",
        }

        target = screenmap.get(option)

        if target:
            if target == "comingsoon":
                self.game.gamedata["comingsoon_title"] = option.title()
                self.game.gamedata["comingsoon_subtitle"] = "Coming soon in the next update"
                self.game.gamedata["comingsoon_body"] = (
                    "This mode is being expanded with deeper systems, richer presentation, and a more complete experience."
                )
            self.game.changescreen(target)

    def update(self, deltatime):
        self.timer += deltatime

    def draw(self, screen):
        width, height = screen.get_size()

        self.drawbackground(
            screen,
            width,
            height,
        )

        self.drawtitle(
            screen,
            width,
            height,
        )

        self.drawmenu(
            screen,
            width,
            height,
        )

        self.drawshivenstorm(
            screen,
            width,
            height,
        )

        self.drawfooter(
            screen,
            width,
            height,
        )

    def drawbackground(
        self,
        screen,
        width,
        height,
    ):
        screen.fill(NAVY)

        # Night sky.
        pygame.draw.rect(
            screen,
            (2, 8, 21),
            (
                0,
                0,
                width,
                int(height * 0.53),
            ),
        )

        # Stadium crowd.
        crowdtop = int(height * 0.45)

        pygame.draw.rect(
            screen,
            (11, 25, 46),
            (
                0,
                crowdtop,
                width,
                int(height * 0.25),
            ),
        )

        # Animated crowd lights.
        crowdcolors = [
            WHITE,
            SEA_BLUE,
            TEAL,
            GOLD,
        ]

        spacingx = max(
            18,
            width // 72,
        )

        for row in range(7):
            for column in range(
                width // spacingx + 1
            ):
                x = column * spacingx
                y = crowdtop + row * 17

                colorindex = (
                    row
                    + column
                    + int(self.timer * 2)
                ) % len(crowdcolors)

                pygame.draw.circle(
                    screen,
                    crowdcolors[colorindex],
                    (
                        x,
                        y,
                    ),
                    2,
                )

        # Outfield.
        pygame.draw.ellipse(
            screen,
            (20, 100, 53),
            (
                width * 0.22,
                height * 0.56,
                width * 0.78,
                height * 0.58,
            ),
        )

        pygame.draw.ellipse(
            screen,
            (29, 130, 66),
            (
                width * 0.29,
                height * 0.63,
                width * 0.64,
                height * 0.42,
            ),
            width=18,
        )

        # Dirt infield.
        pygame.draw.polygon(
            screen,
            (151, 103, 67),
            [
                (
                    width * 0.70,
                    height * 0.97,
                ),
                (
                    width * 0.83,
                    height * 0.83,
                ),
                (
                    width * 0.70,
                    height * 0.69,
                ),
                (
                    width * 0.57,
                    height * 0.83,
                ),
            ],
        )

        # Stadium light beams.
        beams = pygame.Surface(
            (
                width,
                height,
            ),
            pygame.SRCALPHA,
        )

        movement = math.sin(
            self.timer * 0.65
        ) * width * 0.06

        pygame.draw.polygon(
            beams,
            (70, 140, 255, 28),
            [
                (
                    width * 0.18 + movement,
                    0,
                ),
                (
                    width * 0.29 + movement,
                    0,
                ),
                (
                    width * 0.59 + movement,
                    height,
                ),
                (
                    width * 0.40 + movement,
                    height,
                ),
            ],
        )

        pygame.draw.polygon(
            beams,
            (255, 190, 70, 24),
            [
                (
                    width * 0.80 - movement,
                    0,
                ),
                (
                    width * 0.92 - movement,
                    0,
                ),
                (
                    width * 0.72 - movement,
                    height,
                ),
                (
                    width * 0.53 - movement,
                    height,
                ),
            ],
        )

        screen.blit(
            beams,
            (
                0,
                0,
            ),
        )

        self.drawstadiumlights(
            screen,
            width,
            height,
        )

    def drawstadiumlights(
        self,
        screen,
        width,
        height,
    ):
        for lightx in (
            width * 0.06,
            width * 0.94,
        ):
            pygame.draw.rect(
                screen,
                (40, 48, 62),
                (
                    lightx - 55,
                    height * 0.07,
                    110,
                    25,
                ),
                border_radius=5,
            )

            for row in range(2):
                for column in range(6):
                    pygame.draw.circle(
                        screen,
                        (255, 249, 215),
                        (
                            int(
                                lightx
                                - 42
                                + column * 17
                            ),
                            int(
                                height * 0.085
                                + row * 9
                            ),
                        ),
                        5,
                    )

    def drawtitle(
        self,
        screen,
        width,
        height,
    ):
        titlex = int(width * 0.055)
        titley = int(height * 0.035)

        shadow = self.titlefont.render(
            "DIAMOND DYNASTY",
            True,
            BLACK,
        )

        title = self.titlefont.render(
            "DIAMOND DYNASTY",
            True,
            GOLD,
        )

        screen.blit(
            shadow,
            (
                titlex + 5,
                titley + 5,
            ),
        )

        screen.blit(
            title,
            (
                titlex,
                titley,
            ),
        )

        legends = self.legendsfont.render(
            "LEGENDS",
            True,
            WHITE,
        )

        screen.blit(
            legends,
            (
                titlex,
                titley + 76,
            ),
        )

        subtitle = self.smallfont.render(
            "FEATURING COVER ATHLETE • SHIVEN STORM",
            True,
            GRAY,
        )

        screen.blit(
            subtitle,
            (
                titlex + 5,
                titley + 145,
            ),
        )

        teamtext = self.teamfont.render(
            "SEATTLE SEA DRAGONS",
            True,
            TEAL,
        )

        screen.blit(
            teamtext,
            (
                titlex + 5,
                titley + 172,
            ),
        )

        bestteam = self.smallfont.render(
            "THE #1 TEAM IN THE LEAGUE",
            True,
            GOLD,
        )

        screen.blit(
            bestteam,
            (
                titlex + 5,
                titley + 203,
            ),
        )

    def drawmenu(
        self,
        screen,
        width,
        height,
    ):
        buttonx = int(width * 0.055)
        buttony = int(height * 0.355)

        buttonwidth = int(width * 0.34)
        buttonheight = int(height * 0.068)
        spacing = int(height * 0.079)

        pulse = (
            math.sin(self.timer * 4)
            + 1
        ) / 2

        for index, option in enumerate(
            self.options
        ):
            y = buttony + index * spacing

            rect = pygame.Rect(
                buttonx,
                y,
                buttonwidth,
                buttonheight,
            )

            selected = (
                index == self.selected
            )

            if selected:
                fillcolor = (
                    38,
                    int(120 + pulse * 25),
                    210,
                )

                bordercolor = GOLD
                borderwidth = 4

            else:
                fillcolor = (
                    7,
                    27,
                    53,
                )

                bordercolor = (
                    69,
                    94,
                    125,
                )

                borderwidth = 2

            # Button shadow.
            shadowrect = rect.move(
                6,
                6,
            )

            pygame.draw.rect(
                screen,
                (0, 0, 0),
                shadowrect,
                border_radius=11,
            )

            pygame.draw.rect(
                screen,
                fillcolor,
                rect,
                border_radius=11,
            )

            pygame.draw.rect(
                screen,
                bordercolor,
                rect,
                width=borderwidth,
                border_radius=11,
            )

            # Small icon box.
            iconrect = pygame.Rect(
                rect.x + 13,
                rect.y + 9,
                rect.height - 18,
                rect.height - 18,
            )

            pygame.draw.rect(
                screen,
                (
                    4,
                    17,
                    37,
                ),
                iconrect,
                border_radius=8,
            )

            pygame.draw.rect(
                screen,
                (
                    GOLD
                    if selected
                    else GRAY
                ),
                iconrect,
                width=2,
                border_radius=8,
            )

            self.drawmenuicon(
                screen,
                option,
                iconrect,
                selected,
            )

            text = self.buttonfont.render(
                option,
                True,
                (
                    NAVY
                    if selected
                    else WHITE
                ),
            )

            textrect = text.get_rect(
                centery=rect.centery,
            )

            textrect.x = (
                iconrect.right + 22
            )

            screen.blit(
                text,
                textrect,
            )

    def drawmenuicon(
        self,
        screen,
        option,
        rect,
        selected,
    ):
        color = (
            GOLD
            if selected
            else WHITE
        )

        center = rect.center

        if option == "QUICK PLAY":
            pygame.draw.polygon(
                screen,
                color,
                [
                    (
                        center[0],
                        rect.y + 8,
                    ),
                    (
                        rect.right - 8,
                        center[1],
                    ),
                    (
                        center[0],
                        rect.bottom - 8,
                    ),
                    (
                        rect.x + 8,
                        center[1],
                    ),
                ],
                width=3,
            )

        elif option == "SEASON MODE":
            pygame.draw.circle(
                screen,
                color,
                center,
                rect.width // 4,
                width=3,
            )

        elif option == "CAREER MODE":
            pygame.draw.circle(
                screen,
                color,
                (
                    center[0],
                    center[1] - 7,
                ),
                7,
            )

            pygame.draw.arc(
                screen,
                color,
                (
                    center[0] - 14,
                    center[1],
                    28,
                    18,
                ),
                math.pi,
                math.pi * 2,
                3,
            )

        elif option == "PACK MODE":
            pygame.draw.rect(
                screen,
                color,
                (
                    center[0] - 11,
                    center[1] - 14,
                    22,
                    28,
                ),
                width=3,
            )

        elif option == "ONLINE MODE":
            pygame.draw.circle(
                screen,
                color,
                center,
                14,
                width=3,
            )

            pygame.draw.line(
                screen,
                color,
                (
                    center[0] - 14,
                    center[1],
                ),
                (
                    center[0] + 14,
                    center[1],
                ),
                2,
            )

        elif option == "SETTINGS":
            pygame.draw.circle(
                screen,
                color,
                center,
                13,
                width=4,
            )

            pygame.draw.circle(
                screen,
                color,
                center,
                4,
            )

        elif option == "EXIT":
            pygame.draw.rect(
                screen,
                color,
                (
                    center[0] - 12,
                    center[1] - 13,
                    20,
                    26,
                ),
                width=3,
            )

            pygame.draw.line(
                screen,
                color,
                (
                    center[0] - 2,
                    center[1],
                ),
                (
                    center[0] + 14,
                    center[1],
                ),
                3,
            )

    def drawshivenstorm(
        self,
        screen,
        width,
        height,
    ):
        # Make the cover athlete huge.
        centerx = int(width * 0.73)
        groundy = int(height * 0.93)

        breathing = math.sin(
            self.timer * 2
        ) * height * 0.005

        bodytop = int(
            height * 0.29
            + breathing
        )

        # Player glow.
        glow = pygame.Surface(
            (
                width,
                height,
            ),
            pygame.SRCALPHA,
        )

        pygame.draw.circle(
            glow,
            (30, 130, 215, 42),
            (
                centerx,
                int(height * 0.51),
            ),
            int(height * 0.40),
        )

        screen.blit(
            glow,
            (
                0,
                0,
            ),
        )

        # Shadow.
        pygame.draw.ellipse(
            screen,
            (0, 0, 0),
            (
                centerx - width * 0.10,
                groundy - 10,
                width * 0.20,
                height * 0.04,
            ),
        )

        # Back leg.
        pygame.draw.line(
            screen,
            WHITE,
            (
                centerx + 28,
                bodytop + 315,
            ),
            (
                centerx + 76,
                groundy,
            ),
            int(width * 0.026),
        )

        # Front leg.
        pygame.draw.line(
            screen,
            WHITE,
            (
                centerx - 28,
                bodytop + 315,
            ),
            (
                centerx - 88,
                groundy,
            ),
            int(width * 0.029),
        )

        # Cleats.
        pygame.draw.ellipse(
            screen,
            (
                8,
                13,
                20,
            ),
            (
                centerx - 125,
                groundy - 4,
                85,
                26,
            ),
        )

        pygame.draw.ellipse(
            screen,
            (
                8,
                13,
                20,
            ),
            (
                centerx + 42,
                groundy - 4,
                85,
                26,
            ),
        )

        # Jersey body.
        jerseyrect = pygame.Rect(
            centerx - 105,
            bodytop + 115,
            210,
            235,
        )

        pygame.draw.rect(
            screen,
            (
                5,
                34,
                74,
            ),
            jerseyrect,
            border_radius=35,
        )

        # Jersey teal/gold accents.
        pygame.draw.line(
            screen,
            TEAL,
            (
                centerx,
                bodytop + 120,
            ),
            (
                centerx,
                bodytop + 340,
            ),
            5,
        )

        pygame.draw.line(
            screen,
            GOLD,
            (
                centerx - 90,
                bodytop + 160,
            ),
            (
                centerx + 90,
                bodytop + 160,
            ),
            5,
        )

        # Head.
        pygame.draw.circle(
            screen,
            (
                205,
                154,
                112,
            ),
            (
                centerx,
                bodytop + 62,
            ),
            62,
        )

        # Helmet.
        pygame.draw.arc(
            screen,
            (
                3,
                23,
                55,
            ),
            (
                centerx - 68,
                bodytop - 10,
                136,
                108,
            ),
            math.pi,
            math.pi * 2,
            30,
        )

        pygame.draw.rect(
            screen,
            (
                3,
                23,
                55,
            ),
            (
                centerx - 72,
                bodytop + 40,
                142,
                21,
            ),
            border_radius=8,
        )

        # Helmet logo.
        pygame.draw.circle(
            screen,
            TEAL,
            (
                centerx - 18,
                bodytop + 10,
            ),
            18,
            width=4,
        )

        # Eye black.
        pygame.draw.line(
            screen,
            (
                15,
                15,
                15,
            ),
            (
                centerx - 45,
                bodytop + 67,
            ),
            (
                centerx - 15,
                bodytop + 71,
            ),
            8,
        )

        # Arms in batting stance.
        pygame.draw.line(
            screen,
            (
                5,
                34,
                74,
            ),
            (
                centerx - 76,
                bodytop + 170,
            ),
            (
                centerx - 168,
                bodytop + 245,
            ),
            int(width * 0.026),
        )

        pygame.draw.line(
            screen,
            (
                5,
                34,
                74,
            ),
            (
                centerx + 77,
                bodytop + 170,
            ),
            (
                centerx + 145,
                bodytop + 93,
            ),
            int(width * 0.026),
        )

        # Gold batting gloves.
        pygame.draw.circle(
            screen,
            GOLD,
            (
                centerx + 145,
                bodytop + 93,
            ),
            20,
        )

        pygame.draw.circle(
            screen,
            GOLD,
            (
                centerx + 122,
                bodytop + 113,
            ),
            20,
        )

        # Bat with slight animation.
        batangle = (
            math.sin(self.timer * 1.4)
            * 0.035
        )

        batstart = pygame.Vector2(
            centerx + 142,
            bodytop + 96,
        )

        batdirection = pygame.Vector2(
            88,
            -285,
        ).rotate_rad(
            batangle
        )

        batend = (
            batstart
            + batdirection
        )

        pygame.draw.line(
            screen,
            (
                185,
                126,
                69,
            ),
            batstart,
            batend,
            int(width * 0.014),
        )

        pygame.draw.line(
            screen,
            GOLD,
            batstart,
            batend,
            3,
        )

        # Number.
        number = self.legendsfont.render(
            "18",
            True,
            GOLD,
        )

        numberrect = number.get_rect(
            center=(
                centerx,
                bodytop + 246,
            )
        )

        screen.blit(
            number,
            numberrect,
        )

        # Team name across jersey.
        seattle = self.smallfont.render(
            "SEA DRAGONS",
            True,
            WHITE,
        )

        seattlerect = seattle.get_rect(
            center=(
                centerx,
                bodytop + 184,
            )
        )

        screen.blit(
            seattle,
            seattlerect,
        )

        # Athlete name card.
        name = self.namefont.render(
            "SHIVEN STORM",
            True,
            WHITE,
        )

        namerect = name.get_rect(
            center=(
                centerx,
                height * 0.84,
            )
        )

        pygame.draw.rect(
            screen,
            (
                3,
                15,
                34,
            ),
            (
                namerect.x - 25,
                namerect.y - 9,
                namerect.width + 50,
                namerect.height + 18,
            ),
            border_radius=12,
        )

        pygame.draw.rect(
            screen,
            GOLD,
            (
                namerect.x - 25,
                namerect.y - 9,
                namerect.width + 50,
                namerect.height + 18,
            ),
            width=3,
            border_radius=12,
        )

        screen.blit(
            name,
            namerect,
        )

        info = self.smallfont.render(
            "SEATTLE SEA DRAGONS • #18 • HITTER / PITCHER",
            True,
            TEAL,
        )

        inforect = info.get_rect(
            center=(
                centerx,
                height * 0.895,
            )
        )

        screen.blit(
            info,
            inforect,
        )

    def drawfooter(
        self,
        screen,
        width,
        height,
    ):
        footerrect = pygame.Rect(
            0,
            height - 42,
            width,
            42,
        )

        pygame.draw.rect(
            screen,
            (
                2,
                10,
                24,
            ),
            footerrect,
        )

        controls = self.smallfont.render(
            "W / S OR ARROWS: NAVIGATE     ENTER: SELECT     ESC: EXIT",
            True,
            WHITE,
        )

        screen.blit(
            controls,
            (
                25,
                height - 30,
            ),
        )

        ranking = self.smallfont.render(
            "SEATTLE SEA DRAGONS • LEAGUE RANK: #1",
            True,
            GOLD,
        )

        screen.blit(
            ranking,
            (
                width
                - ranking.get_width()
                - 25,
                height - 30,
            ),
        )