'''Difficulty selection screen.'''

import pygame


class DifficultyScreen:
    def __init__(self, game):
        self.game = game
        self.options = ["ROOKIE", "VETERAN", "ALL-STAR", "LEGEND"]
        self.selected = 1

        self.titlefont = pygame.font.SysFont("arialblack", 54, bold=True)
        self.buttonfont = pygame.font.SysFont("arial", 28, bold=True)
        self.smallfont = pygame.font.SysFont("arial", 17, bold=True)

    def handleevent(self, event):
        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_ESCAPE:
            self.game.changescreen("teamselect")

        elif event.key in (pygame.K_UP, pygame.K_w):
            self.selected = (self.selected - 1) % len(self.options)

        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected = (self.selected + 1) % len(self.options)

        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.game.gamedata["difficulty"] = self.options[self.selected]
            self.game.screens["quickplay"].resetgame()
            self.game.changescreen("quickplay")

    def update(self, deltatime):
        pass

    def draw(self, screen):
        width, height = screen.get_size()
        screen.fill((3, 14, 35))

        title = self.titlefont.render(
            "SELECT DIFFICULTY",
            True,
            (245, 247, 250),
        )
        screen.blit(title, title.get_rect(center=(width // 2, 90)))

        descriptions = {
            "ROOKIE": "Slower pitches and easier contact",
            "VETERAN": "Balanced and realistic",
            "ALL-STAR": "Faster pitches and stronger CPU",
            "LEGEND": "Very fast pitches and elite CPU",
        }

        starty = int(height * 0.27)

        for index, option in enumerate(self.options):
            selected = index == self.selected
            rect = pygame.Rect(
                width // 2 - 260,
                starty + index * 92,
                520,
                70,
            )

            pygame.draw.rect(
                screen,
                (30, 108, 195) if selected else (9, 30, 58),
                rect,
                border_radius=12,
            )
            pygame.draw.rect(
                screen,
                (245, 190, 45) if selected else (75, 95, 120),
                rect,
                width=4 if selected else 2,
                border_radius=12,
            )

            name = self.buttonfont.render(option, True, (245, 247, 250))
            desc = self.smallfont.render(
                descriptions[option],
                True,
                (175, 188, 205),
            )

            screen.blit(name, (rect.x + 22, rect.y + 9))
            screen.blit(desc, (rect.x + 22, rect.y + 42))
