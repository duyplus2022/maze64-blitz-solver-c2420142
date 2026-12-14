# 64-Maze Blitz — Fastest Python Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/duyplus2022/maze64-blitz-solver-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/duyplus2022/maze64-blitz-solver-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for batches of up to 64 grid mazes (2–120 rows/columns each), written for the Make.fun **64-Maze Blitz: Fastest Python Solver Wins** bounty. It reads the single `.in` file from `MAKEFUN_INPUT_DIR` (default `/input`) and writes one answer per maze — the minimum number of 4-directional steps from `S` to `E`, or `-1` — to `${MAKEFUN_OUTPUT_DIR:-/output}/<id>.out`.

## Approach

Two exact engines, routed per maze by measured frontier behaviour:

- **Bidirectional bit-parallel BFS** (default): the board is packed into a Python big integer with stride `C+1` (one zero padding bit per row, so horizontal shifts never wrap). Each BFS level is a few C-implemented big-int shifts/ANDs; the smaller frontier expands first, and the first level where the two visited sets meet gives the exact distance.
- **Flat byte-grid BFS** (corridor mazes): when checkpoints at 28/160/320 expansions show a narrow frontier with a long path still ahead, the maze is handed to a padded byte-grid BFS — unidirectional for pure single-path corridors, bidirectional otherwise — whose per-cell cost beats per-level big-int work on long paths.

The mask is built at C speed (`bytes.translate` + `int(..., 2)`), so parsing stays a small fraction of total CPU.

## Verification

- All three public kit examples (`ex1-brief`, `ex2-edges`, `p1-practice`) match the reference outputs byte-for-byte.
- 660 fuzz cases (random densities 0.0–0.9, perfect mazes, edge shapes 2×2, 2×120, 120×2, 120×120) agree with an independent deque-BFS oracle.
- Worst-case local timing: a 240,737-cell batch of perfect mazes solves in ~33 ms, far under the 0.75 s per-test cap; the 40-maze practice batch solves in ~9 ms in-process.

## Run

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

Python 3.13, standard library only.
