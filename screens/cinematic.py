"""
Opening cinematic for Diamond Dynasty Legends.
"""

import math

import pygame

from settings import HEIGHT, WIDTH


class CinematicScreen:
    def __init__(self, game):
        self.game = game
        self.timer = 0.0
        self.duration = 7.0
        self.finished = False

        self.titlefont = pygame.font.SysFont(
            "arial",
            62,
            bold=True,
        )

        self.subtitlefont = pygame.font.SysFont(
            "arial",
            25,
            bold=True,
        )

        self.namefont = pygame.font.SysFont(
            "arial",
            38,
            bold=True,
        )

        self.smallfont = pygame.font.SysFont(
            "arial",
            17,
        )

    def handleevent(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (
                pygame.K_SPACE,
                pygame.K_RETURN,
                pygame.K_ESCAPE,
            ):
                self.finish()

    def update(self, deltatime):
        self.timer += deltatime

        if self.timer >= self.duration:
            self.finish()

    def finish(self):
        if self.finished:
            return

        self.finished = True
        self.game.changescreen("mainmenu")

    def getalpha(
        self,
        starttime,
        fadetime=1.0,
    ):
        progress = (
            self.timer - starttime
        ) / fadetime

        return max(
            0,
            min(
                255,
                int(progress * 255),
            ),
        )

    def drawstadium(self, screen):
        screen.fill((3, 8, 18))

        pygame.draw.rect(
            screen,
            (11, 25, 45),
            (0, HEIGHT * 0.50, WIDTH, HEIGHT * 0.50),
        )

        fieldcenter = (
            WIDTH // 2,
            HEIGHT + 110,
        )

        pygame.draw.circle(
            screen,
            (28, 105, 52),
            fieldcenter,
            620,
        )

        pygame.draw.circle(
            screen,
            (35, 135, 62),
            fieldcenter,
            505,
            width=55,
        )

        crowdrect = pygame.Rect(
            0,
            HEIGHT * 0.42,
            WIDTH,
            105,
        )

        pygame.draw.rect(
            screen,
            (20, 31, 48),
            crowdrect,
        )

        for row in range(5):
            for column in range(48):
                x = 12 + column * 28
                y = int(HEIGHT * 0.44) + row * 18

                colors = [
                    (230, 230, 235),
                    (40, 110, 220),
                    (220, 55, 65),
                    (245, 190, 50),
                ]

                color = colors[
                    (row + column) % len(colors)
                ]

                pygame.draw.circle(
                    screen,
                    color,
                    (x, y),
                    3,
                )

        self.drawlights(screen)
        self.drawdiamond(screen)

    def drawlights(self, screen):
        lightsurface = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA,
        )

        leftmovement = (
            math.sin(self.timer * 0.8)
            * 130
        )

        rightmovement = (
            math.cos(self.timer * 0.75)
            * 130
        )

        pygame.draw.polygon(
            lightsurface,
            (70, 130, 255, 42),
            [
                (
                    100 + leftmovement,
                    0,
                ),
                (
                    260 + leftmovement,
                    0,
                ),
                (
                    620 + leftmovement,
                    HEIGHT,
                ),
                (
                    260 + leftmovement,
                    HEIGHT,
                ),
            ],
        )

        pygame.draw.polygon(
            lightsurface,
            (255, 185, 60, 34),
            [
                (
                    WIDTH - 260 + rightmovement,
                    0,
                ),
                (
                    WIDTH - 100 + rightmovement,
                    0,
                ),
                (
                    WIDTH - 260 + rightmovement,
                    HEIGHT,
                ),
                (
                    WIDTH - 620 + rightmovement,
                    HEIGHT,
                ),
            ],
        )

        screen.blit(
            lightsurface,
            (0, 0),
        )

        for x in (
            110,
            WIDTH - 110,
        ):
            pygame.draw.rect(
                screen,
                (45, 52, 63),
                (x - 44, 60, 88, 18),
            )

            for lightindex in range(5):
                pygame.draw.circle(
                    screen,
                    (255, 246, 205),
                    (
                        x - 32
                        + lightindex * 16,
                        69,
                    ),
                    6,
                )

    def drawdiamond(self, screen):
        centerx = WIDTH // 2
        centery = HEIGHT - 102

        diamond = [
            (centerx, centery + 85),
            (centerx + 105, centery),
            (centerx, centery - 85),
            (centerx - 105, centery),
        ]

        pygame.draw.polygon(
            screen,
            (165, 120, 75),
            diamond,
        )

        pygame.draw.lines(
            screen,
            (245, 245, 245),
            True,
            diamond,
            3,
        )

        for point in diamond[:3]:
            pygame.draw.rect(
                screen,
                (250, 250, 250),
                (
                    point[0] - 7,
                    point[1] - 7,
                    14,
                    14,
                ),
            )

    def drawbaseball(self, screen):
        if self.timer < 0.6:
            return

        progress = min(
            1.0,
            (self.timer - 0.6) / 2.2,
        )

        ballx = int(
            -100
            + progress * (WIDTH + 200)
        )

        bally = int(
            HEIGHT * 0.38
            - math.sin(progress * math.pi)
            * 150
        )

        radius = int(
            18 + progress * 23
        )

        pygame.draw.circle(
            screen,
            (245, 245, 240),
            (ballx, bally),
            radius,
        )

        pygame.draw.arc(
            screen,
            (205, 40, 55),
            (
                ballx - radius,
                bally - radius,
                radius * 2,
                radius * 2,
            ),
            -1.0,
            1.0,
            3,
        )

        pygame.draw.arc(
            screen,
            (205, 40, 55),
            (
                ballx - radius,
                bally - radius,
                radius * 2,
                radius * 2,
            ),
            2.1,
            4.1,
            3,
        )

    def drawshivenstorm(self, screen):
        if self.timer < 2.5:
            return

        alpha = self.getalpha(
            2.5,
            1.2,
        )

        playersurface = pygame.Surface(
            (330, 480),
            pygame.SRCALPHA,
        )

        centerx = 165

        pygame.draw.ellipse(
            playersurface,
            (0, 0, 0, 90),
            (68, 430, 195, 30),
        )

        pygame.draw.line(
            playersurface,
            (245, 245, 245, alpha),
            (132, 300),
            (112, 430),
            25,
        )

        pygame.draw.line(
            playersurface,
            (245, 245, 245, alpha),
            (195, 300),
            (218, 430),
            25,
        )

        pygame.draw.rect(
            playersurface,
            (8, 38, 76, alpha),
            (100, 140, 130, 175),
            border_radius=26,
        )

        pygame.draw.line(
            playersurface,
            (228, 182, 48, alpha),
            (165, 150),
            (165, 305),
            5,
        )

        pygame.draw.circle(
            playersurface,
            (212, 166, 125, alpha),
            (165, 102),
            47,
        )

        pygame.draw.arc(
            playersurface,
            (6, 24, 54, alpha),
            (112, 48, 106, 82),
            math.pi,
            math.pi * 2,
            23,
        )

        pygame.draw.line(
            playersurface,
            (8, 38, 76, alpha),
            (110, 175),
            (48, 253),
            24,
        )

        pygame.draw.line(
            playersurface,
            (8, 38, 76, alpha),
            (220, 175),
            (270, 245),
            24,
        )

        pygame.draw.line(
            playersurface,
            (178, 122, 63, alpha),
            (258, 243),
            (310, 90),
            14,
        )

        number = self.namefont.render(
            "18",
            True,
            (235, 190, 55),
        )

        number.set_alpha(alpha)

        numberrect = number.get_rect(
            center=(165, 230)
        )

        playersurface.blit(
            number,
            numberrect,
        )

        screen.blit(
            playersurface,
            (
                WIDTH // 2 - 165,
                HEIGHT - 490,
            ),
        )

    def drawtext(self, screen):
        titlealpha = self.getalpha(
            3.3,
            1.1,
        )

        title = self.titlefont.render(
            "DIAMOND DYNASTY",
            True,
            (245, 192, 49),
        )

        title.set_alpha(titlealpha)

        legends = self.titlefont.render(
            "LEGENDS",
            True,
            (245, 247, 250),
        )

        legends.set_alpha(titlealpha)

        titleposition = title.get_rect(
            center=(
                WIDTH // 2,
                115,
            )
        )

        legendsposition = legends.get_rect(
            center=(
                WIDTH // 2,
                181,
            )
        )

        screen.blit(
            title,
            titleposition,
        )

        screen.blit(
            legends,
            legendsposition,
        )

        if self.timer >= 4.5:
            namealpha = self.getalpha(
                4.5,
                0.8,
            )

            name = self.namefont.render(
                "SHIVEN STORM",
                True,
                (245, 195, 55),
            )

            name.set_alpha(namealpha)

            namerect = name.get_rect(
                center=(
                    WIDTH // 2,
                    HEIGHT - 82,
                )
            )

            screen.blit(
                name,
                namerect,
            )

        skip = self.smallfont.render(
            "SPACE TO SKIP",
            True,
            (145, 155, 170),
        )

        screen.blit(
            skip,
            (
                WIDTH - skip.get_width() - 24,
                HEIGHT - 30,
            ),
        )

    def draw(self, screen):
        self.drawstadium(screen)
        self.drawbaseball(screen)
        self.drawshivenstorm(screen)
        self.drawtext(screen)