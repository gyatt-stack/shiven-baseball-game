'''Gameplay with batter card, PCI, player stats, and home-run celebration.'''

import random
import pygame

from data.players import gethitters
from engine.baseball import Baseball


WHITE = (245, 247, 250)
GOLD = (245, 190, 45)
NAVY = (3, 14, 35)
GREEN = (24, 112, 58)
LIGHTGREEN = (38, 142, 72)
DIRT = (164, 112, 72)


RULES = {
    "ROOKIE": {
        "pitchduration": 1.18,
        "contactbonus": 0.24,
        "cpucontact": 0.52,
        "pciradius": 58,
    },
    "VETERAN": {
        "pitchduration": 0.96,
        "contactbonus": 0.08,
        "cpucontact": 0.66,
        "pciradius": 46,
    },
    "ALL-STAR": {
        "pitchduration": 0.78,
        "contactbonus": -0.06,
        "cpucontact": 0.78,
        "pciradius": 36,
    },
    "LEGEND": {
        "pitchduration": 0.63,
        "contactbonus": -0.18,
        "cpucontact": 0.88,
        "pciradius": 28,
    },
}


class Gameplay:
    def __init__(self, userteam, cputeam, difficulty):
        self.userteam = userteam
        self.cputeam = cputeam
        self.difficulty = difficulty
        self.rules = RULES.get(
            difficulty,
            RULES["VETERAN"],
        )

        self.width = 1280
        self.height = 720

        self.half = "TOP"
        self.inning = 1
        self.outs = 0
        self.strikes = 0
        self.balls = 0

        self.userscore = 0
        self.cpuscore = 0

        self.userbatterindex = 0
        self.cpubatterindex = 0
        self.runners = {1: None, 2: None, 3: None}

        self.state = "READY"
        self.message = "Press SPACE to begin"
        self.finished = False

        self.aimx = 0
        self.aimy = -55
        self.pitchtimer = 0.0
        self.pitchduration = self.rules["pitchduration"]
        self.cpucontactresolved = False

        self.homeruntimer = 0.0
        self.homerunduration = 2.8
        self.homerunplayer = None
        self.homerunruns = 0

        self.updategeometry(
            self.width,
            self.height,
        )

        self.ball = Baseball(
            self.pitcher
        )

        self.bigfont = pygame.font.SysFont(
            "arialblack",
            28,
            bold=True,
        )
        self.titlefont = pygame.font.SysFont(
            "arialblack",
            52,
            bold=True,
        )
        self.normalfont = pygame.font.SysFont(
            "arial",
            18,
            bold=True,
        )
        self.smallfont = pygame.font.SysFont(
            "arial",
            14,
            bold=True,
        )

        self.userstats = self.createstats(
            gethitters(
                self.userteam["abbr"]
            )
        )

        self.cpustats = self.createstats(
            gethitters(
                self.cputeam["abbr"]
            )
        )

    def createstats(self, hitters):
        stats = []

        for player in hitters:
            stats.append(
                {
                    "name": player.get(
                        "name",
                        "Player",
                    ),
                    "position": player.get(
                        "position",
                        "",
                    ),
                    "ab": 0,
                    "h": 0,
                    "hr": 0,
                    "rbi": 0,
                    "r": 0,
                    "double": 0,
                    "triple": 0,
                    "so": 0,
                }
            )

        return stats

    def updategeometry(self, width, height):
        self.width = width
        self.height = height

        centerx = width * 0.50

        self.homeplate = pygame.Vector2(
            centerx,
            height * 0.84,
        )
        self.pitcher = pygame.Vector2(
            centerx,
            height * 0.57,
        )
        self.firstbase = pygame.Vector2(
            centerx + width * 0.14,
            height * 0.69,
        )
        self.secondbase = pygame.Vector2(
            centerx,
            height * 0.49,
        )
        self.thirdbase = pygame.Vector2(
            centerx - width * 0.14,
            height * 0.69,
        )

        self.fielders = [
            ("P", self.pitcher.copy()),
            (
                "C",
                self.homeplate
                + pygame.Vector2(
                    0,
                    height * 0.055,
                ),
            ),
            (
                "1B",
                self.firstbase
                + pygame.Vector2(
                    width * 0.028,
                    -height * 0.025,
                ),
            ),
            (
                "2B",
                pygame.Vector2(
                    centerx + width * 0.07,
                    height * 0.51,
                ),
            ),
            (
                "SS",
                pygame.Vector2(
                    centerx - width * 0.07,
                    height * 0.51,
                ),
            ),
            (
                "3B",
                self.thirdbase
                + pygame.Vector2(
                    -width * 0.028,
                    -height * 0.025,
                ),
            ),
            (
                "LF",
                pygame.Vector2(
                    centerx - width * 0.22,
                    height * 0.29,
                ),
            ),
            (
                "CF",
                pygame.Vector2(
                    centerx,
                    height * 0.20,
                ),
            ),
            (
                "RF",
                pygame.Vector2(
                    centerx + width * 0.22,
                    height * 0.29,
                ),
            ),
        ]

    def userisbatting(self):
        return self.half == "TOP"

    def gethitters(self):
        return gethitters(
            self.userteam["abbr"]
            if self.userisbatting()
            else self.cputeam["abbr"]
        )

    def getbatterindex(self):
        return (
            self.userbatterindex
            if self.userisbatting()
            else self.cpubatterindex
        )

    def getbatter(self):
        hitters = self.gethitters()

        if not hitters:
            return {
                "name": "Batter",
                "position": "DH",
                "contact": 78,
                "power": 78,
                "speed": 78,
                "overall": 78,
            }

        return hitters[
            self.getbatterindex()
            % len(hitters)
        ]

    def getstatline(self, userbatting):
        stats = (
            self.userstats
            if userbatting
            else self.cpustats
        )

        if not stats:
            return None

        index = (
            self.userbatterindex
            if userbatting
            else self.cpubatterindex
        )

        return stats[
            index % len(stats)
        ]

    def handleevent(self, event):
        if event.type != pygame.KEYDOWN:
            return

        if event.key in (
            pygame.K_a,
            pygame.K_LEFT,
        ):
            self.aimx = max(
                -95,
                self.aimx - 16,
            )

        elif event.key in (
            pygame.K_d,
            pygame.K_RIGHT,
        ):
            self.aimx = min(
                95,
                self.aimx + 16,
            )

        elif event.key in (
            pygame.K_w,
            pygame.K_UP,
        ):
            self.aimy = max(
                -120,
                self.aimy - 14,
            )

        elif event.key in (
            pygame.K_s,
            pygame.K_DOWN,
        ):
            self.aimy = min(
                -15,
                self.aimy + 14,
            )

        elif event.key == pygame.K_SPACE:
            if self.state == "READY":
                self.startpitch()

            elif (
                self.state == "PITCHING"
                and self.userisbatting()
            ):
                self.userswing()

            elif self.state == "RESULT":
                self.nextplay()

    def startpitch(self):
        self.ball.reset(
            self.pitcher
        )

        target = (
            self.homeplate
            + pygame.Vector2(
                random.randint(-55, 55),
                random.randint(-95, -15),
            )
        )

        speed = (
            self.pitcher.distance_to(
                self.homeplate
            )
            / self.pitchduration
        )

        self.ball.pitch(
            self.pitcher,
            target,
            speed,
        )

        self.pitchtimer = 0.0
        self.cpucontactresolved = False
        self.state = "PITCHING"

        self.message = (
            "Pitch coming — move PCI and press SPACE"
            if self.userisbatting()
            else "CPU batter is ready"
        )

    def userswing(self):
        batter = self.getbatter()

        pcicenter = (
            self.homeplate
            + pygame.Vector2(
                self.aimx,
                self.aimy,
            )
        )

        distance = (
            self.ball.position
            - pcicenter
        ).length()

        timing = max(
            0.0,
            1.0
            - abs(
                self.pitchtimer
                - self.pitchduration * 0.80
            )
            / 0.38,
        )

        location = max(
            0.0,
            1.0
            - distance
            / (
                self.rules["pciradius"]
                * 2.2
            ),
        )

        chance = (
            0.20
            + batter.get(
                "contact",
                75,
            )
            / 260
            + timing * 0.26
            + location * 0.26
            + self.rules["contactbonus"]
        )

        if random.random() > min(
            0.96,
            max(
                0.06,
                chance,
            ),
        ):
            self.strikes += 1
            self.message = "Swing and miss"
            self.state = "RESULT"
            self.checkcount()
            return

        quality = (
            timing * 0.50
            + location * 0.35
            + batter.get(
                "contact",
                75,
            )
            / 100
            * 0.15
        )

        self.resolvehit(
            batter,
            quality,
            True,
        )

    def resolvecpubatting(self):
        if self.cpucontactresolved:
            return

        self.cpucontactresolved = True
        batter = self.getbatter()

        if random.random() > 0.84:
            self.strikes += 1
            self.message = "CPU takes a strike"
            self.state = "RESULT"
            self.checkcount()
            return

        chance = (
            self.rules["cpucontact"]
            + batter.get(
                "contact",
                75,
            )
            / 500
        )

        if random.random() > min(
            0.95,
            chance,
        ):
            self.strikes += 1
            self.message = "CPU swings and misses"
            self.state = "RESULT"
            self.checkcount()
            return

        self.resolvehit(
            batter,
            random.uniform(
                0.42,
                0.96,
            ),
            False,
        )

    def resolvehit(
        self,
        batter,
        quality,
        userbatting,
    ):
        statline = self.getstatline(
            userbatting
        )

        if statline is not None:
            statline["ab"] += 1

        power = batter.get(
            "power",
            75,
        )
        speed = batter.get(
            "speed",
            75,
        )

        homerunchance = min(
            0.40,
            0.035
            + max(
                0,
                power - 70,
            )
            * 0.005
            + max(
                0.0,
                quality - 0.72,
            )
            * 0.33,
        )

        if random.random() < homerunchance:
            runs = (
                1
                + sum(
                    runner is not None
                    for runner
                    in self.runners.values()
                )
            )

            if userbatting:
                self.userscore += runs
            else:
                self.cpuscore += runs

            if statline is not None:
                statline["h"] += 1
                statline["hr"] += 1
                statline["rbi"] += runs
                statline["r"] += 1

            self.runners = {
                1: None,
                2: None,
                3: None,
            }

            self.ball.hit(
                self.homeplate,
                (
                    random.uniform(
                        -0.35,
                        0.35,
                    ),
                    -1,
                ),
                self.width * 0.54,
                self.height * 0.46,
                self.height * 0.70,
            )

            self.homerunplayer = batter
            self.homerunruns = runs
            self.homeruntimer = 0.0
            self.message = "HOME RUN!"
            self.state = "HOMERUN"
            return

        if quality >= 0.82:
            bases = random.choices(
                [1, 2, 3],
                weights=[
                    28,
                    60,
                    12
                    if speed >= 85
                    else 5,
                ],
                k=1,
            )[0]

        elif quality >= 0.58:
            bases = random.choices(
                [1, 2, 3],
                weights=[
                    62,
                    34,
                    4,
                ],
                k=1,
            )[0]

        else:
            bases = random.choices(
                [1, 2],
                weights=[
                    88,
                    12,
                ],
                k=1,
            )[0]

        runs = self.advancerunners(
            bases,
            batter,
            userbatting,
        )

        if statline is not None:
            statline["h"] += 1
            statline["rbi"] += runs

            if bases == 2:
                statline["double"] += 1

            elif bases == 3:
                statline["triple"] += 1

        distance = {
            1: self.height * 0.20,
            2: self.height * 0.36,
            3: self.height * 0.52,
        }[bases]

        self.ball.hit(
            self.homeplate,
            (
                random.uniform(
                    -0.75,
                    0.75,
                ),
                -1,
            ),
            self.width * 0.39,
            self.height * 0.18,
            distance,
        )

        self.message = {
            1: "SINGLE!",
            2: "DOUBLE!",
            3: "TRIPLE!",
        }[bases]

        if not userbatting:
            self.message = (
                "CPU "
                + self.message
            )

        self.state = "BALLINPLAY"

    def advancerunners(
        self,
        bases,
        batter,
        userbatting,
    ):
        scored = 0
        old = dict(
            self.runners
        )

        self.runners = {
            1: None,
            2: None,
            3: None,
        }

        for base in (
            3,
            2,
            1,
        ):
            runner = old[base]

            if runner is None:
                continue

            destination = (
                base + bases
            )

            if destination >= 4:
                scored += 1
            else:
                self.runners[
                    destination
                ] = runner

        self.runners[bases] = batter

        if userbatting:
            self.userscore += scored
        else:
            self.cpuscore += scored

        return scored

    def update(self, deltatime):
        self.ball.update(
            deltatime
        )

        if self.state == "HOMERUN":
            self.homeruntimer += deltatime

            if (
                self.homeruntimer
                >= self.homerunduration
            ):
                self.state = "RESULT"
                self.message = (
                    "Home run celebration complete — press SPACE"
                )

            return

        if self.state == "PITCHING":
            self.pitchtimer += deltatime

            if (
                not self.userisbatting()
                and self.pitchtimer
                >= self.pitchduration * 0.72
            ):
                self.resolvecpubatting()
                return

            if (
                self.ball.position.y
                >= self.homeplate.y + 18
                or self.pitchtimer
                >= self.pitchduration + 0.25
            ):
                self.strikes += 1
                self.message = "Called strike"
                self.state = "RESULT"
                self.checkcount()

        elif (
            self.state == "BALLINPLAY"
            and not self.ball.active
        ):
            self.state = "RESULT"
            self.message += " — press SPACE"

    def checkcount(self):
        if self.strikes < 3:
            return

        statline = self.getstatline(
            self.userisbatting()
        )

        if statline is not None:
            statline["ab"] += 1
            statline["so"] += 1

        self.outs += 1
        self.strikes = 0
        self.balls = 0
        self.message = "STRIKEOUT"

        if self.outs >= 3:
            self.changesides()

    def changesides(self):
        self.outs = 0
        self.strikes = 0
        self.balls = 0

        self.runners = {
            1: None,
            2: None,
            3: None,
        }

        if self.half == "TOP":
            self.half = "BOTTOM"

        else:
            self.half = "TOP"
            self.inning += 1

            if (
                self.inning > 9
                and self.userscore
                != self.cpuscore
            ):
                self.finished = True
                return

        self.state = "RESULT"

        self.message = (
            "Bottom "
            + str(self.inning)
            if self.half == "BOTTOM"
            else "Top "
            + str(self.inning)
        )

    def nextplay(self):
        if self.finished:
            return

        if self.userisbatting():
            self.userbatterindex += 1
        else:
            self.cpubatterindex += 1

        self.ball.reset(
            self.pitcher
        )

        self.aimx = 0
        self.aimy = -55
        self.state = "READY"
        self.message = "Press SPACE for the next pitch"

    def boxscore(self):
        winner = (
            self.userteam["fullname"]
            if self.userscore > self.cpuscore
            else self.cputeam["fullname"]
        )

        return {
            "userteam": self.userteam["fullname"],
            "cputeam": self.cputeam["fullname"],
            "userruns": self.userscore,
            "cpuruns": self.cpuscore,
            "winner": winner,
            "userplayers": self.userstats,
            "cpuplayers": self.cpustats,
        }

    def draw(self, screen):
        self.updategeometry(
            *screen.get_size()
        )

        self.drawstadium(
            screen
        )

        self.drawplayers(
            screen
        )

        self.ball.draw(
            screen
        )

        self.drawscoreboard(
            screen
        )

        self.drawbattercard(
            screen
        )

        if self.userisbatting():
            self.drawpci(
                screen
            )

        if self.state == "HOMERUN":
            self.drawhomerunceleb(
                screen
            )

    def drawstadium(self, screen):
        screen.fill((2, 8, 18))
        width, height = self.width, self.height

        pygame.draw.ellipse(
            screen,
            (10, 20, 36),
            (width * 0.07, height * 0.02, width * 0.86, height * 0.42),
        )

        for row in range(6):
            for column in range(58):
                x = int(width * 0.10 + column * width * 0.014)
                y = int(height * 0.10 + row * height * 0.035)
                colors = [
                    (235, 235, 240),
                    (40, 110, 215),
                    (225, 60, 72),
                    (245, 190, 55),
                    (35, 190, 185),
                ]
                pygame.draw.circle(
                    screen,
                    colors[(row + column + pygame.time.get_ticks() // 450) % len(colors)],
                    (x, y),
                    2,
                )

        pygame.draw.ellipse(
            screen,
            (19, 101, 49),
            (width * 0.14, height * 0.07, width * 0.72, height * 0.98),
        )

        for index in range(10):
            x = int(width * 0.20 + index * width * 0.06)
            pygame.draw.rect(
                screen,
                (39, 132, 64) if index % 2 == 0 else (28, 115, 56),
                (x, height * 0.18, width * 0.06, height * 0.72),
            )

        pygame.draw.arc(
            screen,
            (145, 95, 58),
            (width * 0.16, height * 0.12, width * 0.68, height * 0.82),
            3.35,
            6.08,
            max(16, int(width * 0.013)),
        )

        pygame.draw.polygon(
            screen,
            DIRT,
            [self.homeplate, self.firstbase, self.secondbase, self.thirdbase],
        )

        pygame.draw.lines(
            screen,
            WHITE,
            True,
            [self.homeplate, self.firstbase, self.secondbase, self.thirdbase],
            4,
        )

        for base in (self.firstbase, self.secondbase, self.thirdbase):
            size = max(16, int(width * 0.012))
            pygame.draw.polygon(
                screen,
                WHITE,
                [
                    (base.x, base.y - size / 2),
                    (base.x + size / 2, base.y),
                    (base.x, base.y + size / 2),
                    (base.x - size / 2, base.y),
                ],
            )

        pygame.draw.circle(
            screen,
            (145, 96, 61),
            (int(self.pitcher.x), int(self.pitcher.y)),
            max(29, int(width * 0.023)),
        )

    def drawplayer(self, screen, position, team, label):
        primary = team.get("primary", (30, 80, 150))
        secondary = team.get("secondary", (120, 180, 230))
        accent = team.get("accent", WHITE)

        scale = max(1.0, self.width / 1280)
        x, y = int(position.x), int(position.y)
        bodyw = int(20 * scale)
        bodyh = int(30 * scale)

        pygame.draw.ellipse(
            screen,
            (0, 0, 0),
            (x - bodyw, y + bodyh * 0.55, bodyw * 2, 10),
        )

        pygame.draw.line(
            screen,
            secondary,
            (x - bodyw * 0.3, y + bodyh * 0.3),
            (x - bodyw * 0.55, y + bodyh),
            max(5, int(6 * scale)),
        )

        pygame.draw.line(
            screen,
            secondary,
            (x + bodyw * 0.3, y + bodyh * 0.3),
            (x + bodyw * 0.55, y + bodyh),
            max(5, int(6 * scale)),
        )

        jersey = pygame.Rect(
            x - bodyw,
            y - bodyh * 0.35,
            bodyw * 2,
            bodyh,
        )

        pygame.draw.ellipse(screen, primary, jersey)
        pygame.draw.ellipse(screen, secondary, jersey, width=3)

        pygame.draw.circle(
            screen,
            (205, 158, 116),
            (x, int(y - bodyh * 0.65)),
            int(9 * scale),
        )

        pygame.draw.arc(
            screen,
            primary,
            (x - 10, y - bodyh * 0.65 - 10, 20, 20),
            3.14,
            6.28,
            5,
        )

        caption = self.smallfont.render(label, True, accent)
        panel = caption.get_rect()
        panel.inflate_ip(12, 6)
        panel.center = (x, int(y + bodyh + 18))

        pygame.draw.rect(screen, (3, 14, 35), panel, border_radius=5)
        pygame.draw.rect(screen, accent, panel, width=1, border_radius=5)
        screen.blit(caption, caption.get_rect(center=panel.center))

    def drawplayers(self, screen):
        fieldteam = (
            self.cputeam
            if self.userisbatting()
            else self.userteam
        )

        batteam = (
            self.userteam
            if self.userisbatting()
            else self.cputeam
        )

        for label, position in self.fielders:
            self.drawplayer(
                screen,
                position,
                fieldteam,
                label,
            )

        self.drawplayer(
            screen,
            self.homeplate
            + pygame.Vector2(
                -38,
                -5,
            ),
            batteam,
            "BAT",
        )

        positions = {
            1: self.firstbase,
            2: self.secondbase,
            3: self.thirdbase,
        }

        for base, runner in self.runners.items():
            if runner is not None:
                shortname = runner.get(
                    "name",
                    "Runner",
                ).split()[0]

                self.drawplayer(
                    screen,
                    positions[base],
                    batteam,
                    "B"
                    + str(base)
                    + " "
                    + shortname[:5],
                )

    def drawscoreboard(self, screen):
        panel = pygame.Rect(
            20,
            20,
            760,
            130,
        )

        pygame.draw.rect(
            screen,
            NAVY,
            panel,
            border_radius=14,
        )

        pygame.draw.rect(
            screen,
            GOLD,
            panel,
            width=3,
            border_radius=14,
        )

        matchup = self.bigfont.render(
            self.userteam["fullname"]
            + " "
            + str(self.userscore)
            + "  -  "
            + self.cputeam["fullname"]
            + " "
            + str(self.cpuscore),
            True,
            WHITE,
        )

        screen.blit(
            matchup,
            (
                panel.x + 18,
                panel.y + 15,
            ),
        )

        details = self.normalfont.render(
            self.half
            + " "
            + str(self.inning)
            + "   OUTS "
            + str(self.outs)
            + "   STRIKES "
            + str(self.strikes)
            + "   "
            + self.difficulty,
            True,
            GOLD,
        )

        screen.blit(
            details,
            (
                panel.x + 18,
                panel.y + 58,
            ),
        )

        message = self.normalfont.render(
            self.message,
            True,
            WHITE,
        )

        screen.blit(
            message,
            (
                panel.x + 18,
                panel.y + 93,
            ),
        )

    def drawbattercard(self, screen):
        batter = self.getbatter()

        panel = pygame.Rect(
            self.width - 340,
            22,
            315,
            132,
        )

        team = (
            self.userteam
            if self.userisbatting()
            else self.cputeam
        )

        pygame.draw.rect(
            screen,
            NAVY,
            panel,
            border_radius=14,
        )

        pygame.draw.rect(
            screen,
            team.get(
                "accent",
                GOLD,
            ),
            panel,
            width=3,
            border_radius=14,
        )

        name = self.bigfont.render(
            batter.get(
                "name",
                "Batter",
            ),
            True,
            WHITE,
        )

        screen.blit(
            name,
            (
                panel.x + 18,
                panel.y + 12,
            ),
        )

        info = self.smallfont.render(
            batter.get(
                "position",
                "DH",
            )
            + "   OVR "
            + str(
                batter.get(
                    "overall",
                    78,
                )
            ),
            True,
            GOLD,
        )

        screen.blit(
            info,
            (
                panel.x + 18,
                panel.y + 50,
            ),
        )

        ratings = self.smallfont.render(
            "CON "
            + str(
                batter.get(
                    "contact",
                    75,
                )
            )
            + "   POW "
            + str(
                batter.get(
                    "power",
                    75,
                )
            )
            + "   SPD "
            + str(
                batter.get(
                    "speed",
                    75,
                )
            ),
            True,
            WHITE,
        )

        screen.blit(
            ratings,
            (
                panel.x + 18,
                panel.y + 78,
            ),
        )

        controls = self.smallfont.render(
            "WASD / ARROWS: PCI   SPACE: SWING",
            True,
            team.get(
                "secondary",
                WHITE,
            ),
        )

        screen.blit(
            controls,
            (
                panel.x + 18,
                panel.y + 104,
            ),
        )

    def drawpci(self, screen):
        center = self.homeplate + pygame.Vector2(self.aimx, self.aimy)
        radius = self.rules["pciradius"]

        pulse = 1.0 + 0.06 * abs(
            pygame.math.Vector2(1, 0).rotate(pygame.time.get_ticks() * 0.12).x
        )

        radius = int(radius * pulse)

        glow = pygame.Surface((radius * 3, radius * 3), pygame.SRCALPHA)
        pygame.draw.circle(
            glow,
            (245, 190, 45, 38),
            (glow.get_width() // 2, glow.get_height() // 2),
            radius + 10,
        )

        screen.blit(
            glow,
            (
                center.x - glow.get_width() / 2,
                center.y - glow.get_height() / 2,
            ),
        )

        pygame.draw.circle(
            screen,
            GOLD,
            (int(center.x), int(center.y)),
            radius,
            width=4,
        )

        pygame.draw.circle(
            screen,
            WHITE,
            (int(center.x), int(center.y)),
            max(8, radius // 5),
            width=2,
        )

    def drawhomerunceleb(self, screen):
        overlay = pygame.Surface(
            (
                self.width,
                self.height,
            ),
            pygame.SRCALPHA,
        )

        overlay.fill(
            (0, 0, 0, 160)
        )

        screen.blit(
            overlay,
            (0, 0),
        )

        pulse = (
            1.0
            + 0.08
            * abs(
                pygame.math.Vector2(
                    1,
                    0,
                ).rotate(
                    self.homeruntimer
                    * 180
                ).x
            )
        )

        title = self.titlefont.render(
            "HOME RUN!",
            True,
            GOLD,
        )

        title = pygame.transform.smoothscale(
            title,
            (
                int(
                    title.get_width()
                    * pulse
                ),
                int(
                    title.get_height()
                    * pulse
                ),
            ),
        )

        screen.blit(
            title,
            title.get_rect(
                center=(
                    self.width // 2,
                    self.height * 0.34,
                )
            ),
        )

        playername = (
            self.homerunplayer.get(
                "name",
                "Batter",
            )
            if self.homerunplayer
            else "Batter"
        )

        subtitle = self.bigfont.render(
            playername,
            True,
            WHITE,
        )

        screen.blit(
            subtitle,
            subtitle.get_rect(
                center=(
                    self.width // 2,
                    self.height * 0.46,
                )
            ),
        )

        runs = self.normalfont.render(
            str(
                self.homerunruns
            )
            + (
                " RUNS SCORED"
                if self.homerunruns > 1
                else " RUN SCORED"
            ),
            True,
            GOLD,
        )

        screen.blit(
            runs,
            runs.get_rect(
                center=(
                    self.width // 2,
                    self.height * 0.54,
                )
            ),
        )

        for index in range(18):
            x = (
                self.width * 0.15
                + (
                    index * 73
                    + int(
                        self.homeruntimer
                        * 110
                    )
                )
                % int(
                    self.width * 0.70
                )
            )

            y = (
                self.height * 0.18
                + (
                    index * 47
                    + int(
                        self.homeruntimer
                        * 80
                    )
                )
                % int(
                    self.height * 0.60
                )
            )

            pygame.draw.circle(
                screen,
                GOLD
                if index % 2 == 0
                else WHITE,
                (
                    int(x),
                    int(y),
                ),
                5,
            )
