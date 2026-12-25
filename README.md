 🎮 Arcade 10

Ten mini games in one app, built with **Python** and **pygame-ce**. It runs on a PC, in any browser, and on phones with touch controls.

 ▶️ [Play it online](https://pratiksha9994.github.io/Arcade10/)

> The first load takes 10 to 30 seconds while the Python runtime downloads. Tap the screen once to start. On a phone, use "Add to Home screen" to get an app icon.

---

 Games

| # | Game | Controls |
|---|------|----------|
| 1 | **Snake** | Arrow keys / WASD, or swipe |
| 2 | **Pong** | Mouse / finger drag, or arrow keys (vs AI) |
| 3 | **Flap** | Tap or SPACE to fly through the pipes |
| 4 | **Breakout** | Mouse / arrows to move, tap or SPACE to launch |
| 5 | **Memory** | Tap cards to find all 8 pairs |
| 6 | **Tic-Tac-Toe** | Tap a cell (you are X, the computer is O) |
| 7 | **2048** | Arrow keys or swipe |
| 8 | **Minesweeper** | Tap to reveal, "Flag mode" button or right-click to flag |
| 9 | **Invaders** | Move to aim, your ship fires automatically |
| 10 | **Whack-a-Mole** | Tap moles, avoid the bombs, 30 seconds |

In the menu, tap a game or press **1-9** and **0**. Use the **MENU** button or **ESC** to go back.

 Run locally

```bash
pip install pygame-ce
python main.py
```

 Build a Windows app

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name Arcade10 main.py
```

The app is created at `dist/Arcade10.exe`.

 Build the web version

```bash
pip install pygbag
python -m pygbag --build .
```

The web files are created in `build/web`. Serve them with GitHub Pages, or test locally with `python -m pygbag .` and open `http://localhost:8000`.

## Project structure

```
arcade10/
├── main.py      # menu / launcher and main loop
├── common.py    # shared helpers (text, swipe detection, Base game class)
├── games1.py    # Snake, Pong, Flap, Breakout, Memory
├── games2.py    # Tic-Tac-Toe, 2048, Minesweeper, Invaders, Whack-a-Mole
└── docs/        # web build served by GitHub Pages
```

Every game is a class with `handle()`, `update()` and `draw()` methods, so adding an eleventh game means writing one class and adding it to the `GAMES` list in `main.py`.

 Built with

- Python 3
- pygame-ce
- pygbag (WebAssembly build for the browser)
- PyInstaller (Windows `.exe`)

Author

Made by Pratiksha ([@pratiksha9994](https://github.com/pratiksha9994))


