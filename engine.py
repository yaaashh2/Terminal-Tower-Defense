"""Game state and simulation rules."""

from typing import Dict, List, Optional, Set, Tuple

from entities import ENEMY_TYPES, TOWER_SPECS, Enemy, Tower, wave_composition
from graph_pathfinder import GridGraph, PathStats, Position
from min_heap import MinHeap


class GameEngine:
    def __init__(self) -> None:
        rows, spawn, base = self.default_map()
        self.graph = GridGraph(rows, spawn, base)
        self.towers: Dict[Position, Tower] = {}
        self.enemies: List[Enemy] = []
        self.spawn_queue: MinHeap[Tuple[int, int, str]] = MinHeap()
        self._spawn_sequence = 0
        self._enemy_sequence = 0
        self.tick = 0
        self.wave = 0
        self.wave_active = False
        self.lives = 20
        self.gold = 180
        self.show_path = False
        self.last_path_stats = PathStats()
        self.distances, self.last_path_stats = self.graph.reverse_dijkstra()
        self.current_path = self.graph.path_from_distances(
            self.graph.spawn, self.graph.base, self.distances
        )

    @staticmethod
    def default_map() -> Tuple[List[str], Position, Position]:
        rows, cols = 11, 21
        grid = [["." for _ in range(cols)] for _ in range(rows)]
        for row in range(rows):
            grid[row][0] = "X"
            grid[row][-1] = "X"
        for col in range(cols):
            grid[0][col] = "X"
            grid[-1][col] = "X"
        for row, col in ((2, 4), (2, 5), (2, 6), (2, 14), (2, 15),
                         (2, 16), (8, 4), (8, 5), (8, 6), (8, 14),
                         (8, 15), (8, 16), (4, 9), (5, 9), (6, 9)):
            grid[row][col] = "X"
        for row, col in ((3, 3), (3, 4), (3, 5), (7, 15), (7, 16),
                         (7, 17), (5, 3), (5, 4), (5, 15), (5, 16)):
            grid[row][col] = "~"
        spawn, base = (5, 1), (5, 19)
        grid[spawn[0]][spawn[1]] = "S"
        grid[base[0]][base[1]] = "B"
        return ["".join(row) for row in grid], spawn, base

    def _blocked(self, extra: Optional[Set[Position]] = None) -> Set[Position]:
        blocked = set(self.towers)
        if extra:
            blocked.update(extra)
        return blocked

    def _refresh_paths(self, blocked: Optional[Set[Position]] = None) -> bool:
        obstacles = self._blocked() if blocked is None else blocked
        distances, stats = self.graph.reverse_dijkstra(blocked=obstacles)
        if self.graph.spawn not in distances:
            return False
        if any(enemy.position not in distances for enemy in self.enemies):
            return False
        self.distances = distances
        self.last_path_stats = stats
        self.current_path = self.graph.path_from_distances(
            self.graph.spawn, self.graph.base, distances, obstacles
        )
        for enemy in self.enemies:
            enemy.path = self.graph.path_from_distances(
                enemy.position, self.graph.base, distances, obstacles
            )
            enemy.movement_progress = 0.0
        return True

    def build(self, kind: str, row: int, col: int) -> str:
        kind = kind.upper()
        if kind not in TOWER_SPECS:
            raise ValueError("Tower type must be C, N, or F")
        position = (row, col)
        if not self.graph.in_bounds(position):
            raise ValueError("Coordinates are outside the map")
        if self.gold < TOWER_SPECS[kind].cost:
            raise ValueError("Not enough gold")
        if position in self.towers:
            raise ValueError("A tower already occupies that tile")
        tile = self.graph.terrain[row][col]
        if tile not in (".", "~"):
            raise ValueError("Towers can only be built on open ground or mud")
        proposed = self._blocked({position})
        distances, stats = self.graph.reverse_dijkstra(blocked=proposed)
        if self.graph.spawn not in distances or any(
            enemy.position not in distances for enemy in self.enemies
        ):
            raise ValueError("Build rejected: it would block a route to the base")
        self.towers[position] = Tower(kind, position)
        self.gold -= TOWER_SPECS[kind].cost
        self.distances = distances
        self.last_path_stats = stats
        self.current_path = self.graph.path_from_distances(
            self.graph.spawn, self.graph.base, distances, proposed
        )
        for enemy in self.enemies:
            enemy.path = self.graph.path_from_distances(
                enemy.position, self.graph.base, distances, proposed
            )
            enemy.movement_progress = 0.0
        return "Built {} tower at ({}, {}).".format(kind, row, col)

    def sell(self, row: int, col: int) -> str:
        position = (row, col)
        tower = self.towers.get(position)
        if tower is None:
            raise ValueError("No tower at ({}, {})".format(row, col))
        del self.towers[position]
        refund = TOWER_SPECS[tower.kind].cost * tower.level // 2
        self.gold += refund
        if not self._refresh_paths():
            raise RuntimeError("Removing a tower unexpectedly made a path unreachable")
        return "Sold tower at ({}, {}) for {} gold.".format(row, col, refund)

    def upgrade(self, row: int, col: int) -> str:
        tower = self.towers.get((row, col))
        if tower is None:
            raise ValueError("No tower at ({}, {})".format(row, col))
        cost = 35 * tower.level
        if self.gold < cost:
            raise ValueError("Upgrade costs {} gold".format(cost))
        self.gold -= cost
        tower.level += 1
        return "Tower upgraded to level {}.".format(tower.level)

    def set_target(self, row: int, col: int, mode: str) -> str:
        tower = self.towers.get((row, col))
        if tower is None:
            raise ValueError("No tower at ({}, {})".format(row, col))
        mode = mode.lower()
        if mode not in ("first", "weakest", "strongest"):
            raise ValueError("Target mode must be first, weakest, or strongest")
        tower.target_mode = mode
        return "Target mode set to {}.".format(mode)

    def start_wave(self) -> str:
        if self.wave_active or self.enemies:
            raise ValueError("The current wave is still in progress")
        self.wave += 1
        self.wave_active = True
        for index, kind in enumerate(wave_composition(self.wave)):
            self._spawn_sequence += 1
            self.spawn_queue.push((self.tick + index * 2, self._spawn_sequence, kind))
        return "Wave {} scheduled: {} enemies.".format(self.wave, len(self.spawn_queue))

    def _spawn_enemy(self, kind: str) -> None:
        stats = ENEMY_TYPES[kind]
        self._enemy_sequence += 1
        enemy = Enemy(
            identifier=self._enemy_sequence,
            kind=kind,
            position=self.graph.spawn,
            hp=stats["hp"],
            max_hp=stats["hp"],
            movement_speed=stats["speed"],
            reward=stats["reward"],
        )
        enemy.path = self.graph.path_from_distances(
            enemy.position, self.graph.base, self.distances, self._blocked()
        )
        self.enemies.append(enemy)

    def _select_target(self, tower: Tower) -> Optional[Enemy]:
        candidates = [
            enemy for enemy in self.enemies
            if abs(enemy.position[0] - tower.position[0])
            + abs(enemy.position[1] - tower.position[1]) <= tower.range
        ]
        if not candidates:
            return None
        priority = MinHeap[Tuple[float, int, Enemy]]()
        for enemy in candidates:
            if tower.target_mode == "first":
                key = (self.distances.get(enemy.position, float("inf")), enemy.identifier)
            elif tower.target_mode == "weakest":
                key = (enemy.hp, enemy.identifier)
            else:
                key = (-enemy.hp, enemy.identifier)
            priority.push((key[0], key[1], enemy))
        return priority.pop()[2]

    def _fire_towers(self) -> None:
        for tower in self.towers.values():
            if tower.cooldown_left > 0:
                tower.cooldown_left -= 1
                continue
            target = self._select_target(tower)
            if target is None:
                continue
            target.hp -= tower.damage
            slow_ticks = TOWER_SPECS[tower.kind].slow_ticks
            if slow_ticks:
                target.slow_ticks = max(target.slow_ticks, slow_ticks)
            tower.cooldown_left = tower.cooldown

    def _move_enemies(self) -> None:
        survivors: List[Enemy] = []
        for enemy in self.enemies:
            if enemy.hp <= 0:
                self.gold += enemy.reward
                continue
            if enemy.slow_ticks > 0:
                enemy.slow_ticks -= 1
                speed = enemy.movement_speed * 0.5
            else:
                speed = enemy.movement_speed
            enemy.movement_progress += speed
            while enemy.path and enemy.position != self.graph.base:
                next_position = enemy.path[1] if len(enemy.path) > 1 else self.graph.base
                terrain_cost = self.graph.tile_cost(next_position)
                if enemy.movement_progress < terrain_cost:
                    break
                enemy.movement_progress -= terrain_cost
                enemy.position = next_position
                enemy.path = enemy.path[1:] if len(enemy.path) > 1 else [self.graph.base]
            if enemy.position == self.graph.base:
                self.lives -= 1
            else:
                survivors.append(enemy)
        self.enemies = survivors
        if not self.spawn_queue and not self.enemies and self.wave_active:
            self.wave_active = False

    def step(self, count: int = 1) -> str:
        if count < 1:
            raise ValueError("Step count must be at least 1")
        for _ in range(count):
            self.tick += 1
            while self.spawn_queue and self.spawn_queue.peek()[0] <= self.tick:
                _, _, kind = self.spawn_queue.pop()
                self._spawn_enemy(kind)
            self._fire_towers()
            self._move_enemies()
        return "Advanced {} tick(s); now at tick {}.".format(count, self.tick)
