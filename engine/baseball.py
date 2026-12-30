'''Baseball movement with proper stopping distances.'''

import pygame


class Baseball:
    def __init__(self, position):
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2()
        self.radius = 8
        self.active = False
        self.mode = "IDLE"
        self.height = 0.0
        self.heightvelocity = 0.0
        self.distanceleft = 0.0

    def reset(self, position):
        self.position = pygame.Vector2(position)
        self.velocity.update(0, 0)
        self.active = False
        self.mode = "IDLE"
        self.height = 0.0
        self.heightvelocity = 0.0
        self.distanceleft = 0.0

    def pitch(self, start, target, speed):
        self.reset(start)
        direction = pygame.Vector2(target) - self.position

        if direction.length() > 0:
            direction = direction.normalize()

        self.velocity = direction * speed
        self.active = True
        self.mode = "PITCH"

    def hit(self, start, direction, speed, heightvelocity, distance):
        self.reset(start)
        direction = pygame.Vector2(direction)

        if direction.length() > 0:
            direction = direction.normalize()

        self.velocity = direction * speed
        self.active = True
        self.mode = "HIT"
        self.height = 4.0
        self.heightvelocity = heightvelocity
        self.distanceleft = distance

    def update(self, deltatime):
        if not self.active:
            return

        movement = self.velocity * deltatime

        if self.mode == "HIT":
            movedistance = movement.length()

            if movedistance >= self.distanceleft:
                if movedistance > 0:
                    movement.scale_to_length(self.distanceleft)

                self.position += movement
                self.velocity.update(0, 0)
                self.height = 0
                self.active = False
                return

            self.distanceleft -= movedistance
            self.height += self.heightvelocity * deltatime
            self.heightvelocity -= 320 * deltatime
            self.height = max(0, self.height)

        self.position += movement

    def draw(self, screen):
        drawy = int(self.position.y - self.height * 0.20)

        pygame.draw.circle(
            screen,
            (20, 20, 22),
            (int(self.position.x) + 3, drawy + 3),
            self.radius + 2,
        )

        pygame.draw.circle(
            screen,
            (248, 248, 244),
            (int(self.position.x), drawy),
            self.radius,
        )
