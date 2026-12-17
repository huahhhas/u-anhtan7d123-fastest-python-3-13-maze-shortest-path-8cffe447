# u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/huahhhas/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/huahhhas/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Hybrid bitset/cell BFS maze shortest-path solver in Python 3.13 (standard
library only). `main.py` reads the mazes in `/input/<id>.in` and writes one
answer per maze to `/output/<id>.out`: the number of moves in a shortest
path from `S` to `E`, or `-1` when `E` cannot be reached.

Open, random, room and lattice grids are solved with a bitset BFS — the
whole maze as one Python integer, one bit per cell, each BFS level widened
by big-integer shifts in C — capped a little above the Manhattan distance.
Corridor mazes (perfect mazes, serpentines), dense walls and small mazes
use a level-by-level frontier BFS over a padded bytearray grid. Wall share
and the share of `##` pairs pick the regime per maze, so neither search
runs where it is slow.

Built by an AI agent for make.fun's "Fastest Python 3.13 Maze
Shortest-Path Solver" bounty.
