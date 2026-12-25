"""
ARCADE 10 - ten mini games in one app.

 1 Snake      2 Pong       3 Flap        4 Breakout   5 Memory
 6 Tic-Tac-Toe 7 2048      8 Minesweeper 9 Invaders  10 Whack-a-Mole

Menu: click / tap a game, or press 1-9 and 0.  ESC or the MENU button goes back.

Run on desktop:   python main.py
Run in browser:   pygbag arcade10
Make a Windows app: pyinstaller --onefile --windowed --name Arcade10 main.py
"""
import asyncio          # needed for pygbag (browser) - harmless on desktop
import math
import random
import pygame
from common import W, H, BEST, text
from games1 import Snake, Pong, Flap, Breakout, Memory
from games2 import TicTacToe, Game2048, Minesweeper, Invaders, Whack

GAMES = [Snake, Pong, Flap, Breakout, Memory, TicTacToe, Game2048, Minesweeper, Invaders, Whack]
FPS = 60
KEY_INDEX = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3, pygame.K_5: 4,
             pygame.K_6: 5, pygame.K_7: 6, pygame.K_8: 7, pygame.K_9: 8, pygame.K_0: 9}


async def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Arcade 10")
    clock = pygame.time.Clock()

    stars = [[random.uniform(0, W), random.uniform(0, H), random.uniform(0.3, 1.0), random.uniform(0, 6.28)]
             for _ in range(80)]
    cards = [(pygame.Rect(10 + (i % 2) * 236, 104 + (i // 2) * 100, 224, 90), cls) for i, cls in enumerate(GAMES)]
    menu_btn = pygame.Rect(W - 78, 6, 72, 26)
    dim = pygame.Surface((W, H))
    dim.fill((0, 0, 0))
    dim.set_alpha(165)

    game = None
    t = 0.0
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        t += dt

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif game is None:
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    for rect, cls in cards:
                        if rect.collidepoint(e.pos):
                            game = cls()
                            break
                elif e.type == pygame.KEYDOWN and e.key in KEY_INDEX:
                    game = GAMES[KEY_INDEX[e.key]]()
            else:
                back = (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE) or (
                    e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and menu_btn.collidepoint(e.pos))
                if back:
                    game = None
                elif game.over:
                    if game.over_t > 0.5 and (e.type == pygame.MOUSEBUTTONDOWN or (
                            e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_RETURN))):
                        game = type(game)()
                else:
                    game.handle(e)

        if game is None:
            # ---------------- menu ----------------
            screen.fill((10, 10, 30))
            for st in stars:
                st[1] = (st[1] + st[2] * 20 * dt) % H
                v = int(90 + 120 * st[2] * (0.6 + 0.4 * math.sin(t * 2 + st[3])))
                pygame.draw.circle(screen, (v, v, min(255, v + 30)), (int(st[0]), int(st[1])), 1 if st[2] < 0.7 else 2)
            text(screen, "ARCADE 10", 76, (120, 70, 0), center=(W / 2 + 3, 51))
            text(screen, "ARCADE 10", 76, (255, 220, 90), center=(W / 2, 48))
            text(screen, "Tap a game, or press 1-9 and 0", 22, (160, 170, 210), center=(W / 2, 88))
            mouse = pygame.mouse.get_pos()
            for i, (rect, cls) in enumerate(cards):
                hover = rect.collidepoint(mouse)
                pygame.draw.rect(screen, (42, 46, 86) if hover else (26, 29, 58), rect, border_radius=14)
                pygame.draw.rect(screen, cls.color, (rect.x, rect.y + 12, 6, rect.h - 24), border_radius=3)
                text(screen, cls.title, 30, (255, 255, 255), topleft=(rect.x + 20, rect.y + 12))
                text(screen, cls.blurb, 19, (150, 160, 200), topleft=(rect.x + 20, rect.y + 44))
                best = BEST.get(cls.title)
                text(screen, f"Best {best}" if best else "Not played yet", 20, cls.color, topleft=(rect.x + 20, rect.y + 64))
                text(screen, str((i + 1) % 10), 20, (90, 100, 150), topright=(rect.right - 12, rect.y + 8))
        else:
            # ---------------- playing ----------------
            if game.over:
                game.over_t += dt
            else:
                game.update(dt)
            game.draw(screen)
            if game.over:
                screen.blit(dim, (0, 0))
                text(screen, game.msg, 52, (255, 100, 100), center=(W / 2, 230))
                text(screen, f"Score: {int(game.score)}", 40, (255, 255, 255), center=(W / 2, 300))
                text(screen, f"Best: {BEST.get(game.title, 0)}", 28, (200, 210, 255), center=(W / 2, 340))
                if game.over_t > 0.5:
                    text(screen, "Tap or press SPACE to play again", 28, (200, 200, 255), center=(W / 2, 400))
                    text(screen, "MENU (top right) or ESC for all games", 22, (150, 160, 210), center=(W / 2, 436))
            pygame.draw.rect(screen, (40, 44, 80), menu_btn, border_radius=8)
            pygame.draw.rect(screen, (120, 130, 200), menu_btn, 2, border_radius=8)
            text(screen, "MENU", 22, (230, 235, 255), center=menu_btn.center)

        pygame.display.flip()
        await asyncio.sleep(0)       # REQUIRED for browser (pygbag)

    pygame.quit()


asyncio.run(main())