"""Arcade 10 - games 6 to 10: Tic-Tac-Toe, 2048, Minesweeper, Invaders, Whack-a-Mole."""
import math
import random
import pygame
from common import W, H, Base, text, swipe, KEYDIR


# =============================================================== 6. TIC-TAC-TOE
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


def find_win(b):
    for line in LINES:
        a, c, d = line
        if b[a] and b[a] == b[c] == b[d]:
            return b[a], line
    return None


def minimax(b, player):
    """Score from the computer's (O) point of view: +1 O wins, -1 X wins, 0 draw."""
    w = find_win(b)
    if w:
        return 1 if w[0] == "O" else -1
    if all(b):
        return 0
    scores = []
    for m in range(9):
        if not b[m]:
            b[m] = player
            scores.append(minimax(b, "X" if player == "O" else "O"))
            b[m] = None
    return max(scores) if player == "O" else min(scores)


class TicTacToe(Base):
    title = "Tic-Tac-Toe"
    blurb = "You (X) vs computer (O)"
    color = (240, 100, 110)
    OX, OY, CS = 30, 170, 140

    def __init__(self):
        super().__init__()
        self.b = [None] * 9
        self.turn = "X"
        self.ai_t = 0.0
        self.pending = None
        self.pt = 0.9
        self.line = None

    def check_end(self):
        w = find_win(self.b)
        if w:
            self.line = w[1]
            self.pending = ("You win!", 100) if w[0] == "X" else ("You lose", 0)
        elif all(self.b):
            self.pending = ("It's a draw", 30)

    def handle(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.turn == "X" and not self.pending:
            c, r = (e.pos[0] - self.OX) // self.CS, (e.pos[1] - self.OY) // self.CS
            if 0 <= c < 3 and 0 <= r < 3 and not self.b[r * 3 + c]:
                self.b[r * 3 + c] = "X"
                self.check_end()
                self.turn = "O"
                self.ai_t = 0.45

    def ai_move(self):
        free = [i for i in range(9) if not self.b[i]]
        if random.random() < 0.2:                 # sometimes it makes a mistake, so you can win
            return random.choice(free)
        best, best_i = -2, free[0]
        for m in free:
            self.b[m] = "O"
            sc = minimax(self.b, "X")
            self.b[m] = None
            if sc > best:
                best, best_i = sc, m
        return best_i

    def update(self, dt):
        if self.pending:
            self.pt -= dt
            if self.pt <= 0:
                self.score = self.pending[1]
                self.end(self.pending[0])
            return
        if self.turn == "O":
            self.ai_t -= dt
            if self.ai_t <= 0:
                self.b[self.ai_move()] = "O"
                self.check_end()
                self.turn = "X"

    def draw(self, s):
        s.fill((22, 26, 48))
        text(s, "Tic-Tac-Toe", 46, (255, 255, 255), center=(W / 2, 70))
        status = "Your turn  (you are X)" if self.turn == "X" else "Computer thinking..."
        text(s, status, 26, (170, 180, 220), center=(W / 2, 118))
        for i in range(9):
            x, y = self.OX + (i % 3) * self.CS, self.OY + (i // 3) * self.CS
            pygame.draw.rect(s, (34, 40, 72), (x + 4, y + 4, self.CS - 8, self.CS - 8), border_radius=14)
            cx, cy = x + self.CS // 2, y + self.CS // 2
            if self.b[i] == "X":
                pygame.draw.line(s, (240, 100, 110), (cx - 38, cy - 38), (cx + 38, cy + 38), 13)
                pygame.draw.line(s, (240, 100, 110), (cx - 38, cy + 38), (cx + 38, cy - 38), 13)
            elif self.b[i] == "O":
                pygame.draw.circle(s, (90, 200, 240), (cx, cy), 42, 12)
        if self.line:
            a, c = self.line[0], self.line[2]
            pa = (self.OX + (a % 3) * self.CS + self.CS // 2, self.OY + (a // 3) * self.CS + self.CS // 2)
            pc = (self.OX + (c % 3) * self.CS + self.CS // 2, self.OY + (c // 3) * self.CS + self.CS // 2)
            pygame.draw.line(s, (110, 240, 140), pa, pc, 10)


# =============================================================== 7. 2048
def slide_row(row):
    vals = [v for v in row if v]
    out, gained, i = [], 0, 0
    while i < len(vals):
        if i + 1 < len(vals) and vals[i] == vals[i + 1]:
            out.append(vals[i] * 2)
            gained += vals[i] * 2
            i += 2
        else:
            out.append(vals[i])
            i += 1
    return out + [0] * (4 - len(out)), gained


class Game2048(Base):
    title = "2048"
    blurb = "Merge tiles, reach 2048"
    color = (240, 190, 70)
    TILE = {0: (205, 193, 180), 2: (238, 228, 218), 4: (237, 224, 200), 8: (242, 177, 121),
            16: (245, 149, 99), 32: (246, 124, 95), 64: (246, 94, 59), 128: (237, 207, 114),
            256: (237, 204, 97), 512: (237, 200, 80), 1024: (237, 197, 63), 2048: (237, 194, 46)}

    def __init__(self):
        super().__init__()
        self.b = [[0] * 4 for _ in range(4)]
        self.press = None
        self.add()
        self.add()

    def add(self):
        free = [(r, c) for r in range(4) for c in range(4) if not self.b[r][c]]
        if free:
            r, c = random.choice(free)
            self.b[r][c] = 2 if random.random() < 0.9 else 4

    def move(self, d):
        moved = False
        for i in range(4):
            line = list(self.b[i]) if d[1] == 0 else [self.b[r][i] for r in range(4)]
            rev = d in ((1, 0), (0, 1))
            if rev:
                line.reverse()
            new, gained = slide_row(line)
            if rev:
                new.reverse()
            old = list(self.b[i]) if d[1] == 0 else [self.b[r][i] for r in range(4)]
            if new != old:
                moved = True
            self.score += gained
            if d[1] == 0:
                self.b[i] = new
            else:
                for r in range(4):
                    self.b[r][i] = new[r]
        if moved:
            self.add()
            if not self.can_move():
                self.end("No more moves")

    def can_move(self):
        for r in range(4):
            for c in range(4):
                if not self.b[r][c]:
                    return True
                if c < 3 and self.b[r][c] == self.b[r][c + 1]:
                    return True
                if r < 3 and self.b[r][c] == self.b[r + 1][c]:
                    return True
        return False

    def handle(self, e):
        if e.type == pygame.KEYDOWN and e.key in KEYDIR:
            self.move(KEYDIR[e.key])
        elif e.type == pygame.MOUSEBUTTONDOWN:
            self.press = e.pos
        elif e.type == pygame.MOUSEBUTTONUP and self.press:
            d = swipe(self.press, e.pos)
            self.press = None
            if d:
                self.move(d)

    def draw(self, s):
        s.fill((250, 248, 239))
        text(s, "2048", 70, (119, 110, 101), topleft=(20, 50))
        pygame.draw.rect(s, (187, 173, 160), (330, 56, 130, 64), border_radius=8)
        text(s, "SCORE", 20, (238, 228, 218), center=(395, 74))
        text(s, self.score, 34, (255, 255, 255), center=(395, 102))
        text(s, "Swipe or use arrow keys", 24, (119, 110, 101), center=(W / 2, 140))
        pygame.draw.rect(s, (187, 173, 160), (10, 160, 460, 460), border_radius=10)
        for r in range(4):
            for c in range(4):
                v = self.b[r][c]
                rect = pygame.Rect(20 + c * 110, 170 + r * 110, 100, 100)
                pygame.draw.rect(s, self.TILE.get(v, (60, 58, 50)), rect, border_radius=8)
                if v:
                    size = 52 if v < 100 else 44 if v < 1000 else 36 if v < 10000 else 28
                    text(s, v, size, (119, 110, 101) if v < 8 else (255, 255, 255), center=rect.center)


# =============================================================== 8. MINESWEEPER
class Minesweeper(Base):
    title = "Minesweeper"
    blurb = "Clear the field safely"
    color = (90, 170, 240)
    COLS, ROWS, C, OX, OY, MINES = 8, 10, 54, 24, 90, 12
    NUMCOL = {1: (80, 150, 255), 2: (80, 200, 100), 3: (240, 90, 90), 4: (150, 100, 230),
              5: (240, 150, 60), 6: (60, 200, 200), 7: (220, 220, 220), 8: (150, 150, 150)}

    def __init__(self):
        super().__init__()
        R, Cc = self.ROWS, self.COLS
        self.mine = [[False] * Cc for _ in range(R)]
        self.cnt = [[0] * Cc for _ in range(R)]
        self.rev = [[False] * Cc for _ in range(R)]
        self.flag = [[False] * Cc for _ in range(R)]
        self.first = True
        self.flag_mode = False
        self.lost = False
        self.btn = pygame.Rect(170, 40, 140, 38)

    def nbrs(self, r, c):
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = r + dr, c + dc
                if (dr or dc) and 0 <= nr < self.ROWS and 0 <= nc < self.COLS:
                    yield nr, nc

    def place(self, sr, sc):
        cells = [(r, c) for r in range(self.ROWS) for c in range(self.COLS) if abs(r - sr) > 1 or abs(c - sc) > 1]
        for r, c in random.sample(cells, self.MINES):
            self.mine[r][c] = True
        for r in range(self.ROWS):
            for c in range(self.COLS):
                self.cnt[r][c] = sum(self.mine[nr][nc] for nr, nc in self.nbrs(r, c))

    def reveal(self, r, c):
        stack = [(r, c)]
        while stack:
            r, c = stack.pop()
            if self.rev[r][c] or self.flag[r][c]:
                continue
            self.rev[r][c] = True
            self.score += 5
            if self.cnt[r][c] == 0:
                stack.extend(self.nbrs(r, c))

    def cell_at(self, pos):
        c, r = (pos[0] - self.OX) // self.C, (pos[1] - self.OY) // self.C
        if 0 <= c < self.COLS and 0 <= r < self.ROWS:
            return int(r), int(c)
        return None

    def handle(self, e):
        if e.type != pygame.MOUSEBUTTONDOWN or e.button not in (1, 3):
            return
        if e.button == 1 and self.btn.collidepoint(e.pos):
            self.flag_mode = not self.flag_mode
            return
        cell = self.cell_at(e.pos)
        if not cell:
            return
        r, c = cell
        if e.button == 3 or self.flag_mode:
            if not self.rev[r][c]:
                self.flag[r][c] = not self.flag[r][c]
            return
        if self.flag[r][c] or self.rev[r][c]:
            return
        if self.first:
            self.place(r, c)
            self.first = False
        if self.mine[r][c]:
            self.lost = True
            self.end("BOOM! You hit a mine")
            return
        self.reveal(r, c)
        done = sum(v for row in self.rev for v in row)
        if done == self.ROWS * self.COLS - self.MINES:
            self.score += 200
            self.end("You cleared the field!")

    def draw(self, s):
        s.fill((20, 24, 44))
        left = self.MINES - sum(v for row in self.flag for v in row)
        text(s, f"Mines {left}", 30, (255, 255, 255), topleft=(14, 46))
        pygame.draw.rect(s, (240, 190, 70) if self.flag_mode else (50, 56, 96), self.btn, border_radius=10)
        text(s, "FLAG MODE ON" if self.flag_mode else "Flag mode off", 24,
             (30, 20, 0) if self.flag_mode else (200, 205, 240), center=self.btn.center)
        for r in range(self.ROWS):
            for c in range(self.COLS):
                rect = pygame.Rect(self.OX + c * self.C, self.OY + r * self.C, self.C - 2, self.C - 2)
                show = self.rev[r][c] or (self.lost and self.mine[r][c])
                if show:
                    pygame.draw.rect(s, (36, 42, 74), rect, border_radius=6)
                    if self.mine[r][c]:
                        m = rect.center
                        pygame.draw.circle(s, (240, 90, 90) if self.rev[r][c] else (20, 20, 30), m, 12)
                        for dx, dy in ((-16, 0), (16, 0), (0, -16), (0, 16)):
                            pygame.draw.line(s, (240, 240, 240), m, (m[0] + dx, m[1] + dy), 3)
                    elif self.cnt[r][c]:
                        text(s, self.cnt[r][c], 34, self.NUMCOL[self.cnt[r][c]], center=rect.center)
                else:
                    pygame.draw.rect(s, (80, 92, 150), rect, border_radius=6)
                    pygame.draw.rect(s, (120, 135, 210), (rect.x, rect.y, rect.w, 6), border_radius=3)
                    if self.flag[r][c]:
                        x, y = rect.center
                        pygame.draw.line(s, (240, 240, 240), (x - 4, y - 14), (x - 4, y + 14), 3)
                        pygame.draw.polygon(s, (240, 70, 70), [(x - 4, y - 14), (x + 14, y - 7), (x - 4, y)])


# =============================================================== 9. INVADERS
def draw_invader(s, x, y, col, frame):
    pygame.draw.rect(s, col, (x - 16, y - 8, 32, 16), border_radius=5)
    pygame.draw.rect(s, col, (x - 10, y - 14, 20, 8), border_radius=3)
    pygame.draw.rect(s, (15, 15, 30), (x - 9, y - 5, 6, 6))
    pygame.draw.rect(s, (15, 15, 30), (x + 3, y - 5, 6, 6))
    if frame:
        pygame.draw.line(s, col, (x - 14, y + 8), (x - 19, y + 15), 3)
        pygame.draw.line(s, col, (x + 14, y + 8), (x + 19, y + 15), 3)
    else:
        pygame.draw.line(s, col, (x - 8, y + 8), (x - 8, y + 15), 3)
        pygame.draw.line(s, col, (x + 8, y + 8), (x + 8, y + 15), 3)


class Invaders(Base):
    title = "Invaders"
    blurb = "Defend the planet"
    color = (110, 230, 150)
    SY = H - 60
    ROWCOL = [(240, 100, 110), (250, 170, 70), (110, 220, 140), (90, 180, 250)]

    def __init__(self):
        super().__init__()
        self.px = self.tx = W / 2
        self.lives, self.wave = 3, 1
        self.fire_t = 0.0
        self.hurt = 0.0
        self.t = 0.0
        self.stars = [(random.randint(0, W), random.randint(0, H), random.randint(1, 2)) for _ in range(60)]
        self.spawn_wave()

    def spawn_wave(self):
        self.inv = [[60 + c * 64, 80 + r * 46, r] for r in range(4) for c in range(6)]
        self.dir = 1
        self.bul, self.ebul = [], []

    def handle(self, e):
        if e.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            self.tx = e.pos[0]

    def update(self, dt):
        self.t += dt
        if not self.inv:
            self.wave += 1
            self.score += 50
            self.spawn_wave()
        keys = pygame.key.get_pressed()
        self.tx += ((keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])) * 480 * dt
        self.tx = max(20, min(W - 20, self.tx))
        self.px += (self.tx - self.px) * min(1, 14 * dt)
        self.hurt = max(0, self.hurt - dt)
        self.fire_t -= dt
        if self.fire_t <= 0:                      # auto-fire so it works with touch too
            self.fire_t = 0.32
            self.bul.append([self.px, self.SY - 20])
        for b in self.bul:
            b[1] -= 560 * dt
        self.bul = [b for b in self.bul if b[1] > -10]

        speed = 45 + self.wave * 12 + (24 - len(self.inv)) * 5
        xs = [i[0] for i in self.inv]
        if (self.dir > 0 and max(xs) + speed * dt > W - 26) or (self.dir < 0 and min(xs) - speed * dt < 26):
            self.dir *= -1
            for i in self.inv:
                i[1] += 18
        else:
            for i in self.inv:
                i[0] += self.dir * speed * dt

        if random.random() < dt * (0.8 + self.wave * 0.25):
            sh = random.choice(self.inv)
            self.ebul.append([sh[0], sh[1] + 14])
        for b in self.ebul:
            b[1] += (220 + self.wave * 15) * dt
        self.ebul = [b for b in self.ebul if b[1] < H + 10]

        for b in self.bul[:]:
            for i in self.inv:
                if abs(b[0] - i[0]) < 20 and abs(b[1] - i[1]) < 14:
                    self.inv.remove(i)
                    self.bul.remove(b)
                    self.score += 10 * (4 - i[2])
                    break
        for b in self.ebul[:]:
            if self.hurt == 0 and abs(b[0] - self.px) < 18 and abs(b[1] - self.SY) < 14:
                self.ebul.remove(b)
                self.lives -= 1
                self.hurt = 1.2
                if self.lives <= 0:
                    self.end()
        if any(i[1] > self.SY - 40 for i in self.inv):
            self.end("They landed!")

    def draw(self, s):
        s.fill((8, 8, 24))
        for x, y, z in self.stars:
            pygame.draw.circle(s, (80 * z, 80 * z, 120 * z), (x, y), z)
        text(s, f"Score {self.score}", 28, (255, 255, 255), topleft=(12, 10))
        text(s, f"Wave {self.wave}", 22, (160, 220, 180), topleft=(12, 38))
        frame = int(self.t * 2) % 2
        for x, y, row in self.inv:
            draw_invader(s, int(x), int(y), self.ROWCOL[row], frame)
        for x, y in self.bul:
            pygame.draw.rect(s, (255, 255, 160), (x - 2, y - 8, 4, 14), border_radius=2)
        for x, y in self.ebul:
            pygame.draw.rect(s, (255, 90, 90), (x - 3, y - 7, 6, 14), border_radius=3)
        if self.hurt == 0 or int(self.hurt * 12) % 2:
            x, y = int(self.px), self.SY
            pygame.draw.polygon(s, (110, 230, 150), [(x, y - 20), (x + 18, y + 12), (x, y + 5), (x - 18, y + 12)])
            pygame.draw.polygon(s, (220, 255, 230), [(x, y - 20), (x + 18, y + 12), (x, y + 5), (x - 18, y + 12)], 2)
        for i in range(self.lives):
            pygame.draw.polygon(s, (110, 230, 150), [(22 + i * 26, H - 26), (31 + i * 26, H - 8), (22 + i * 26, H - 13), (13 + i * 26, H - 8)])


# =============================================================== 10. WHACK-A-MOLE
class Whack(Base):
    title = "Whack-a-Mole"
    blurb = "30 seconds, tap fast"
    color = (190, 130, 70)
    HOLES = [(80 + c * 160, 215 + r * 140) for r in range(3) for c in range(3)]
    TOTAL = 30.0

    def __init__(self):
        super().__init__()
        self.m = [None] * 9
        self.time = self.TOTAL
        self.spawn_t = 0.5
        self.pops = []

    def handle(self, e):
        if e.type != pygame.MOUSEBUTTONDOWN or e.button != 1:
            return
        for i, (x, y) in enumerate(self.HOLES):
            m = self.m[i]
            if m and not m["hit"] and math.hypot(e.pos[0] - x, e.pos[1] - (y - 25)) < 58:
                m["hit"] = True
                m["life"] = m["age"] + 0.25
                if m["kind"] == "mole":
                    self.score += 10
                    self.pops.append([x, y - 70, "+10", (255, 240, 120), 0.7])
                else:
                    self.score = max(0, self.score - 10)
                    self.time = max(0, self.time - 3)
                    self.pops.append([x, y - 70, "-3s", (255, 110, 110), 0.7])
                break

    def update(self, dt):
        self.time -= dt
        if self.time <= 0:
            self.time = 0
            self.end("Time's up!")
            return
        prog = 1 - self.time / self.TOTAL
        self.spawn_t -= dt
        if self.spawn_t <= 0:
            self.spawn_t = max(0.28, 0.75 - 0.45 * prog)
            free = [i for i in range(9) if self.m[i] is None]
            if free:
                kind = "bomb" if random.random() < 0.15 else "mole"
                self.m[random.choice(free)] = dict(kind=kind, age=0.0, hit=False,
                                                   life=random.uniform(0.8, 1.3) - 0.35 * prog)
        for i, m in enumerate(self.m):
            if m:
                m["age"] += dt
                if m["age"] >= m["life"]:
                    self.m[i] = None
        for p in self.pops:
            p[1] -= 40 * dt
            p[4] -= dt
        self.pops = [p for p in self.pops if p[4] > 0]

    def draw(self, s):
        s.fill((86, 160, 80))
        for i in range(0, W, 60):
            pygame.draw.circle(s, (78, 150, 72), (i + 20, 120 + (i * 7) % 60), 24)
        text(s, f"Score {self.score}", 34, (255, 255, 255), topleft=(14, 12))
        pygame.draw.rect(s, (50, 100, 50), (14, 58, 330, 16), border_radius=8)
        pygame.draw.rect(s, (255, 220, 90), (14, 58, 330 * self.time / self.TOTAL, 16), border_radius=8)
        text(s, f"{self.time:0.1f}s", 24, (255, 255, 255), topleft=(354, 56))
        text(s, "Hit the moles, avoid the bombs!", 24, (230, 255, 230), center=(W / 2, 110))
        for i, (x, y) in enumerate(self.HOLES):
            pygame.draw.ellipse(s, (45, 28, 18), (x - 55, y - 18, 110, 36))
            m = self.m[i]
            if m:
                rise = max(0.0, min(1.0, m["age"] / 0.12, (m["life"] - m["age"]) / 0.12))
                top = y + 20 - rise * 72
                if m["kind"] == "mole":
                    body = pygame.Rect(x - 32, top, 64, 74)
                    pygame.draw.ellipse(s, (140, 90, 50), body)
                    pygame.draw.ellipse(s, (200, 160, 120), (x - 20, top + 30, 40, 36))
                    if m["hit"]:
                        for sx in (-12, 12):
                            pygame.draw.line(s, (0, 0, 0), (x + sx - 5, top + 17), (x + sx + 5, top + 27), 3)
                            pygame.draw.line(s, (0, 0, 0), (x + sx - 5, top + 27), (x + sx + 5, top + 17), 3)
                    else:
                        for sx in (-12, 12):
                            pygame.draw.circle(s, (20, 20, 20), (x + sx, top + 22), 5)
                    pygame.draw.ellipse(s, (240, 130, 150), (x - 7, top + 30, 14, 10))
                    pygame.draw.rect(s, (255, 255, 255), (x - 6, top + 42, 5, 7))
                    pygame.draw.rect(s, (255, 255, 255), (x + 1, top + 42, 5, 7))
                else:
                    c = (x, int(top + 42))
                    pygame.draw.circle(s, (35, 35, 42), c, 30)
                    pygame.draw.circle(s, (90, 90, 105), (c[0] - 9, c[1] - 9), 8)
                    pygame.draw.line(s, (200, 170, 100), (c[0] + 12, c[1] - 26), (c[0] + 20, c[1] - 38), 4)
                    pygame.draw.circle(s, (255, 120, 40) if int(self.time * 10) % 2 else (255, 220, 60), (c[0] + 21, c[1] - 40), 6)
            pygame.draw.ellipse(s, (70, 135, 66), (x - 62, y - 2, 124, 44))
            pygame.draw.ellipse(s, (50, 105, 50), (x - 62, y - 2, 124, 44), 3)
        for x, y, t, col, life in self.pops:
            text(s, t, 36, col, center=(x, int(y)))