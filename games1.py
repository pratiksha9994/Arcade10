"""Arcade 10 - games 1 to 5: Snake, Pong, Flap, Breakout, Memory."""
import math
import random
import pygame
from common import W, H, Base, text, swipe, KEYDIR, theme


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
        th = theme()
        self.bg = pygame.Surface((W, H))
        self.bg.fill(th["bg"])
        for x in range(self.COLS):
            for y in range(self.ROWS):
                if (x + y) % 2 == 0:
                    self.bg.fill(th["bg2"], (x * self.C, self.TOP + y * self.C, self.C, self.C))

    def spawn(self):
        free = [(x, y) for x in range(self.COLS) for y in range(self.ROWS) if (x, y) not in self.body]
        return random.choice(free)

    def px(self, cell):
        return cell[0] * self.C + self.C // 2, self.TOP + cell[1] * self.C + self.C // 2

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
                self.fx.burst(*self.px(self.body[0]), (90, 220, 120), 26, 230, 0.8, 5)
                self.shake = 0.6
                self.end()
                break
            self.body.insert(0, head)
            if eating:
                self.fx.burst(*self.px(head), (255, 90, 100), 16, 170, 0.6, 4)
                self.score += 10
                self.food = self.spawn()
                self.step = max(0.06, self.step - 0.003)
            else:
                self.body.pop()

    def draw(self, s):
        C, TOP = self.C, self.TOP
        s.blit(self.bg, (0, 0))
        text(s, f"Score {self.score}", 30, (255, 255, 255), topleft=(12, 12))
        text(s, f"Length {len(self.body)}", 22, theme()["sub"], topleft=(12, 40))
        c = self.px(self.food)
        pulse = 1 + 0.12 * math.sin(self.t * 8)
        pygame.draw.circle(s, (235, 60, 70), c, int(9 * pulse))
        pygame.draw.circle(s, (255, 160, 160), (c[0] - 3, c[1] - 3), 3)
        pygame.draw.line(s, (90, 200, 90), (c[0], c[1] - 9), (c[0] + 4, c[1] - 14), 3)
        n = len(self.body)
        for i, (x, y) in enumerate(self.body):
            k = 1 - 0.5 * i / n
            col = (int(70 * k), int(210 * k), int(110 * k))
            pygame.draw.rect(s, col, (x * C + 1, TOP + y * C + 1, C - 2, C - 2), border_radius=7)
        cx, cy = self.px(self.body[0])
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
        self.vx = sp * math.sin(rel)
        self.vy = dir_y * sp * math.cos(rel)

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
        self.fx.burst(self.bx, self.by, (150, 200, 255), 1, 10, 0.3, 5)       # ball trail
        r = 8
        if self.bx < r:
            self.bx, self.vx = r, abs(self.vx)
        if self.bx > W - r:
            self.bx, self.vx = W - r, -abs(self.vx)
        hw = self.PW / 2 + r
        if self.vy < 0 and self.TOPY - self.PH < self.by - r <= self.TOPY + self.PH and abs(self.bx - self.ax) < hw:
            self.by = self.TOPY + self.PH + r
            self.bounce(self.ax, 1)
            self.fx.burst(self.bx, self.TOPY + self.PH, (240, 110, 110), 8, 150, 0.4, 3)
        if self.vy > 0 and self.BOTY <= self.by + r < self.BOTY + self.PH * 2 and abs(self.bx - self.px) < hw:
            self.by = self.BOTY - r
            self.bounce(self.px, -1)
            self.score += 1
            self.fx.burst(self.bx, self.BOTY, (90, 200, 255), 8, 150, 0.4, 3)
        if self.by > H + 10:
            self.lives -= 1
            self.shake = 0.5
            self.fx.burst(self.bx, H - 10, (255, 100, 100), 18, 220, 0.7, 4)
            if self.lives <= 0:
                self.end()
            else:
                self.serve()
        elif self.by < -10:
            self.score += 5
            self.fx.burst(self.bx, 10, (120, 240, 160), 18, 220, 0.7, 4)
            self.serve()

    def draw(self, s):
        th = theme()
        s.fill(th["bg"])
        for x in range(0, W, 30):
            pygame.draw.rect(s, th["hi"], (x, H // 2 - 2, 16, 4))
        text(s, f"Score {self.score}", 30, (255, 255, 255), topleft=(12, 12))
        for i in range(self.lives):
            pygame.draw.circle(s, (90, 170, 240), (22 + i * 22, H - 18), 7)
        pygame.draw.rect(s, (240, 110, 110), (self.ax - self.PW / 2, self.TOPY, self.PW, self.PH), border_radius=6)
        pygame.draw.rect(s, (90, 200, 255), (self.px - self.PW / 2, self.BOTY, self.PW, self.PH), border_radius=6)
        pygame.draw.circle(s, (255, 255, 255), (int(self.bx), int(self.by)), 8)
        if self.wait > 0:
            text(s, "Get ready!", 36, (200, 220, 255), center=(W / 2, H / 2 - 50))


# =============================================================== 3. FLAP
def make_bird(wing):
    s = pygame.Surface((44, 44), pygame.SRCALPHA)
    pygame.draw.circle(s, (255, 210, 60), (22, 22), 15)
    pygame.draw.circle(s, (255, 240, 150), (19, 26), 8)
    pygame.draw.polygon(s, (250, 120, 40), [(33, 20), (43, 23), (33, 27)])
    wy = 17 if wing == 0 else 29
    pygame.draw.ellipse(s, (235, 165, 40), (7, wy - 6, 17, 11))
    pygame.draw.circle(s, (255, 255, 255), (27, 17), 5)
    pygame.draw.circle(s, (0, 0, 0), (28, 17), 2)
    return s


def hills(s, base, amp, wave, off, col, ground):
    pts = [(x, base - amp * (0.5 + 0.5 * math.sin((x + off) / wave))) for x in range(0, W + 24, 24)]
    pygame.draw.polygon(s, col, pts + [(W + 24, ground), (0, ground)])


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
        self.hx = 0.0
        self.sprites = [make_bird(0), make_bird(1)]
        self.clouds = [[random.randint(0, W), random.randint(60, 300), random.uniform(0.7, 1.4)] for _ in range(5)]
        self.bg = pygame.Surface((W, H))
        for y in range(H):
            k = y / H
            self.bg.fill((int(100 + 100 * k), int(180 + 50 * k), int(240 - 10 * k)), (0, y, W, 1))

    def flap(self):
        self.vy = -430
        self.started = True
        self.fx.burst(self.BX - 8, self.y + 6, (255, 255, 255), 6, 90, 0.5, 3, 200)

    def crash(self):
        if not self.over:
            self.fx.burst(self.BX, self.y, (255, 210, 60), 24, 230, 0.8, 5, 300)
            self.shake = 0.6
            self.end()

    def handle(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN or (
                e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w)):
            self.flap()

    def update(self, dt):
        self.t += dt
        self.hx += (170 if self.started else 30) * dt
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
                self.fx.burst(self.BX, 90, (255, 240, 120), 8, 120, 0.5, 3)
            if self.BX + 12 > p[0] and self.BX - 12 < p[0] + 60:
                if self.y - 12 < p[1] - 80 or self.y + 12 > p[1] + 80:
                    self.crash()
        self.pipes = [p for p in self.pipes if p[0] > -70]
        if self.y + 12 >= self.GROUND or self.y < 0:
            self.crash()

    def draw(self, s):
        s.blit(self.bg, (0, 0))
        for x, y, k in self.clouds:
            for ox, oy, r in ((0, 0, 20), (22, 6, 16), (-22, 6, 16), (8, -10, 16)):
                pygame.draw.circle(s, (245, 250, 255), (int(x + ox * k), int(y + oy * k)), int(r * k))
        hills(s, self.GROUND - 40, 60, 55, self.hx * 0.2, (150, 210, 175), self.GROUND)
        hills(s, self.GROUND - 8, 38, 38, self.hx * 0.6, (105, 185, 115), self.GROUND)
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
        if not self.over:
            angle = max(-70, min(30, -self.vy * 0.06)) if self.started else 0
            sprite = self.sprites[int(self.t * (14 if self.started else 6)) % 2]
            rot = pygame.transform.rotate(sprite, angle)
            s.blit(rot, rot.get_rect(center=(self.BX, int(self.y))))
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
        self.fx.burst(self.bx, self.by, (200, 210, 255), 1, 8, 0.25, 4)       # ball trail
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
            self.fx.burst(self.bx, self.PY, (255, 255, 255), 6, 120, 0.3, 3)
        for b in self.bricks:
            rect = b[0]
            if rect.inflate(2 * R, 2 * R).collidepoint(self.bx, self.by):
                dx = min(abs(self.bx - rect.left), abs(self.bx - rect.right))
                dy = min(abs(self.by - rect.top), abs(self.by - rect.bottom))
                if dx < dy:
                    self.vx = -self.vx
                else:
                    self.vy = -self.vy
                self.fx.burst(rect.centerx, rect.centery, self.ROWCOL[b[1]], 10, 150, 0.6, 3, 320)
                self.bricks.remove(b)
                self.score += 10 + (5 - b[1]) * 2
                break
        if not self.bricks:
            self.level += 1
            self.build()
            self.reset_ball()
        elif self.by > H + 10:
            self.lives -= 1
            self.shake = 0.5
            self.fx.burst(min(W - 5, max(5, self.bx)), H - 8, (255, 100, 100), 18, 220, 0.7, 4)
            if self.lives <= 0:
                self.end()
            else:
                self.reset_ball()

    def draw(self, s):
        th = theme()
        s.fill(th["bg"])
        pygame.draw.line(s, th["hi"], (0, self.TOP), (W, self.TOP), 2)
        text(s, f"Score {self.score}", 28, (255, 255, 255), topleft=(12, 10))
        text(s, f"Level {self.level}", 22, th["sub"], topleft=(150, 14))
        for i in range(self.lives):
            pygame.draw.circle(s, (240, 240, 255), (22 + i * 20, H - 16), 6)
        for rect, row in self.bricks:
            pygame.draw.rect(s, self.ROWCOL[row], rect, border_radius=4)
            pygame.draw.rect(s, (255, 255, 255), (rect.x + 3, rect.y + 2, rect.w - 6, 4), border_radius=2)
        pygame.draw.rect(s, (200, 220, 255), (self.px - self.pw / 2, self.PY, self.pw, 12), border_radius=6)
        pygame.draw.circle(s, (255, 255, 255), (int(self.bx), int(self.by)), self.R)
        if self.stuck:
            text(s, "Tap or press SPACE to launch", 26, th["sub"], center=(W / 2, H / 2 + 80))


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
        self.flip = [0.0] * 16          # 0 = face down, 1 = face up (animated)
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
        for i in range(16):
            target = 1.0 if self.state[i] in ("up", "matched") else 0.0
            f = self.flip[i]
            self.flip[i] = min(target, f + dt * 6) if f < target else max(target, f - dt * 6)
        if self.wait > 0:
            self.wait -= dt
            if self.wait <= 0:
                a, b = self.open
                if self.cards[a] == self.cards[b]:
                    self.state[a] = self.state[b] = "matched"
                    for i in (a, b):
                        self.fx.burst(*self.rect(i).center, (110, 230, 150), 14, 170, 0.7, 4)
                else:
                    self.state[a] = self.state[b] = "down"
                self.open = []
                if all(st == "matched" for st in self.state):
                    self.score = max(10, 300 - self.moves * 10)
                    for _ in range(6):
                        self.fx.burst(random.randint(60, W - 60), random.randint(120, 520),
                                      random.choice([c for _, c in self.FACES]), 14, 260, 1.0, 5, 200)
                    self.end(f"You win in {self.moves} moves!")

    def draw(self, s):
        th = theme()
        s.fill(th["bg"])
        text(s, "Memory Match", 44, (255, 255, 255), center=(W / 2, 62))
        pairs = sum(1 for st in self.state if st == "matched") // 2
        text(s, f"Moves {self.moves}     Pairs {pairs}/8", 26, th["sub"], center=(W / 2, 100))
        for i in range(16):
            r = self.rect(i)
            f = self.flip[i]
            sc = abs(2 * f - 1)                         # 1 -> 0 -> 1 while the card turns over
            rr = pygame.Rect(0, 0, max(4, int(r.w * sc)), r.h)
            rr.center = r.center
            if f < 0.5:
                pygame.draw.rect(s, th["hi"], rr, border_radius=14)
                pygame.draw.rect(s, th["accent"], rr, 3, border_radius=14)
                if sc > 0.5:
                    text(s, "?", 56, th["sub"], center=r.center)
            else:
                matched = self.state[i] == "matched"
                pygame.draw.rect(s, (190, 235, 200) if matched else (225, 228, 245), rr, border_radius=14)
                if matched:
                    pygame.draw.rect(s, (80, 190, 110), rr, 4, border_radius=14)
                if sc > 0.3:
                    kind, col = self.FACES[self.cards[i]]
                    draw_face(s, kind, col, r.center, max(4, int(30 * sc)))
