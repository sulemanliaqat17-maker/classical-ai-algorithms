# Classical AI Algorithms

<img src="assets/banner.svg" alt="Classical AI Algorithms" width="100%">

[![checks](https://github.com/sulemanliaqat17-maker/classical-ai-algorithms/actions/workflows/checks.yml/badge.svg)](https://github.com/sulemanliaqat17-maker/classical-ai-algorithms/actions/workflows/checks.yml)

Four AI problems solved by writing the algorithms by hand.

| Project | Method | Run it |
|---|---|---|
| [Path-finding visualiser](pathfinding) | BFS, DFS, uniform-cost, depth-limited, iterative deepening and bidirectional search, animated on a grid. It plans again when a new obstacle blocks the way | `python pathfinding/pathfinder.py` |
| [Sudoku solver](sudoku-csp) | Constraint satisfaction: AC-3, forward checking and the fewest-options-first rule, with backtracking only when needed | `python sudoku-csp/sudoku.py` |
| [Unbeatable tic-tac-toe](tic-tac-toe-minimax) | Minimax with alpha-beta pruning. Two perfect players always draw | `python tic-tac-toe-minimax/tictactoe.py` |
| [Clustering](clustering) | K-Means and K-Medoids from scratch in NumPy, next to scikit-learn | `jupyter notebook clustering/clustering.ipynb` |

A browser version of the replanning idea runs live on [my portfolio](https://muhammad-suleman-ai.vercel.app/#courses).

## Set up

```bash
pip install -r requirements.txt
```

## What I learned from the results

- **Sudoku:** checking constraints early does most of the work. The hardest puzzle here still needed 599 backtracking calls.
- **Clustering:** my K-Means ended with an error 28% higher than scikit-learn's. It starts from one set of random centres, so it can settle on a weaker answer, while scikit-learn uses smarter starting points.

## Tests

```bash
pytest -q
```

They check that every Sudoku solution is valid and keeps the given numbers, and that perfect play ends in a draw.

The clustering notebook was written with Muhammad Sumair.

---

Built by [Muhammad Suleman](https://github.com/sulemanliaqat17-maker). [See more of my work](https://muhammad-suleman-ai.vercel.app).
