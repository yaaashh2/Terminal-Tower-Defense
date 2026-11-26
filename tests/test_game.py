import unittest

from engine import GameEngine
from entities import Tower
from graph_pathfinder import GridGraph
from min_heap import MinHeap
from cli_renderer import execute_command, render


class MinHeapTests(unittest.TestCase):
    def test_orders_values_and_tracks_size(self):
        heap = MinHeap()
        for value in (8, 2, 6, 1, 4):
            heap.push(value)
        self.assertEqual(heap.peek(), 1)
        self.assertEqual(heap.size(), 5)
        self.assertEqual([heap.pop() for _ in range(5)], [1, 2, 4, 6, 8])
        self.assertEqual(heap.size(), 0)


class PathfindingTests(unittest.TestCase):
    def test_weighted_routes_avoid_mud(self):
        graph = GridGraph(
            ["S~~B", "...."],
            (0, 0),
            (0, 3),
        )
        path, cost, _ = graph.shortest_path_a_star(graph.spawn, graph.base)
        self.assertEqual(cost, 5)
        self.assertEqual(path, [(0, 0), (1, 0), (1, 1), (1, 2), (1, 3), (0, 3)])
        distances, _ = graph.reverse_dijkstra()
        self.assertEqual(distances[graph.spawn], cost)

    def test_tower_build_and_sale_reroute_enemies(self):
        engine = GameEngine()
        engine._spawn_enemy("grunt")
        engine.step()
        start = engine.enemies[0].position
        direct = engine.enemies[0].path[:]
        position = next(
            tile for tile in direct[1:-1]
            if engine.graph.terrain[tile[0]][tile[1]] == "."
        )
        engine.build("C", *position)
        self.assertNotEqual(engine.enemies[0].path, direct)
        self.assertEqual(engine.enemies[0].path[0], start)
        engine.sell(*position)
        self.assertEqual(engine.enemies[0].path, direct)

    def test_rejects_tower_that_seals_spawn_route(self):
        engine = GameEngine()
        engine.towers[(4, 1)] = Tower("C", (4, 1))
        engine.towers[(6, 1)] = Tower("C", (6, 1))
        before_gold = engine.gold
        with self.assertRaisesRegex(ValueError, "block a route"):
            engine.build("C", 5, 2)
        self.assertEqual(engine.gold, before_gold)


class WaveAndTargetTests(unittest.TestCase):
    def test_path_command_toggles_path_overlay(self):
        engine = GameEngine()
        self.assertNotIn("*", render(engine))
        execute_command(engine, "path")
        self.assertIn("*", render(engine))

    def test_wave_schedule_is_tick_ordered(self):
        engine = GameEngine()
        engine.start_wave()
        spawn_times = []
        while engine.spawn_queue:
            spawn_times.append(engine.spawn_queue.pop()[0])
        self.assertEqual(spawn_times, sorted(spawn_times))
        self.assertEqual(len(spawn_times), len(set(spawn_times)))

    def test_first_target_is_closest_to_base(self):
        engine = GameEngine()
        tower_position = (5, 10)
        engine.build("C", *tower_position)
        engine._spawn_enemy("grunt")
        first = engine.enemies[0]
        engine._spawn_enemy("grunt")
        second = engine.enemies[1]
        first.position = (5, 8)
        second.position = (5, 12)
        engine.distances, _ = engine.graph.reverse_dijkstra(blocked=engine._blocked())
        self.assertIs(engine._select_target(engine.towers[tower_position]), second)


if __name__ == "__main__":
    unittest.main()
