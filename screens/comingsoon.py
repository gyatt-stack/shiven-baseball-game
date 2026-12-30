"""Generic polished coming-soon screen for future Diamond Dynasty Legends features."""

import pygame


class ComingSoonScreen:
    def __init__(self, game):
        self.game = game
        self.titlefont = pygame.font.SysFont("arialblack", 58, bold=True)
        self.headerfont = pygame.font.SysFont("arialblack", 30, bold=True)
        self.bodyfont = pygame.font.SysFont("arial", 22, bold=True)
        self.smallfont = pygame.font.SysFont("arial", 18, bold=True)

    def handleevent(self, event):
        if event.type != pygame.KEYDOWN:
            return

        if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
            self.game.changescreen("mainmenu")

    def update(self, deltatime):
        pass

    def draw(self, screen):
        width, height = screen.get_size()
        screen.fill((3, 14, 35))

        panel = pygame.Rect(width * 0.14, height * 0.16, width * 0.72, height * 0.68)
        pygame.draw.rect(screen, (8, 27, 54), panel, border_radius=24)
        pygame.draw.rect(screen, (245, 190, 45), panel, width=4, border_radius=24)

        title = self.game.gamedata.get("comingsoon_title", "COMING SOON")
        subtitle = self.game.gamedata.get(
            "comingsoon_subtitle",
            "This experience is being polished for the next update.",
        )
        body = self.game.gamedata.get(
            "comingsoon_body",
            "The core game is now playable, and this feature is being expanded with deeper systems and richer presentation.",
        )

        title_text = self.titlefont.render(title, True, (245, 247, 250))
        screen.blit(title_text, title_text.get_rect(center=(width // 2, int(height * 0.24))))

        sub_text = self.headerfont.render(subtitle, True, (35, 190, 185))
        screen.blit(sub_text, sub_text.get_rect(center=(width // 2, int(height * 0.34))))

        body_text = self.bodyfont.render(body, True, (225, 233, 245))
        body_rect = body_text.get_rect(center=(width // 2, int(height * 0.48)))
        screen.blit(body_text, body_rect)

        hint = self.smallfont.render("Press ENTER, SPACE, or ESC to return to the main menu", True, (245, 190, 45))
        screen.blit(hint, hint.get_rect(center=(width // 2, int(height * 0.62))))

        footer = self.smallfont.render("Diamond Dynasty Legends — polished demo build", True, (180, 192, 208))
        screen.blit(footer, footer.get_rect(center=(width // 2, int(height * 0.72))))
