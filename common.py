"""Shared helpers for Arcade 10: sizes, themes, particles, text, swipe, base class."""
import math
import random
import pygame

W, H = 480, 640
BEST = {}            # best score per game (kept in memory while the app runs)
_fonts = {}

KEYDIR = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}

# ------------------------------------------------------------------ themes
THEMES = [
    dict(name="Neon Night", bg=(10, 10, 30), bg2=(18, 18, 46), panel=(26, 29, 58), hi=(44, 48, 90),
         accent=(255, 220, 90), sub=(150, 160, 205), star=(150, 160, 255)),
    dict(name="Sunset", bg=(30, 10, 28), bg2=(46, 16, 40), panel=(62, 24, 52), hi=(94, 38, 74),
         accent=(255, 170, 90), sub=(214, 160, 190), star=(255, 190, 170)),
    dict(name="Ocean", bg=(5, 20, 38), bg2=(9, 32, 56), panel=(13, 44, 76), hi=(22, 68, 110),
         accent=(90, 225, 235), sub=(140, 190, 215), star=(160, 230, 255)),
    dict(name="Forest", bg=(9, 26, 17), bg2=(15, 40, 26), panel=(20, 52, 34), hi=(32, 80, 52),
         accent=(160, 235, 110), sub=(160, 205, 170), star=(190, 255, 190)),
]
_theme = [0]


def theme():
    return THEMES[_theme[0]]


def next_theme():
    _theme[0] = (_theme[0] + 1) % len(THEMES)
    return theme()


# ------------------------------------------------------------------ helpers
def font(size):
    f = _fonts.get(size)
    if f is None:
        f = _fonts[size] = pygame.font.SysFont(None, size)
    return f


def text(screen, s, size, color, **pos):
    """Draw text. Position with e.g. center=(x, y) or topleft=(x, y)."""
    surf = font(size).render(str(s), True, color)
    rect = surf.get_rect(**pos)
    screen.blit(surf, rect)
    return rect


def swipe(start, end, min_dist=25):
    """Return a unit direction (dx, dy) for a swipe, or None if it was only a tap."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    if max(abs(dx), abs(dy)) < min_dist:
        return None
    if abs(dx) > abs(dy):
        return (1 if dx > 0 else -1, 0)
    return (0, 1 if dy > 0 else -1)


def ease_out(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def ease_back(p):
    """Grows from 0 to 1 with a little overshoot (a 'pop')."""
    p = max(0.0, min(1.0, p))
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


class Particles:
    """Tiny particle system: sparks, trails, confetti. Particles shrink as they die."""

    def __init__(self, limit=260):
        self.p = []
        self.limit = limit

    def burst(self, x, y, color, n=12, speed=160, life=0.7, size=4, gravity=0.0):
        for _ in range(n):
            if len(self.p) >= self.limit:
                break
            a = random.uniform(0, 6.283)
            v = random.uniform(speed * 0.2, speed)
            lf = life * random.uniform(0.6, 1.0)
            self.p.append([x, y, math.cos(a) * v, math.sin(a) * v, lf, lf, color, size, gravity])

    def update(self, dt):
        for q in self.p:
            q[0] += q[2] * dt
            q[1] += q[3] * dt
            q[3] += q[8] * dt
            q[4] -= dt
        self.p = [q for q in self.p if q[4] > 0]

    def draw(self, s):
        for x, y, _vx, _vy, life, mx, col, size, _g in self.p:
            pygame.draw.circle(s, col, (int(x), int(y)), max(1, int(size * life / mx)))


class Base:
    """Every game inherits from this. The launcher calls handle / update / draw
    and also draws self.fx (particles) and applies self.shake (screen shake)."""
    title = "Game"
    blurb = ""
    color = (255, 255, 255)

    def __init__(self):
        self.score = 0
        self.over = False
        self.msg = "GAME OVER"
        self.over_t = 0.0
        self.fx = Particles()
        self.shake = 0.0
        self.new_best = False

    def end(self, msg="GAME OVER"):
        if not self.over:
            self.over = True
            self.msg = msg
            self.over_t = 0.0
            self.new_best = int(self.score) > BEST.get(self.title, 0)
            BEST[self.title] = max(BEST.get(self.title, 0), int(self.score))

    def handle(self, e):
        pass

    def update(self, dt):
        pass

    def draw(self, screen):
        pass
