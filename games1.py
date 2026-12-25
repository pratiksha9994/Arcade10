"""Arcade 10 - games 1 to 5: Snake, Pong, Flap, Breakout, Memory."""
import math
import random
import pygame
from common import W, H, Base, text, swipe, KEYDIR


# =============================================================== 1. SNAKE
class Snake(Base):
    title = "Snake"
    blurb = "Eat, grow, don't crash"
    color = (80, 200, 120)
    C, COLS, ROWS, TOP = 24, 20, 24, 64

    def __init__(self):
        super().__init__()
        self.body = [(10, 12), (9, 12), (8, 12)]
        self.dir = (1, 0)
        self.next = (1, 0)
        self.step = 0.14
        self.timer = 0.0
        self.t = 0.0
        self.press = None
        self.food = self.spawn()
        self.bg = pygame.Surface((W, H))
        self.bg.fill((14, 22, 20))
        for x in range(self.COLS):
            for y in range(self.ROWS):
                if (x + y) % 2 == 0:
                    self.bg.fill((18, 29, 26), (x * self.C, self.TOP + y * self.C, self.C, self.C))

    def spawn(self):
        free = [(x, y) for x in range(self.COLS) for y in range(self.ROWS) if (x, y) not in self.body]
        return random.choice(free)

    def turn(self, d):
        if d != (-self.dir[0], -self.dir[1]):
            self.next = d

    def handle(self, e):
        if e.type == pygame.KEYDOWN and e.key in KEYDIR:
            self.turn(KEYDIR[e.key])
        elif e.type == pygame.MOUSEBUTTONDOWN:
            self.press = e.pos
        elif e.type == pygame.MOUSEBUTTONUP and self.press:
            d = swipe(self.press, e.pos)
            self.press = None
            if d:
                self.turn(d)

    def update(self, dt):
        self.t += dt
        self.timer += dt
        while self.timer >= self.step and not self.over:
            self.timer -= self.step
            self.dir = self.next
            head = (self.body[0][0] + self.dir[0], self.body[0][1] + self.dir[1])
            eating = head == self.food
            check = self.body if eating else self.body[:-1]
            if not (0 <= head[0] < self.COLS and 0 <= head[1] < self.ROWS) or head in check:
                self.end()
                break
            self.body.insert(0, head)
            if eating:
                self.score += 10
                self.food = self.spawn()
                self.step = max(0.06, self.step - 0.003)
            else:
                self.body.pop()

    def draw(self, s):
        C, TOP = self.C, self.TOP
        s.blit(self.bg, (0, 0))
        text(s, f"Score {self.score}", 30, (255, 255, 255), topleft=(12, 12))
        text(s, f"Length {len(self.body)}", 22, (150, 200, 170), topleft=(12, 40))
        fx, fy = self.food
        c = (fx * C + C // 2, TOP + fy * C + C // 2)
        pulse = 1 + 0.12 * math.sin(self.t * 8)
        pygame.draw.circle(s, (235, 60, 70), c, int(9 * pulse))
        pygame.draw.circle(s, (255, 160, 160), (c[0] - 3, c[1] - 3), 3)
        pygame.draw.line(s, (90, 200, 90), (c[0], c[1] - 9), (c[0] + 4, c[1] - 14), 3)
        n = len(self.body)
        for i, (x, y) in enumerate(self.body):
            k = 1 - 0.5 * i / n
            col = (int(70 * k), int(210 * k), int(110 * k))
            pygame.draw.rect(s, col, (x * C + 1, TOP + y * C + 1, C - 2, C - 2), border_radius=7)
        hx, hy = self.body[0]
        cx, cy = hx * C + C // 2, TOP + hy * C + C // 2
        dx, dy = self.dir
        for sg in (-1, 1):
            ex, ey = cx + dx * 5 - dy * 5 * sg, cy + dy * 5 + dx * 5 * sg
            pygame.draw.circle(s, (255, 255, 255), (int(ex), int(ey)), 3)
            pygame.draw.circle(s, (0, 0, 0), (int(ex + dx), int(ey + dy)), 1)


# =============================================================== 2. PONG
class Pong(Base):
    title = "Pong"
    blurb = "Beat the AI paddle"
    color = (90, 170, 240)
    PW, PH = 90, 12
    TOPY, BOTY = 56, H - 50

    def __init__(self):
        super().__init__()
        self.px = self.tx = self.ax = W / 2
        self.lives = 3
        self.serve()

    def serve(self):
        a = random.uniform(-0.5, 0.5)
        self.bx, self.by = W / 2, H / 2
        self.vx, self.vy = 300 * math.sin(a), 300 * math.cos(a)
        self.wait = 0.8

    def handle(self, e):
        if e.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            self.tx = e.pos[0]

    def bounce(self, paddle_x, dir_y):
        sp = min(640, math.hypot(self.vx, self.vy) * 1.05)
        rel = max(-1, min(1, (self.bx - paddle_x) / (self.PW / 2 + 8)))
        ang = rel * 1.0
        self.vx = sp * math.sin(ang)
        self.vy = dir_y * sp * math.cos(ang)

    def update(self, dt):
        keys = pygame.key.get_pressed()
        self.tx += ((keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])) * 520 * dt
        self.tx = max(self.PW / 2, min(W - self.PW / 2, self.tx))
        self.px += (self.tx - self.px) * min(1, 14 * dt)
        sp = 170 + self.score * 9
        self.ax += max(-sp * dt, min(sp * dt, self.bx - self.ax))
        if self.wait > 0:
            self.wait -= dt
            return
        self.bx += self.vx * dt
        self.by += self.vy * dt
        r = 8
        if self.bx < r:
            self.bx, self.vx = r, abs(self.vx)
        if self.bx > W - r:
            self.bx, self.vx = W - r, -abs(self.vx)
        hw = self.PW / 2 + r
        if self.vy < 0 and self.TOPY - self.PH < self.by - r <= self.TOPY + self.PH and abs(self.bx - self.ax) < hw:
            self.by = self.TOPY + self.PH + r
            self.bounce(self.ax, 1)
        if self.vy > 0 and self.BOTY <= self.by + r < self.BOTY + self.PH * 2 and abs(self.bx - self.px) < hw:
            self.by = self.BOTY - r
            self.bounce(self.px, -1)
            self.score += 1
        if self.by > H + 10:
            self.lives -= 1
            if self.lives <= 0:
                self.end()
            else:
                self.serve()
        elif self.by < -10:
            self.score += 5
            self.serve()

    def draw(self, s):
        s.fill((12, 18, 38))
        for x in range(0, W, 30):
            pygame.draw.rect(s, (30, 42, 78), (x, H // 2 - 2, 16, 4))
        text(s, f"Score {self.score}", 30, (255, 255, 255), topleft=(12, 12))
        for i in range(self.lives):
            pygame.draw.circle(s, (90, 170, 240), (22 + i * 22, H - 18), 7)
        pygame.draw.rect(s, (240, 110, 110), (self.ax - self.PW / 2, self.TOPY, self.PW, self.PH), border_radius=6)
        pygame.draw.rect(s, (90, 200, 255), (self.px - self.PW / 2, self.BOTY, self.PW, self.PH), border_radius=6)
        pygame.draw.circle(s, (255, 255, 255), (int(self.bx), int(self.by)), 8)
        if self.wait > 0:
            text(s, "Get ready!", 36, (200, 220, 255), center=(W / 2, H / 2 - 50))


# =============================================================== 3. FLAP
class Flap(Base):
    title = "Flap"
    blurb = "Tap to fly through pipes"
    color = (250, 210, 70)
    GROUND = H - 60
    BX = 120

    def __init__(self):
        super().__init__()
        self.y = H / 2
        self.vy = 0.0
        self.pipes = []
        self.timer = 0.8
        self.started = False
        self.t = 0.0
        self.gx = 0.0
        self.clouds = [[random.randint(0, W), random.randint(60, 300), random.uniform(0.7, 1.4)] for _ in range(5)]
        self.bg = pygame.Surface((W, H))
        for y in range(H):
            k = y / H
            self.bg.fill((int(100 + 100 * k), int(180 + 50 * k), int(240 - 10 * k)), (0, y, W, 1))

    def flap(self):
        self.vy = -430
        self.started = True

    def handle(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN or (
                e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w)):
            self.flap()

    def update(self, dt):
        self.t += dt
        for c in self.clouds:
            c[0] -= 18 * c[2] * dt
            if c[0] < -80:
                c[0] = W + 80
        if not self.started:
            self.y = H / 2 + math.sin(self.t * 4) * 8
            return
        self.gx = (self.gx + 170 * dt) % 24
        self.vy += 1500 * dt
        self.y += self.vy * dt
        self.timer -= dt
        if self.timer <= 0:
            self.timer = 1.45
            self.pipes.append([W + 10, random.randint(150, self.GROUND - 150), False])
        for p in self.pipes:
            p[0] -= 170 * dt
            if not p[2] and p[0] + 60 < self.BX - 12:
                p[2] = True
                self.score += 1
            if self.BX + 12 > p[0] and self.BX - 12 < p[0] + 60:
                if self.y - 12 < p[1] - 80 or self.y + 12 > p[1] + 80:
                    self.end()
        self.pipes = [p for p in self.pipes if p[0] > -70]
        if self.y + 12 >= self.GROUND or self.y < 0:
            self.end()

    def draw(self, s):
        s.blit(self.bg, (0, 0))
        for x, y, k in self.clouds:
            for ox, oy, r in ((0, 0, 20), (22, 6, 16), (-22, 6, 16), (8, -10, 16)):
                pygame.draw.circle(s, (245, 250, 255), (int(x + ox * k), int(y + oy * k)), int(r * k))
        dark, mid = (50, 140, 40), (95, 195, 65)
        for px, gy, _ in self.pipes:
            top_h, bot_y = gy - 80, gy + 80
            for rect in ((px, 0, 60, top_h), (px, bot_y, 60, self.GROUND - bot_y)):
                pygame.draw.rect(s, mid, rect)
                pygame.draw.rect(s, dark, rect, 3)
            for rect in ((px - 4, top_h - 24, 68, 24), (px - 4, bot_y, 68, 24)):
                pygame.draw.rect(s, mid, rect, border_radius=4)
                pygame.draw.rect(s, dark, rect, 3, border_radius=4)
        pygame.draw.rect(s, (222, 200, 140), (0, self.GROUND, W, 60))
        pygame.draw.rect(s, (110, 200, 70), (0, self.GROUND, W, 12))
        for x in range(-24, W + 24, 24):
            pygame.draw.line(s, (190, 165, 110), (x - self.gx, self.GROUND + 12), (x - self.gx + 12, self.GROUND + 24), 4)
        by = int(self.y)
        pygame.draw.circle(s, (255, 210, 60), (self.BX, by), 14)
        pygame.draw.circle(s, (255, 240, 150), (self.BX - 3, by + 3), 7)
        pygame.draw.polygon(s, (250, 120, 40), [(self.BX + 10, by - 2), (self.BX + 22, by + 2), (self.BX + 10, by + 6)])
        pygame.draw.circle(s, (255, 255, 255), (self.BX + 5, by - 5), 5)
        pygame.draw.circle(s, (0, 0, 0), (self.BX + 6, by - 5), 2)
        text(s, str(self.score), 70, (0, 0, 0), center=(W / 2 + 2, 92))
        text(s, str(self.score), 70, (255, 255, 255), center=(W / 2, 90))
        if not self.started:
            text(s, "Tap or press SPACE to flap", 30, (255, 255, 255), center=(W / 2, 400))


# =============================================================== 4. BREAKOUT
class Breakout(Base):
    title = "Breakout"
    blurb = "Smash every brick"
    color = (240, 140, 60)
    TOP, PY, R = 40, H - 60, 7
    ROWCOL = [(230, 70, 70), (240, 140, 60), (240, 210, 60), (90, 200, 90), (60, 170, 230), (150, 100, 230)]

    def __init__(self):
        super().__init__()
        self.px = self.tx = W / 2
        self.pw = 84
        self.lives = 3
        self.level = 1
        self.build()
        self.reset_ball()

    def build(self):
        self.bricks = [[pygame.Rect(16 + c * 56, 80 + r * 24, 54, 20), r] for r in range(6) for c in range(8)]

    @property
    def speed(self):
        return min(640, 340 + 40 * self.level)

    def reset_ball(self):
        self.stuck = True
        self.bx, self.by = self.px, self.PY - self.R - 2
        self.vx = self.vy = 0.0

    def launch(self):
        if self.stuck:
            self.stuck = False
            a = random.uniform(-0.4, 0.4)
            self.vx, self.vy = self.speed * math.sin(a), -self.speed * math.cos(a)

    def handle(self, e):
        if e.type == pygame.MOUSEMOTION:
            self.tx = e.pos[0]
        elif e.type == pygame.MOUSEBUTTONDOWN:
            self.tx = e.pos[0]
            self.launch()
        elif e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_UP):
            self.launch()

    def update(self, dt):
        keys = pygame.key.get_pressed()
        self.tx += ((keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])) * 520 * dt
        self.tx = max(self.pw / 2, min(W - self.pw / 2, self.tx))
        self.px += (self.tx - self.px) * min(1, 16 * dt)
        if self.stuck:
            self.bx, self.by = self.px, self.PY - self.R - 2
            return
        R, sp = self.R, self.speed
        self.bx += self.vx * dt
        self.by += self.vy * dt
        if self.bx < R:
            self.bx, self.vx = R, abs(self.vx)
        if self.bx > W - R:
            self.bx, self.vx = W - R, -abs(self.vx)
        if self.by < self.TOP + R:
            self.by, self.vy = self.TOP + R, abs(self.vy)
        if self.vy > 0 and self.PY - 4 <= self.by + R <= self.PY + 14 and abs(self.bx - self.px) < self.pw / 2 + R:
            rel = max(-1, min(1, (self.bx - self.px) / (self.pw / 2)))
            self.vx, self.vy = sp * math.sin(rel * 1.05), -sp * math.cos(rel * 1.05)
            self.by = self.PY - R - 1
        for b in self.bricks:
            rect = b[0]
            if rect.inflate(2 * R, 2 * R).collidepoint(self.bx, self.by):
                dx = min(abs(self.bx - rect.left), abs(self.bx - rect.right))
                dy = min(abs(self.by - rect.top), abs(self.by - rect.bottom))
                if dx < dy:
                    self.vx = -self.vx
                else:
                    self.vy = -self.vy
                self.bricks.remove(b)
                self.score += 10 + (5 - b[1]) * 2
                break
        if not self.bricks:
            self.level += 1
            self.build()
            self.reset_ball()
        elif self.by > H + 10:
            self.lives -= 1
            if self.lives <= 0:
                self.end()
            else:
                self.reset_ball()

    def draw(self, s):
        s.fill((16, 14, 34))
        pygame.draw.line(s, (70, 70, 120), (0, self.TOP), (W, self.TOP), 2)
        text(s, f"Score {self.score}", 28, (255, 255, 255), topleft=(12, 10))
        text(s, f"Level {self.level}", 22, (170, 170, 220), topleft=(150, 14))
        for i in range(self.lives):
            pygame.draw.circle(s, (240, 240, 255), (22 + i * 20, H - 16), 6)
        for rect, row in self.bricks:
            pygame.draw.rect(s, self.ROWCOL[row], rect, border_radius=4)
            pygame.draw.rect(s, (255, 255, 255), (rect.x + 3, rect.y + 2, rect.w - 6, 4), border_radius=2)
        pygame.draw.rect(s, (200, 220, 255), (self.px - self.pw / 2, self.PY, self.pw, 12), border_radius=6)
        pygame.draw.circle(s, (255, 255, 255), (int(self.bx), int(self.by)), self.R)
        if self.stuck:
            text(s, "Tap or press SPACE to launch", 26, (200, 210, 255), center=(W / 2, H / 2 + 80))


# =============================================================== 5. MEMORY
def draw_face(s, kind, col, c, r):
    x, y = c
    if kind == "circle":
        pygame.draw.circle(s, col, c, r)
    elif kind == "square":
        pygame.draw.rect(s, col, (x - r * 0.85, y - r * 0.85, r * 1.7, r * 1.7), border_radius=6)
    elif kind == "tri":
        pygame.draw.polygon(s, col, [(x, y - r), (x + r, y + r * 0.8), (x - r, y + r * 0.8)])
    elif kind == "diamond":
        pygame.draw.polygon(s, col, [(x, y - r), (x + r * 0.8, y), (x, y + r), (x - r * 0.8, y)])
    elif kind == "cross":
        pygame.draw.rect(s, col, (x - r * 0.3, y - r, r * 0.6, r * 2))
        pygame.draw.rect(s, col, (x - r, y - r * 0.3, r * 2, r * 0.6))
    elif kind == "ring":
        pygame.draw.circle(s, col, c, r, 9)
    elif kind == "hex":
        pygame.draw.polygon(s, col, [(x + r * math.cos(i * math.pi / 3), y + r * math.sin(i * math.pi / 3)) for i in range(6)])
    elif kind == "star":
        pts = []
        for i in range(10):
            rr = r if i % 2 == 0 else r * 0.45
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        pygame.draw.polygon(s, col, pts)


class Memory(Base):
    title = "Memory"
    blurb = "Find all 8 pairs"
    color = (200, 110, 230)
    FACES = [("circle", (240, 90, 90)), ("square", (90, 170, 240)), ("tri", (100, 210, 120)),
             ("diamond", (250, 200, 70)), ("cross", (200, 110, 230)), ("ring", (80, 220, 210)),
             ("hex", (250, 150, 80)), ("star", (250, 120, 180))]

    def __init__(self):
        super().__init__()
        self.cards = list(range(8)) * 2
        random.shuffle(self.cards)
        self.state = ["down"] * 16
        self.open = []
        self.wait = 0.0
        self.moves = 0

    def rect(self, i):
        return pygame.Rect(22 + (i % 4) * 112, 130 + (i // 4) * 112, 100, 100)

    def handle(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and len(self.open) < 2:
            for i in range(16):
                if self.state[i] == "down" and self.rect(i).collidepoint(e.pos):
                    self.state[i] = "up"
                    self.open.append(i)
                    if len(self.open) == 2:
                        self.moves += 1
                        self.wait = 0.7
                    break

    def update(self, dt):
        if self.wait > 0:
            self.wait -= dt
            if self.wait <= 0:
                a, b = self.open
                new = "matched" if self.cards[a] == self.cards[b] else "down"
                self.state[a] = self.state[b] = new
                self.open = []
                if all(st == "matched" for st in self.state):
                    self.score = max(10, 300 - self.moves * 10)
                    self.end(f"You win in {self.moves} moves!")

    def draw(self, s):
        s.fill((24, 20, 46))
        text(s, "Memory Match", 44, (255, 255, 255), center=(W / 2, 62))
        pairs = sum(1 for st in self.state if st == "matched") // 2
        text(s, f"Moves {self.moves}     Pairs {pairs}/8", 26, (180, 170, 220), center=(W / 2, 100))
        for i in range(16):
            r = self.rect(i)
            if self.state[i] == "down":
                pygame.draw.rect(s, (70, 60, 130), r, border_radius=14)
                pygame.draw.rect(s, (110, 100, 190), r, 3, border_radius=14)
                text(s, "?", 56, (150, 140, 220), center=r.center)
            else:
                matched = self.state[i] == "matched"
                pygame.draw.rect(s, (225, 228, 245) if not matched else (190, 235, 200), r, border_radius=14)
                if matched:
                    pygame.draw.rect(s, (80, 190, 110), r, 4, border_radius=14)
                kind, col = self.FACES[self.cards[i]]
                draw_face(s, kind, col, r.center, 30)