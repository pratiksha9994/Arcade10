"""Shared helpers for Arcade 10."""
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


class Base:
    """Every game inherits from this. The launcher calls handle / update / draw."""
    title = "Game"
    blurb = ""
    color = (255, 255, 255)

    def __init__(self):
        self.score = 0
        self.over = False
        self.msg = "GAME OVER"
        self.over_t = 0.0

    def end(self, msg="GAME OVER"):
        if not self.over:
            self.over = True
            self.msg = msg
            self.over_t = 0.0
            BEST[self.title] = max(BEST.get(self.title, 0), int(self.score))

    def handle(self, e):
        pass

    def update(self, dt):
        pass

    def draw(self, screen):
        pass