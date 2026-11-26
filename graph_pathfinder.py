"""Weighted grid graph and explicit A*/reverse-Dijkstra pathfinding."""

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Set, Tuple

from min_heap import MinHeap

Position = Tuple[int, int]


@dataclass
class PathStats:
    nodes_expanded: int = 0
    heap_operations: int = 0


class GridGraph:
    TERRAIN_COSTS = {".": 1, "~": 3, "S": 1, "B": 1}
    DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))

    def __init__(self, rows: List[str], spawn: Position, base: Position) -> None:
        if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError("Map must be a non-empty rectangle")
        self.rows = len(rows)
        self.cols = len(rows[0])
        self.terrain = [list(row) for row in rows]
        self.spawn = spawn
        self.base = base
        if not self.is_walkable(spawn, set()) or not self.is_walkable(base, set()):
            raise ValueError("Spawn and base must be walkable")

    def in_bounds(self, position: Position) -> bool:
        row, col = position
        return 0 <= row < self.rows and 0 <= col < self.cols

    def is_walkable(self, position: Position, blocked: Set[Position]) -> bool:
        if not self.in_bounds(position) or position in blocked:
            return False
        return self.terrain[position[0]][position[1]] != "X"

    def tile_cost(self, position: Position) -> int:
        tile = self.terrain[position[0]][position[1]]
        if tile not in self.TERRAIN_COSTS:
            raise ValueError("No terrain cost for tile {!r}".format(tile))
        return self.TERRAIN_COSTS[tile]

    def neighbors(
        self, position: Position, blocked: Optional[Set[Position]] = None
    ) -> Iterable[Position]:
        obstacles = blocked or set()
        row, col = position
        for dr, dc in self.DIRECTIONS:
            neighbor = (row + dr, col + dc)
            if self.is_walkable(neighbor, obstacles):
                yield neighbor

    def reverse_dijkstra(
        self, goal: Optional[Position] = None, blocked: Optional[Set[Position]] = None
    ) -> Tuple[Dict[Position, int], PathStats]:
        destination = goal or self.base
        obstacles = blocked or set()
        if not self.is_walkable(destination, obstacles):
            return {}, PathStats()

        distances: Dict[Position, int] = {destination: 0}
        frontier: MinHeap[Tuple[int, int, Position]] = MinHeap()
        sequence = 0
        frontier.push((0, sequence, destination))
        stats = PathStats(heap_operations=1)

        while frontier:
            distance, _, current = frontier.pop()
            stats.heap_operations += 1
            if distance != distances.get(current):
                continue
            stats.nodes_expanded += 1
            for predecessor in self.neighbors(current, obstacles):
                candidate = distance + self.tile_cost(current)
                if candidate < distances.get(predecessor, float("inf")):
                    distances[predecessor] = candidate
                    sequence += 1
                    frontier.push((candidate, sequence, predecessor))
                    stats.heap_operations += 1
        return distances, stats

    def path_from_distances(
        self,
        start: Position,
        goal: Position,
        distances: Dict[Position, int],
        blocked: Optional[Set[Position]] = None,
    ) -> List[Position]:
        obstacles = blocked or set()
        if start not in distances:
            return []
        path = [start]
        current = start
        while current != goal:
            choices = []
            for neighbor in self.neighbors(current, obstacles):
                if neighbor in distances and distances[current] == (
                    self.tile_cost(neighbor) + distances[neighbor]
                ):
                    choices.append(neighbor)
            if not choices:
                return []
            current = min(choices)
            path.append(current)
        return path

    def shortest_path_a_star(
        self,
        start: Position,
        goal: Position,
        blocked: Optional[Set[Position]] = None,
    ) -> Tuple[List[Position], Optional[int], PathStats]:
        obstacles = blocked or set()
        if not self.is_walkable(start, obstacles) or not self.is_walkable(goal, obstacles):
            return [], None, PathStats()

        def heuristic(position: Position) -> int:
            return abs(position[0] - goal[0]) + abs(position[1] - goal[1])

        frontier: MinHeap[Tuple[int, int, Position]] = MinHeap()
        costs: Dict[Position, int] = {start: 0}
        came_from: Dict[Position, Position] = {}
        sequence = 0
        frontier.push((heuristic(start), sequence, start))
        stats = PathStats(heap_operations=1)

        while frontier:
            _, _, current = frontier.pop()
            stats.heap_operations += 1
            stats.nodes_expanded += 1
            if current == goal:
                path = [goal]
                while path[-1] != start:
                    path.append(came_from[path[-1]])
                path.reverse()
                return path, costs[goal], stats
            for neighbor in self.neighbors(current, obstacles):
                candidate = costs[current] + self.tile_cost(neighbor)
                if candidate < costs.get(neighbor, float("inf")):
                    costs[neighbor] = candidate
                    came_from[neighbor] = current
                    sequence += 1
                    frontier.push((candidate + heuristic(neighbor), sequence, neighbor))
                    stats.heap_operations += 1
        return [], None, stats
