# A Project Report on
# TERMINAL TOWER DEFENSE
*(Weighted-Grid Pathfinding, Custom Binary Min-Heap & Dynamic Rerouting Engine)*

**Submitted in partial fulfillment for the award of degree of**  
**Bachelor of Technology**  
**Rajasthan Technical University, KOTA**  
**Session: 2026–2027**

---

**Submitted By:**
- Sonali Rawat — Roll No.: `25EJCCA803`
- Tanvee Mittal — Roll No.: `25EJCCA802`
- Nomika Nahar — Roll No.: `25EJCCA800`
- Tushti Sharma — Roll No.: `25EJCCA350`
- Tanushree Shaktawat — Roll No.: `256JCCA344`

**ITS Coordinator (CC):**  
Mr. Manoj Kumar Saini  
Assistant Professor

**Department of Computer Science & Engineering (Artificial Intelligence)**  
**Jaipur Engineering College and Research Centre (JECRC)**  
Shri Ram ki Nangal, via Sitapura RIICO, Tonk Road, Sukhpuria, Bambala, Jaipur, Rajasthan

---

## CANDIDATE'S DECLARATION

We hereby declare that the project work entitled **"Terminal Tower Defense"** submitted to **Jaipur Engineering College and Research Centre, Jaipur** (affiliated to **Rajasthan Technical University, Kota**) in partial fulfillment of the requirements for the award of the degree of **Bachelor of Technology** in Computer Science & Engineering (Artificial Intelligence) is an authentic record of our work carried out during the 3rd Semester DSA coursework (2026–2027) under the guidance of **Mr. Manoj Kumar Saini**.

---

## ACKNOWLEDGEMENT

We express our sincere gratitude to **Mr. Manoj Kumar Saini** (Assistant Professor & ITS Coordinator) and the faculty of the **Department of Computer Science & Engineering (Artificial Intelligence), JECRC** for their continuous guidance, feedback, and encouragement throughout the design, implementation, and testing of this Data Structures and Algorithms project.

---

## ABSTRACT

**Terminal Tower Defense** is a turn-based, command-line strategy game developed in **Python** using exclusively the standard library. The project serves as a practical demonstration of foundational Data Structures and Algorithms—specifically a custom **Binary Min-Heap**, a **Weighted Grid Graph**, **Reverse Dijkstra**, **Weighted A\*** search, and **Dynamic Rerouting**.

The simulation operates on an `11 × 21` zero-indexed grid with weighted terrain (`1` for `.`, `S`, and `B`; `3` for mud `~`) and impassable walls (`X`). Players defend their base (`B`) from wave-based enemies spawned at (`S`) by building and upgrading **Cannon (`C`)**, **Sniper (`N`)**, and **Frost (`F`)** towers. Every build operation performs pre-commit graph reachability validation so that neither the spawn nor any active enemy can be trapped, and dynamically recalculates paths for all active units. Live pathfinding metrics (`nodes_expanded`, `heap_operations`, `Shortest path cost`) are displayed after every turn, and all core behaviors are verified by an automated 7-case `unittest` suite.

---

## TABLE OF CONTENTS

1. Chapter 1: Introduction
2. Chapter 2: System Analysis & Requirements
3. Chapter 3: Data Structures, Algorithms & Architecture
4. Chapter 4: Module-by-Module Implementation
5. Chapter 5: Testing, Verification & Sample Execution
6. Chapter 6: Conclusion & Future Enhancements
7. References

---

## CHAPTER 1: INTRODUCTION

### 1.1 Background
Core graph algorithms such as Dijkstra's algorithm, A\* search, and binary heaps are central to computer science curricula. Implementing them inside a real-time or turn-based game loop forces strict attention to edge cases: changing graph weights/obstacles mid-execution, breaking ties deterministically, and keeping priority queues cleanly abstracted.

### 1.2 Objectives
- Implement a reusable, generic **Binary Min-Heap** (`MinHeap`) without relying on Python's `heapq` module.
- Model a 2D map with variable terrain costs as a weighted graph (`GridGraph`).
- Implement both **Reverse Dijkstra** (all-to-one distance field) and **Weighted A\*** (point-to-point heuristic search).
- Enforce **non-blocking build validation** and **dynamic rerouting** when towers are built or sold.
- Provide a clean, deterministic terminal CLI (`cli_renderer.py`) and an automated `unittest` suite (`tests/test_game.py`).

---

## CHAPTER 2: SYSTEM ANALYSIS & REQUIREMENTS

### 2.1 Functional Requirements
1. **Map & Terrain:** `11 × 21` grid with zero-based coordinates, Spawn at `(5, 1)`, Base at `(5, 19)`, mud clusters (`~`, cost `3`), internal wall barriers (`X`), and perimeter walls.
2. **Economy & Towers:** Starting gold `180` and base lives `20`. Players can build, upgrade (`35 × level` gold), sell (`cost × level // 2` refund), and configure targeting (`first`, `weakest`, `strongest`).
3. **Waves & Combat:** Escalating waves (`wave_composition`) with scheduled spawn ticks (`2` ticks apart), Manhattan-range targeting, tower cooldowns, Frost slowing (`50%` speed for `3` ticks), and gold rewards on enemy elimination.
4. **Commands:** `build`, `upgrade`, `sell`, `target`, `wave`, `step [n]`, `path`, `help`, `quit`/`exit`.

### 2.2 Software & Hardware Requirements
- **Software:** Python `3.8+` (no third-party `pip` packages required), any OS terminal (Windows PowerShell, CMD, Linux, macOS).
- **Hardware:** Minimal — any standard PC/laptop capable of running Python.

---

## CHAPTER 3: DATA STRUCTURES, ALGORITHMS & ARCHITECTURE

### 3.1 System Architecture

```mermaid
flowchart LR
    CLI[main.py / cli_renderer.py] --> Engine[engine.py: GameEngine]
    Engine --> Entities[entities.py: Tower, Enemy, Specs]
    Engine --> Graph[graph_pathfinder.py: GridGraph]
    Engine --> Heap[min_heap.py: MinHeap]
    Graph --> Heap
    Tests[tests/test_game.py] --> CLI
    Tests --> Engine
    Tests --> Graph
    Tests --> Heap
```

### 3.2 Core Data Structures & Algorithms

#### A. Custom Binary Min-Heap (`min_heap.py`)
`MinHeap(Generic[T])` stores items in a dynamic array (`self._items`) maintaining the heap property `items[(i - 1) // 2] <= items[i]`:
- **`push(item)`:** Appends at the end and sifts up in $O(\log n)$.
- **`pop()`:** Swaps root with the last element and sifts down in $O(\log n)$.
- **`peek()` / `size()`:** Returns minimum or length in $O(1)$.

It is reused across three distinct responsibilities:
1. Priority frontier in `reverse_dijkstra` and `shortest_path_a_star`.
2. Tick-ordered enemy wave queue (`spawn_queue`) keyed by `(spawn_tick, sequence, enemy_kind)`.
3. Tower target prioritization (`_select_target`) keyed by distance-to-base (`first`), `hp` (`weakest`), or `-hp` (`strongest`).

#### B. Weighted Grid Graph (`graph_pathfinder.py`)
`GridGraph` models walkable tiles as graph nodes with 4-neighbor orthogonal edges (`(-1,0), (0,1), (1,0), (0,-1)`):
- `TERRAIN_COSTS = {".": 1, "~": 3, "S": 1, "B": 1}`.
- Walls (`"X"`) and active tower coordinates (`blocked`) are excluded from `neighbors()`.

#### C. Reverse Dijkstra vs. Weighted A\*
- **Reverse Dijkstra (`reverse_dijkstra`):** Starts at `base` with cost `0` and relaxes predecessors outward (`candidate = distance + tile_cost(current)`). A single run populates `distances[pos]` for *all* reachable tiles, enabling:
  1. Instant reachability checks for `spawn` and every active enemy during `build()`.
  2. Deterministic path reconstruction via `path_from_distances()` (choosing `min(choices)` among optimal next hops).
  3. Accurate `"first"` targeting (smallest remaining path cost to `B`).
- **Weighted A\* (`shortest_path_a_star`):** Computes a single shortest path from `start` to `goal` prioritizing `candidate + heuristic(neighbor)`, where `heuristic` is Manhattan distance `|r1 - r2| + |c1 - c2|` (admissible since minimum tile cost is `1`).

#### D. Complexity Analysis

| Component | Operation | Time Complexity | Space Complexity |
| :--- | :--- | :--- | :--- |
| `MinHeap` | `push` / `pop` | $O(\log n)$ | $O(n)$ |
| `GridGraph` | `reverse_dijkstra` | $O(V \log V)$ | $O(V)$ |
| `GridGraph` | `shortest_path_a_star` | $O(V \log V)$ | $O(V)$ |
| `GameEngine` | `build` / `sell` reroute | $O(V \log V + K \cdot V)$ | $O(V)$ |
| `GameEngine` | `step` (1 tick) | $O(T \cdot K \log K + K)$ | $O(K + W)$ |

*(Where $V = 231$ tiles, $K =$ active enemies, $T =$ towers, $W =$ wave size.)*

---

## CHAPTER 4: MODULE-BY-MODULE IMPLEMENTATION

| File | Key Symbols | Responsibility |
| :--- | :--- | :--- |
| `main.py` | `run_cli()` | Application entry point launching the CLI loop |
| `min_heap.py` | `MinHeap` | Generic binary min-heap (`push`, `pop`, `peek`, `size`) |
| `graph_pathfinder.py` | `GridGraph`, `PathStats` | Weighted grid, `reverse_dijkstra`, `path_from_distances`, `shortest_path_a_star` |
| `entities.py` | `TowerSpec`, `Tower`, `Enemy`, `TOWER_SPECS`, `ENEMY_TYPES`, `wave_composition` | Tower/enemy definitions, upgrade scaling, and wave sizing |
| `engine.py` | `GameEngine` | Game state, map setup, build validation, rerouting, combat, movement, wave ticks |
| `cli_renderer.py` | `render`, `execute_command`, `run_cli`, `HELP` | ASCII grid rendering, path overlay (`*`), command parsing, error handling |
| `tests/test_game.py` | `MinHeapTests`, `PathfindingTests`, `WaveAndTargetTests` | Unit test suite covering DSA invariants and game rules |

### Tower & Enemy Specifications (`entities.py`)

| Tower | Symbol | Cost | Base Range | Base Damage | Cooldown | Special |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Cannon | `C` | `45` | `4` | `12` | `2` | Balanced DPS |
| Sniper | `N` | `70` | `7` | `30` | `4` | Long range, high burst |
| Frost | `F` | `55` | `3` | `6` | `2` | Applies `slow_ticks = 3` (50% speed) |

| Enemy | Symbol | HP | Speed | Gold Reward |
| :--- | :---: | :---: | :---: | :---: |
| Scout | `s` | `24` | `2.0` | `8` |
| Grunt | `g` | `48` | `1.0` | `12` |
| Tank | `T` | `110` | `0.5` | `24` |

---

## CHAPTER 5: TESTING, VERIFICATION & SAMPLE EXECUTION

### 5.1 Automated Unit Tests (`tests/test_game.py`)
Command executed:
```powershell
python -m unittest discover -s tests -v
```

Observed results:
1. `test_orders_values_and_tracks_size` (`MinHeapTests`) — **ok**
2. `test_rejects_tower_that_seals_spawn_route` (`PathfindingTests`) — **ok**
3. `test_tower_build_and_sale_reroute_enemies` (`PathfindingTests`) — **ok**
4. `test_weighted_routes_avoid_mud` (`PathfindingTests`) — **ok**
5. `test_first_target_is_closest_to_base` (`WaveAndTargetTests`) — **ok**
6. `test_path_command_toggles_path_overlay` (`WaveAndTargetTests`) — **ok**
7. `test_wave_schedule_is_tick_ordered` (`WaveAndTargetTests`) — **ok**

**Summary:** `Ran 7 tests in 0.013s — OK` (all 7 tests passed without skipped assertions).

### 5.2 Sample Gameplay Command Sequence
```text
> path
> build C 4 8
> build F 6 8
> build N 5 11
> wave
> step 5
```
Initial board telemetry observed on launch: `Wave: 0 | Base lives: 20 | Gold: 180 | Active enemies: 0`, `Tick: 0 | Shortest path cost: 22 | Pathfinding: 156 nodes, 328 heap ops`.

---

## CHAPTER 6: CONCLUSION & FUTURE ENHANCEMENTS

### 6.1 Conclusion
**Terminal Tower Defense** demonstrates how core DSA concepts—custom binary min-heaps, weighted graphs, Dijkstra's distance fields, and A\* search—directly power real-time pathfinding, obstacle validation, wave scheduling, and target prioritization inside a clean, dependency-free Python application.

### 6.2 Future Enhancements
- External map editor / JSON level loader for multi-stage campaigns.
- Additional tower mechanics (splash damage, chain lightning) and flying enemy types.
- Replay logging and side-by-side performance benchmarking of A\* vs. Dijkstra on larger grids.

---

## REFERENCES

1. T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein, *Introduction to Algorithms*, 4th ed. MIT Press, 2022.
2. R. Sedgewick and K. Wayne, *Algorithms*, 4th ed. Addison-Wesley, 2011.
3. P. E. Hart, N. J. Nilsson, and B. Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths," *IEEE Transactions on Systems Science and Cybernetics*, vol. 4, no. 2, pp. 100–107, 1968.
4. Python Software Foundation, "Python 3 Standard Library Documentation," [Online]. Available: https://docs.python.org/3/
