# Terminal Tower Defense

Defend your base on a weighted grid, one command and one simulation tick at a time.

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Platform: terminal](https://img.shields.io/badge/platform-terminal-lightgrey)](#quick-start)
[![License: not specified](https://img.shields.io/badge/license-not%20specified-lightgrey)](#license)
[![GitHub stars](https://img.shields.io/github/stars/ghostyash18/Terminal-Tower-Defense)](https://github.com/ghostyash18/Terminal-Tower-Defense/stargazers)

## 🎮 Demo

<!-- TODO: Record a gameplay clip and add it at docs/demo.gif. -->
![Terminal Tower Defense gameplay](docs/demo.gif)

To make the GIF, record a terminal session with [asciinema](https://asciinema.org/) and convert it with [agg](https://github.com/asciinema/agg), or capture it with [VHS](https://github.com/charmbracelet/vhs). The demo file is not in the repository yet.

## 🏰 About

Terminal Tower Defense is a turn-based Python game where you place towers to stop enemy waves from reaching your base. Its terminal interface makes the board, commands, and simulation state visible as text, while the game logic exercises weighted-grid pathfinding and a custom binary min-heap.

## ✨ Features

- Fixed 11 × 21 grid with walls, open ground, and slower mud.
- Cannon, Sniper, and Frost towers; upgrade, sell, and choose targeting priority.
- Three enemy types and increasingly large, tick-scheduled waves.
- Weighted path costs, A* and reverse-Dijkstra implementations, and dynamic rerouting.
- Build validation prevents blocking the spawn or an active enemy's route.
- Seven `unittest` cases; no third-party runtime packages.

## 🚀 Quick Start

### Requirements

- Python 3.8 or newer is the version stated in the project report. There is no package manifest or CI version matrix to verify the minimum; **TODO: verify the supported Python range in CI**.
- Git to clone the repository.
- No build step or `pip install` is required.

Clone the project:

```text
git clone https://github.com/ghostyash18/Terminal-Tower-Defense.git
cd Terminal-Tower-Defense
```

Run it on Linux or macOS:

```sh
python3 main.py
```

Run it on Windows PowerShell or Command Prompt (with the Python Launcher):

```powershell
py -3 main.py
```

Run the test suite from the repository directory:

```sh
python3 -m unittest discover -s tests -v
```

On Windows, use `py -3 -m unittest discover -s tests -v`.

## 🕹️ How to Play

Protect the base (`B`) from enemies entering at the spawn (`S`). You begin with **20 lives** and **180 gold**. Build towers on open ground or mud, start a wave, and advance the simulation with `step`. Towers automatically attack enemies in range; defeated enemies award gold, while each enemy that reaches the base costs one life.

The game ends when base lives reach zero. There is no programmed victory condition: waves continue to grow, so survival is open-ended. You can also leave with `quit` or `exit`.

The first wave contains 4 scouts, 2 grunts, and 1 tank. Wave `n` contains `3 + n` scouts, `2 + floor(n / 2)` grunts, and `1 + max(0, floor((n - 2) / 2))` tanks. Enemies in a wave are scheduled two ticks apart. A new wave can start after the previous wave's enemies have been defeated or have reached the base.

Coordinates are zero-based (`row`, then `column`). Ground costs 1 movement point to cross; mud costs 3. The displayed shortest-path cost is weighted by terrain. Enable the path overlay with `path`; `*` marks the current route.

## ⌨️ Controls

Enter one command at the `>` prompt. Type `help` in game to show the same command list.

| Command | Action |
| --- | --- |
| `build <tower> <row> <col>` | Build a Cannon (`C`), Sniper (`N`), or Frost (`F`) tower on open ground or mud. |
| `upgrade <row> <col>` | Upgrade the tower at that tile. |
| `sell <row> <col>` | Sell the tower for a partial gold refund. |
| `target <row> <col> <mode>` | Set targeting to `first`, `weakest`, or `strongest`. |
| `wave` | Schedule the next wave. |
| `step [n]` | Advance the simulation by `n` ticks; defaults to 1. |
| `path` | Toggle the shortest-path overlay. |
| `help` | Show available commands. |
| `quit` or `exit` | Leave the game. |

## 🗼 Towers and Enemies

Tower range uses Manhattan distance. Damage and range below are base stats; towers start at level 1.

| Tower | Symbol | Cost | Damage | Range | Cooldown | Special |
| --- | :---: | ---: | ---: | ---: | ---: | --- |
| Cannon | `C` | 45 | 12 | 4 | 2 ticks | — |
| Sniper | `N` | 70 | 30 | 7 | 4 ticks | — |
| Frost | `F` | 55 | 6 | 3 | 2 ticks | Slows the target to half speed for 3 ticks. |

Each upgrade costs `35 × current level`, adds 5 damage and 1 range, and reduces cooldown by 1 every two levels (to a minimum of 1 tick). Selling refunds `base tower cost × level // 2` gold.

| Enemy | Symbol | Health | Speed | Gold reward |
| --- | :---: | ---: | ---: | ---: |
| Scout | `s` | 24 | 2.0 | 8 |
| Grunt | `g` | 48 | 1.0 | 12 |
| Tank | `T` | 110 | 0.5 | 24 |

`first` targeting selects the enemy with the least remaining path cost to the base; `weakest` and `strongest` select by current health.

## ⚙️ Configuration and Customization

The map and starting values are defined in `GameEngine` in `engine.py`; tower and enemy stats are in `entities.py`. There is one built-in 11 × 21 map, with spawn at `(5, 1)` and base at `(5, 19)`. It contains impassable `X` walls, open `.` ground, and `~` mud. The renderer also uses `C`, `N`, and `F` for towers, `s`, `g`, and `T` for enemies, and `*` for the optional path overlay.

```text
XXXXXXXXXXXXXXXXXXXXX
X...................X
X...XXX.......XXX...X
X..~~~..............X
X........X..........X
XS.~~....X.....~~..BX
X........X..........X
X..............~~~..X
X...XXX.......XXX...X
X...................X
XXXXXXXXXXXXXXXXXXXXX
```

There are no configuration files, map loader, difficulty settings, or save files. Change the source constants to customize the game.

## 🗂️ Project Structure

```text
.
├── .gitignore              # Ignores Python bytecode caches
├── cli_renderer.py         # Text board renderer and interactive command loop
├── engine.py               # Map, economy, waves, combat, and game state
├── entities.py             # Tower and enemy stats, plus wave composition
├── graph_pathfinder.py     # Weighted grid, A*, and reverse-Dijkstra
├── main.py                 # Application entry point
├── min_heap.py             # Reusable binary min-heap
├── PROJECT_REPORT.md       # Project design, algorithms, and test report
├── README.md               # Project guide
├── SYNOPSIS.docx           # Project synopsis
└── tests/
    └── test_game.py        # Unit tests for heap, paths, waves, and targeting
```

## 🧰 Built With

- Python and its standard library (`dataclasses`, `typing`, and `unittest`).
- A custom generic binary min-heap, used for pathfinding frontiers, spawn scheduling, and target selection.
- Weighted-grid graph algorithms: A* for point-to-point paths and reverse-Dijkstra for rerouting and distance-to-base queries.

## 🛣️ Roadmap

- [ ] Add a finite campaign or explicit victory condition.
- [ ] Load multiple maps and difficulty settings from external configuration.
- [ ] Add save/load or replay support.
- [ ] Expand automated tests for combat, upgrades, selling refunds, and game-over behavior.
- [ ] Add a recorded gameplay demo.

## 🤝 Contributing

Contributions are welcome. Open an issue to discuss a change, then submit a pull request with a focused diff and tests for new behavior. Run the existing suite before submitting:

```sh
python3 -m unittest discover -s tests -v
```

On Windows, run `py -3 -m unittest discover -s tests -v`.

## 📄 License

No `LICENSE` file is present in this repository, so the project's reuse and distribution terms are not specified.

## 👤 Author

Repository maintainer: [@ghostyash18](https://github.com/ghostyash18).
