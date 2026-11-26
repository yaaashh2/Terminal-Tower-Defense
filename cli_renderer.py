"""ASCII renderer and command-line interface."""

from typing import List, Optional, Sequence, Tuple

from engine import GameEngine
from graph_pathfinder import Position


def render(engine: GameEngine) -> str:
    grid = [row[:] for row in engine.graph.terrain]
    path = set(engine.current_path) if engine.show_path else set()
    for row in range(engine.graph.rows):
        for col in range(engine.graph.cols):
            position = (row, col)
            if position in engine.towers:
                grid[row][col] = engine.towers[position].kind
            elif position in path and grid[row][col] in (".", "~"):
                grid[row][col] = "*"
    for enemy in engine.enemies:
        row, col = enemy.position
        grid[row][col] = enemy.symbol

    width = len(str(engine.graph.cols - 1))
    header = " " * (width + 2) + " ".join(
        str(col).rjust(width) for col in range(engine.graph.cols)
    )
    lines = [header]
    for row, values in enumerate(grid):
        lines.append(
            str(row).rjust(width) + "  " + " ".join(value.rjust(width) for value in values)
        )
    shortest = engine.distances.get(engine.graph.spawn, "unreachable")
    lines.extend(
        [
            "Wave: {} | Base lives: {} | Gold: {} | Active enemies: {}".format(
                engine.wave, engine.lives, engine.gold, len(engine.enemies)
            ),
            "Tick: {} | Shortest path cost: {} | Pathfinding: {} nodes, {} heap ops".format(
                engine.tick,
                shortest,
                engine.last_path_stats.nodes_expanded,
                engine.last_path_stats.heap_operations,
            ),
            "Path display: {}".format("on" if engine.show_path else "off"),
        ]
    )
    return "\n".join(lines)


HELP = """Commands:
  build <C|N|F> <row> <col>  Build Cannon, Sniper, or Frost tower
  upgrade <row> <col>        Upgrade a tower's damage and range
  sell <row> <col>           Sell a tower for a partial refund
  target <row> <col> <mode>  Set mode: first, weakest, strongest
  wave                       Start the next wave
  step [n]                   Advance simulation by n ticks (default 1)
  path                       Toggle shortest-path display
  help                       Show this help
  quit                       Exit"""


def execute_command(engine: GameEngine, line: str) -> Tuple[bool, Optional[str]]:
    parts = line.strip().split()
    if not parts:
        return True, None
    command = parts[0].lower()
    if command in ("quit", "exit"):
        return False, "Goodbye."
    if command == "help":
        return True, HELP
    if command == "path":
        engine.show_path = not engine.show_path
        return True, "Shortest-path display {}.".format(
            "enabled" if engine.show_path else "disabled"
        )
    if command == "build" and len(parts) == 4:
        return True, engine.build(parts[1], int(parts[2]), int(parts[3]))
    if command in ("upgrade", "sell") and len(parts) == 3:
        row, col = int(parts[1]), int(parts[2])
        if command == "upgrade":
            return True, engine.upgrade(row, col)
        return True, engine.sell(row, col)
    if command == "target" and len(parts) == 4:
        return True, engine.set_target(int(parts[1]), int(parts[2]), parts[3])
    if command == "wave" and len(parts) == 1:
        return True, engine.start_wave()
    if command == "step" and len(parts) in (1, 2):
        return True, engine.step(int(parts[1]) if len(parts) == 2 else 1)
    raise ValueError("Unknown command or invalid arguments. Type 'help'.")


def run_cli() -> None:
    engine = GameEngine()
    print("Terminal Tower Defense — type 'help' for commands.")
    print(render(engine))
    while engine.lives > 0:
        try:
            line = input("\n> ")
            keep_running, message = execute_command(engine, line)
            if message:
                print(message)
            if not keep_running:
                return
            print(render(engine))
        except (ValueError, IndexError) as error:
            print("Error: {}".format(error))
    print("Game over: the base has fallen.")
