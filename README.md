# 64-Maze Blitz — Fastest Python Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/IqbalRebel21/musecloe-maze64-20261212/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/IqbalRebel21/musecloe-maze64-20261212/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

For each maze in a batch, the fewest steps from `S` to `E` (4-directional),
or `-1` if unreachable. Reads the batch from `/input/<id>.in`, writes answers
to `/output/<id>.out`. Python 3.13, standard library only.

## Approach

Hybrid bidirectional BFS, chosen per maze by wall fraction:

- **Bitset BFS** (most mazes): each frontier/visited set is one Python int
  used as a bitset, so expanding a whole BFS layer is a handful of C-level
  big-int shifts/ors/ands instead of a Python loop over cells. The raw maze
  block keeps its newline as a wall column (grid width `C+1`), so left/right
  shifts can never wrap into the neighbouring row, and
  `int(block.translate(table), 2)` builds the open-cell mask directly.
  The smaller frontier expands first, so a walled-in pocket or small
  unreachable region exhausts with almost no wasted work.
- **Flat bidirectional BFS** (wall-heavy corridor mazes — serpentine,
  perfect, spiral; >44% walls): answers run to thousands of layers with
  one-cell frontiers, where visiting each open cell once over a flat
  bytearray grid beats layer-at-a-time bitset expansion.

## Verification

- All public kit examples pass (`ex1-brief`, `ex2-edges`, `p1-practice`).
- 3,000 random small mazes match a plain reference BFS exactly.
- Synthetic worst-case batches at hidden-test scale (serpentine, perfect,
  braided, open, dense, pocket, rooms, cave) all agree between both
  algorithms; the hybrid beats a reference-style flat BFS on the practice
  batch by ~3x locally.
