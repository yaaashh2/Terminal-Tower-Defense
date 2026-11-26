# A Project Synopsis on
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

## ABSTRACT

Shortest-path algorithms and priority queues are foundational topics in Data Structures and Algorithms (DSA), yet studying them solely through static textbook problems often makes their runtime behavior hard to visualize. **Terminal Tower Defense** is a turn-based, command-line strategy simulation written entirely in standard Python (using no third-party libraries) to demonstrate how a custom **Binary Min-Heap**, a **Weighted Grid Graph**, **A\*** search, and **Reverse Dijkstra** work together in a live interactive system.

The game models an `11 × 21` map as an orthogonally connected weighted graph where open ground (`.`), spawn (`S`), and base (`B`) carry movement cost `1`, mud (`~`) carries movement cost `3`, and walls (`X`) or player-built towers act as impassable obstacles. A custom `MinHeap` powers three subsystems: pathfinding frontiers, tick-ordered enemy wave scheduling, and tower target selection (`first`, `weakest`, `strongest`). Every tower placement is validated before committing so that no build can seal off the spawn or trap any active enemy, and valid builds or sales dynamically reroute all active enemies from their current tile.

---

## 1. INTRODUCTION

Interactive simulations provide an intuitive environment for analyzing algorithmic trade-offs. In a tower defense game, every player action directly alters the underlying graph topology, forcing immediate path recalculation, priority queue updates, and bounded simulation ticks. Designing this system inside a terminal interface keeps the focus strictly on data structures, algorithm correctness, instrumentation (`nodes_expanded`, `heap_operations`), and modular software engineering.

### 1.1 Problem Statement
Static pathfinding demos compute a single route on a fixed map and terminate. In real-world routing and simulation systems (such as network routing, robotics, and game AI), obstacles appear dynamically, terrain traversal costs vary, and multiple entities must be scheduled and prioritized concurrently without violating reachability invariants. The objective of this project is to build a self-contained terminal simulation where:
1. Terrain weights influence optimal route selection.
2. Obstacle placement dynamically triggers path recalculation while enforcing non-blocking invariants.
3. All priority ordering (path search, wave spawning, and target prioritization) is driven by a custom-built binary min-heap rather than opaque library calls.

### 1.2 Scope of the Project
The project is a deterministic, turn-based terminal application supporting:
- Rendering an `11 × 21` ASCII grid with zero-based `(row, col)` coordinates and live telemetry (`Wave`, `Base lives`, `Gold`, `Active enemies`, `Tick`, `Shortest path cost`, `Pathfinding` node/heap counts).
- Building, upgrading, selling, and configuring targeting modes (`first`, `weakest`, `strongest`) for three tower types: **Cannon (`C`)**, **Sniper (`N`)**, and **Frost (`F`)**.
- Spawning escalating waves of **Scouts (`s`)**, **Grunts (`g`)**, and **Tanks (`T`)** using a min-heap spawn schedule.
- Advancing simulation state manually (`step [n]`) and toggling live shortest-path overlay (`path`).
- Automated unit testing using Python's built-in `unittest` framework.

---

## 2. TECHNOLOGIES USED

| Item | Details | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.8+ (standard library only) | Core simulation, DSA modules, CLI, and tests |
| **Data Structures** | Custom Binary `MinHeap`, Adjacency/Grid Graph, Dictionaries/Sets | Priority queues, weighted graph representation, $O(1)$ lookup |
| **Algorithms** | Reverse Dijkstra, Weighted A\* (Manhattan heuristic) | Shortest weighted path, distance field, build validation, rerouting |
| **Interface** | ASCII Terminal Renderer & REPL (`cli_renderer.py`) | Interactive map display and command dispatch |
| **Testing** | `unittest` (`tests/test_game.py`) | Automated verification of heap, pathfinding, rerouting, and wave rules |

---

## 3. METHODOLOGY & ALGORITHM DESIGN

1. **Custom Binary Min-Heap (`min_heap.py`):** Implemented from scratch using a Python list (`_items`) with parent-child index arithmetic (`(i - 1) // 2`, `2*i + 1`, `2*i + 2`) supporting `push`, `pop`, `peek`, and `size`.
2. **Weighted Grid Graph (`graph_pathfinder.py`):** `GridGraph` treats valid tiles as vertices connected orthogonally in 4 directions (`N, E, S, W`) with edge weights determined by destination terrain cost (`1` for `.`/`S`/`B`, `3` for `~`).
3. **Reverse Dijkstra & A\* (`graph_pathfinder.py`):**
   - `reverse_dijkstra()` runs Dijkstra starting from the base `B` outward, producing a distance map `distances[pos]` to every reachable tile in a single pass. This distance field drives path reconstruction, reachability checks, and `"first"` target selection.
   - `shortest_path_a_star()` uses `f(n) = g(n) + h(n)` with an admissible Manhattan heuristic `h(n) = |r1 - r2| + |c1 - c2|` for point-to-point shortest paths.
4. **Build Validation & Dynamic Rerouting (`engine.py`):** Before placing a tower, `GameEngine.build()` computes `reverse_dijkstra` on the proposed obstacle set. If `spawn` or any active enemy is absent from `distances`, the placement is rejected without modifying gold or the map. Otherwise, all active enemies receive updated paths from their current coordinates.

### Time Complexity Summary
Let $V = R \times C$ be the number of grid tiles ($11 \times 21 = 231$), $E \le 4V$ be orthogonal edges, $K$ be active enemies, and $T$ be towers.

| Operation / Module | Technique Used | Time Complexity |
| :--- | :--- | :--- |
| `MinHeap.push` / `MinHeap.pop` | Binary heap sift-up / sift-down | $O(\log n)$ |
| `MinHeap.peek` / `MinHeap.size` | Array index / length access | $O(1)$ |
| `reverse_dijkstra` | Dijkstra with `MinHeap` | $O(V \log V)$ |
| `shortest_path_a_star` | Weighted A\* with Manhattan heuristic | $O(V \log V)$ worst-case |
| `build` / `sell` (rerouting) | `reverse_dijkstra` + path rebuild for $K$ enemies | $O(V \log V + K \cdot V)$ |
| `start_wave` | Push $W$ scheduled spawns into `MinHeap` | $O(W \log W)$ |
| `_select_target` (per tower) | Scan $K$ enemies + `MinHeap` push/pop | $O(K \log K)$ |
| `step` (1 simulation tick) | Spawn pop + $T$ tower fires + $K$ enemy moves | $O(T \cdot K \log K + K)$ |

---

## 4. SYSTEM FLOW & ARCHITECTURE

```mermaid
flowchart TD
    Start([Start: python main.py]) --> Init[Initialize GameEngine & Reverse Dijkstra]
    Init --> Render[Render 11x21 ASCII Grid & Telemetry]
    Render --> Input[Read User Command at > Prompt]
    Input --> Check{Command Type}
    Check -->|build / sell| Validate[Run Reverse Dijkstra on Proposed Map]
    Validate -->|Path Exists| UpdateMap[Commit Change & Reroute Enemies]
    Validate -->|Blocked| Reject[Reject Action & Print Error]
    Check -->|wave| Schedule[Push Enemy Spawns into MinHeap]
    Check -->|step n| Tick[Pop Due Spawns, Fire Towers, Move Enemies]
    Check -->|upgrade / target / path| State[Update Tower or Display Flag]
    UpdateMap --> Render
    Reject --> Render
    Schedule --> Render
    Tick --> Alive{Base Lives > 0?}
    State --> Render
    Alive -->|Yes| Render
    Alive -->|No| GameOver([Game Over])
    Check -->|quit| End([Exit])
```

---

## 5. EXPECTED OUTCOME & APPLICATIONS

### Expected Outcome
- A fully playable, standard-library-only Python terminal Tower Defense game with deterministic simulation ticks.
- Clear instrumentation showing path cost, nodes expanded, and heap operations after every map update.
- Passing unit tests covering heap ordering, weighted mud avoidance, build-blocking rejection, dynamic rerouting, wave tick scheduling, and target prioritization.

### Applications
- **DSA Classroom Demonstration:** Live visualization of weighted graphs, Dijkstra/A\*, and binary heaps.
- **Game AI & Simulation Prototyping:** Reusable `MinHeap` and `GridGraph` components applicable to grid robotics, maze solvers, and logistics routing.

---

## 6. CONCLUSION & FUTURE ENHANCEMENTS

**Conclusion:** Terminal Tower Defense successfully bridges theoretical Data Structures & Algorithms with interactive software design. By implementing `MinHeap`, weighted `GridGraph`, `reverse_dijkstra`, and `shortest_path_a_star` from scratch, the project makes algorithmic efficiency and dynamic graph updates directly observable in the terminal.

**Future Enhancements:**
- Support loading custom maps from external `.txt`/`.json` files.
- Add flying enemies (ignoring ground obstacles) or area-of-effect (splash) towers.
- Implement save/load game snapshots and automated wave replay logs.
- Add an A\* vs. Dijkstra side-by-side node-expansion comparison command.

---

## REFERENCES

1. T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein, *Introduction to Algorithms*, 4th ed. MIT Press, 2022.
2. R. Sedgewick and K. Wayne, *Algorithms*, 4th ed. Addison-Wesley, 2011.
3. P. E. Hart, N. J. Nilsson, and B. Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths," *IEEE Transactions on Systems Science and Cybernetics*, vol. 4, no. 2, pp. 100–107, 1968.
4. Python Software Foundation, "Python 3 Standard Library Documentation (`dataclasses`, `typing`, `unittest`)," [Online]. Available: https://docs.python.org/3/
