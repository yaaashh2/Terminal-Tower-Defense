# Terminal Tower Defense

A turn-based Python terminal game demonstrating a weighted grid graph, a reusable
binary min-heap, A* and reverse-Dijkstra pathfinding, dynamic rerouting, and
heap-scheduled enemy waves.

## Run

Requires Python 3.8 or newer; no third-party packages are needed.

```powershell
python main.py
```

Coordinates are zero-based. The default map is 11 x 21. Use `help` in the game
for commands and tower prices. Type `path` to toggle the spawn-to-base path.

## Tests

```powershell
python -m unittest discover -s tests -v
```

Ground movement and path costs use terrain weights (`.` = 1, `~` = 3); walls
and towers are impassable. Every build is checked against the spawn and all
active enemies before the map changes. Towers use Manhattan range. Enemy waves
become available after the previous wave has been cleared.
