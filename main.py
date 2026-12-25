"""
ARCADE 10 - ten mini games in one app.

 1 Snake      2 Pong       3 Flap        4 Breakout   5 Memory
 6 Tic-Tac-Toe 7 2048      8 Minesweeper 9 Invaders  10 Whack-a-Mole

Menu: click / tap a game, or press 1-9 and 0.   T = change colour theme.
In a game: ESC or the MENU button goes back.

Run on desktop:   python main.py
Run in browser:   python -m pygbag .
Make a Windows app: pyinstaller --onefile --windowed --name Arcade10 main.py
"""
import asyncio          # needed for pygbag (browser) - harmless on desktop
import math
import random
import pygame
from common import W, H, BEST, text, font, theme, next_theme, ease_out
from games1 import Snake, Pong, Flap, Breakout, Memory
from games2 import TicTacToe, Game2048, Minesweeper, Invaders, Whack, draw_invader

GAMES = [Snake, Pong, Flap, Breakout, Memory, TicTacToe, Game2048, Minesweeper, Invaders, Whack]
FPS = 60
KEY_INDEX = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3, pygame.K_5: 4,
             pygame.K_6: 5, pygame.K_7: 6, pygame.K_8: 7, pygame.K_9: 8, pygame.K_0: 9}


def draw_icon(s, i, cx, cy, t, col):
    """Small animated icon for each game card."""
    cy = cy + math.sin(t * 3 + i) * 2
    ix, iy = int(cx), int(cy)
    if i == 0:      # Snake
        for dx, dy in [(-12, 6), (-4, 6), (4, 6), (4, -2), (12, -2)]:
            pygame.draw.rect(s, col, (ix + dx - 4, iy + dy - 4, 8, 8), border_radius=3)
        pygame.draw.circle(s, (255, 255, 255), (ix + 14, iy - 4), 2)
    elif i == 1:    # Pong
        pygame.draw.rect(s, (240, 110, 110), (ix - 12, iy - 15, 24, 5), border_radius=2)
        pygame.draw.rect(s, col, (ix - 12, iy + 11, 24, 5), border_radius=2)
        pygame.draw.circle(s, (255, 255, 255), (int(ix + 9 * math.sin(t * 4)), int(iy + 6 * math.sin(t * 5))), 4)
    elif i == 2:    # Flap
        pygame.draw.circle(s, col, (ix, iy), 11)
        pygame.draw.polygon(s, (250, 120, 40), [(ix + 9, iy - 2), (ix + 17, iy + 1), (ix + 9, iy + 4)])
        pygame.draw.circle(s, (255, 255, 255), (ix + 4, iy - 4), 3)
        pygame.draw.circle(s, (0, 0, 0), (ix + 5, iy - 4), 1)
    elif i == 3:    # Breakout
        for k, c in enumerate([(230, 70, 70), (240, 140, 60), (90, 200, 90)]):
            pygame.draw.rect(s, c, (ix - 14 + k * 10, iy - 14, 9, 5), border_radius=2)
            pygame.draw.rect(s, c, (ix - 14 + k * 10, iy - 8, 9, 5), border_radius=2)
        pygame.draw.circle(s, (255, 255, 255), (int(ix + 8 * math.sin(t * 3)), iy + 4), 3)
        pygame.draw.rect(s, (200, 220, 255), (ix - 9, iy + 12, 18, 4), border_radius=2)
    elif i == 4:    # Memory
        pygame.draw.rect(s, (70, 60, 130), (ix - 10, iy - 14, 20, 28), border_radius=5)
        pygame.draw.rect(s, col, (ix - 10, iy - 14, 20, 28), 2, border_radius=5)
        text(s, "?", 24, (220, 200, 255), center=(ix, iy))
    elif i == 5:    # Tic-Tac-Toe
        pygame.draw.line(s, (240, 100, 110), (ix - 15, iy - 8), (ix - 3, iy + 8), 4)
        pygame.draw.line(s, (240, 100, 110), (ix - 15, iy + 8), (ix - 3, iy - 8), 4)
        pygame.draw.circle(s, (90, 200, 240), (ix + 8, iy), 8, 3)
    elif i == 6:    # 2048
        pygame.draw.rect(s, col, (ix - 13, iy - 13, 26, 26), border_radius=5)
        text(s, "8", 26, (255, 255, 255), center=(ix, iy))
    elif i == 7:    # Minesweeper
        pygame.draw.line(s, (240, 240, 240), (ix - 3, iy - 13), (ix - 3, iy + 13), 3)
        pygame.draw.polygon(s, (240, 70, 70), [(ix - 3, iy - 13), (ix + 13, iy - 6), (ix - 3, iy + 1)])
    elif i == 8:    # Invaders
        draw_invader(s, ix, iy + 2, col, int(t * 2) % 2)
    else:           # Whack-a-Mole
        pygame.draw.ellipse(s, (140, 90, 50), (ix - 13, iy - 8, 26, 22))
        pygame.draw.circle(s, (20, 20, 20), (ix - 5, iy - 1), 2)
        pygame.draw.circle(s, (20, 20, 20), (ix + 5, iy - 1), 2)
        pygame.draw.ellipse(s, (240, 130, 150), (ix - 3, iy + 2, 6, 4))


def make_menu_bg(th):
    surf = pygame.Surface((W, H))
    for y in range(H):
        k = y / H
        surf.fill(tuple(int(th["bg"][j] + (th["bg2"][j] - th["bg"][j]) * k) for j in range(3)), (0, y, W, 1))
    return surf


def wavy_title(screen, t, th):
    word, size = "ARCADE 10", 76
    f = font(size)
    widths = [f.size(ch)[0] for ch in word]
    x = W / 2 - sum(widths) / 2
    for k, ch in enumerate(word):
        y = 48 + math.sin(t * 3 + k * 0.6) * 4
        shine = (math.sin(t * 2 - k * 0.5) + 1) / 2
        col = tuple(int(a + (255 - a) * shine * 0.6) for a in th["accent"])
        shadow = tuple(int(a * 0.4) for a in th["accent"])
        cx = x + widths[k] / 2
        text(screen, ch, size, shadow, center=(cx + 3, y + 3))
        text(screen, ch, size, col, center=(cx, y))
        x += widths[k]


async def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Arcade 10")
    clock = pygame.time.Clock()
    canvas = pygame.Surface((W, H))

    stars = [[random.uniform(0, W), random.uniform(0, H), random.uniform(0.3, 1.0), random.uniform(0, 6.28)]
             for _ in range(80)]
    shooters = []
    cards = [(pygame.Rect(10 + (i % 2) * 236, 104 + (i // 2) * 100, 224, 90), cls) for i, cls in enumerate(GAMES)]
    menu_btn = pygame.Rect(W - 78, 6, 72, 26)
    theme_btn = pygame.Rect(W // 2 - 110, 606, 220, 28)
    dim = pygame.Surface((W, H))
    dim.fill((0, 0, 0))
    fade_surf = pygame.Surface((W, H))
    fade_surf.fill((0, 0, 0))
    bg_cache = {}

    game = None
    t = 0.0
    menu_t = 0.0
    fade = 1.0
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        t += dt
        th = theme()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif game is None:
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    if theme_btn.collidepoint(e.pos):
                        next_theme()
                        continue
                    for rect, cls in cards:
                        if rect.collidepoint(e.pos):
                            game, fade = cls(), 1.0
                            break
                elif e.type == pygame.KEYDOWN:
                    if e.key in KEY_INDEX:
                        game, fade = GAMES[KEY_INDEX[e.key]](), 1.0
                    elif e.key == pygame.K_t:
                        next_theme()
            else:
                back = (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE) or (
                    e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and menu_btn.collidepoint(e.pos))
                if back:
                    game, menu_t, fade = None, 0.0, 1.0
                elif game.over:
                    if game.over_t > 0.5 and (e.type == pygame.MOUSEBUTTONDOWN or (
                            e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_RETURN))):
                        game, fade = type(game)(), 0.7
                else:
                    game.handle(e)

        if game is None:
            # ---------------- menu ----------------
            th = theme()
            menu_t += dt
            if th["name"] not in bg_cache:
                bg_cache[th["name"]] = make_menu_bg(th)
            screen.blit(bg_cache[th["name"]], (0, 0))
            for st in stars:
                st[1] = (st[1] + st[2] * 20 * dt) % H
                k = 0.5 + 0.5 * st[2] * (0.6 + 0.4 * math.sin(t * 2 + st[3]))
                col = tuple(min(255, int(c * k)) for c in th["star"])
                pygame.draw.circle(screen, col, (int(st[0]), int(st[1])), 1 if st[2] < 0.7 else 2)
            if random.random() < dt * 0.35:
                shooters.append([random.uniform(100, W), random.uniform(-10, 160), random.uniform(-340, -220), random.uniform(200, 300), 0.7])
            for sh in shooters:
                sh[0] += sh[2] * dt
                sh[1] += sh[3] * dt
                sh[4] -= dt
                f = max(0, sh[4] / 0.7)
                pygame.draw.line(screen, tuple(int(c * f) for c in th["star"]),
                                 (sh[0] - sh[2] * 0.09, sh[1] - sh[3] * 0.09), (sh[0], sh[1]), 2)
            shooters = [sh for sh in shooters if sh[4] > 0]

            wavy_title(screen, t, th)
            text(screen, "Tap a game, or press 1-9 and 0", 22, th["sub"], center=(W / 2, 88))
            mouse = pygame.mouse.get_pos()
            for i, (rect0, cls) in enumerate(cards):
                p = ease_out((menu_t - i * 0.06) / 0.35)          # staggered slide-in
                if p <= 0:
                    continue
                rect = rect0.move(-(1 - p) * 90 if i % 2 == 0 else (1 - p) * 90, 0)
                hover = rect0.collidepoint(mouse) and p > 0.95
                if hover:
                    rect = rect.inflate(8, 6)
                pygame.draw.rect(screen, th["hi"] if hover else th["panel"], rect, border_radius=14)
                if hover:
                    pygame.draw.rect(screen, cls.color, rect, 2, border_radius=14)
                pygame.draw.rect(screen, cls.color, (rect.x, rect.y + 12, 6, rect.h - 24), border_radius=3)
                text(screen, cls.title, 30, (255, 255, 255), topleft=(rect.x + 20, rect.y + 12))
                text(screen, cls.blurb, 19, th["sub"], topleft=(rect.x + 20, rect.y + 44))
                best = BEST.get(cls.title)
                text(screen, f"Best {best}" if best else "Not played yet", 20, cls.color, topleft=(rect.x + 20, rect.y + 64))
                draw_icon(screen, i, rect.right - 34, rect.y + 30, t, cls.color)
            pygame.draw.rect(screen, th["panel"], theme_btn, border_radius=10)
            pygame.draw.rect(screen, th["accent"], theme_btn, 2, border_radius=10)
            text(screen, f"Theme: {th['name']}  (T)", 20, th["accent"], center=theme_btn.center)
        else:
            # ---------------- playing ----------------
            if game.over:
                game.over_t += dt
            else:
                game.update(dt)
            game.fx.update(dt)
            game.shake = max(0.0, game.shake - dt * 2.2)
            game.draw(canvas)
            game.fx.draw(canvas)
            if game.over:
                k = min(1.0, game.over_t / 0.4)
                dim.set_alpha(int(165 * k))
                canvas.blit(dim, (0, 0))
                slide = 40 * (1 - ease_out(k))
                text(canvas, game.msg, 52, (255, 215, 90) if game.new_best else (255, 100, 100), center=(W / 2, 220 - slide))
                shown = int(game.score * min(1.0, game.over_t / 0.9))          # score counts up
                text(canvas, f"Score: {shown}", 40, (255, 255, 255), center=(W / 2, 290))
                text(canvas, f"Best: {BEST.get(game.title, 0)}", 28, (200, 210, 255), center=(W / 2, 332))
                if game.new_best and game.score > 0 and game.over_t > 0.9:
                    text(canvas, "NEW BEST!", 34 + int(4 * math.sin(t * 8)), (255, 215, 90), center=(W / 2, 372))
                if game.over_t > 0.5:
                    text(canvas, "Tap or press SPACE to play again", 28, (200, 200, 255), center=(W / 2, 424))
                    text(canvas, "MENU (top right) or ESC for all games", 22, (150, 160, 210), center=(W / 2, 460))
            ox = oy = 0
            if game.shake > 0:
                mag = game.shake * 12
                ox, oy = int(random.uniform(-mag, mag)), int(random.uniform(-mag, mag))
                screen.fill(th["bg"])
            screen.blit(canvas, (ox, oy))
            pygame.draw.rect(screen, th["panel"], menu_btn, border_radius=8)
            pygame.draw.rect(screen, th["sub"], menu_btn, 2, border_radius=8)
            text(screen, "MENU", 22, (230, 235, 255), center=menu_btn.center)

        if fade > 0:                                         # fade-in between screens
            fade_surf.set_alpha(int(255 * fade))
            screen.blit(fade_surf, (0, 0))
            fade = max(0.0, fade - dt * 4.5)

        pygame.display.flip()
        await asyncio.sleep(0)       # REQUIRED for browser (pygbag)

    pygame.quit()


asyncio.run(main())
