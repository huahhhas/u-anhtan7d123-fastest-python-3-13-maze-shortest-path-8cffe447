#!/usr/bin/env python3
"""Fastest maze shortest-path solver (Python 3.13, standard library only).

Reads the mazes from /input/<id>.in (the only file in /input) and writes
one answer per maze to /output/<id>.out: the number of moves in a shortest
path from S to E, or -1 when E cannot be reached.  Mazes in the file are
separated by exactly one empty line.  When /input is absent (local runs),
the same format is read from standard input and answers go to standard
output.

Two breadth-first searches, chosen per maze from cheap byte counts:

* Bitset BFS (the usual winner on open / random / room / lattice grids):
  the whole maze is one Python integer, one bit per cell, with the newline
  at each row end acting as an extra wall column so shifts never wrap
  around a row edge.  One BFS level is a handful of big-integer shifts,
  ORs and ANDs done in C, widening the frontier by one move in all four
  directions at once.  Its cost grows with path length x grid size, so it
  is only trusted up to a level cap a little above the Manhattan distance;
  past the cap the maze is handed to the cell search instead.  That cap is
  what keeps long-corridor mazes (where the path is tens of thousands of
  moves) from running away.

* Cell BFS (perfect mazes, serpentines, dense walls, small mazes): a
  level-by-level frontier list over a padded bytearray grid.  Visited
  cells are overwritten with 0 (walls and padding are 0 too), so each
  neighbour test is a single truthiness check, and E is tested once per
  level rather than once per neighbour.

Wall share and the share of "##" pairs separate the two regimes well:
corridor mazes are about half wall, and serpentines pack their walls into
long runs (a "##" count near half the wall count, the most non-overlapping
counting allows), while open, random, room and lattice grids spread their
walls out and have shortest paths close to the Manhattan distance.
"""

from os import listdir

# '#' and '\n' become the bit 0; '.', 'S' and 'E' become the bit 1.
_BIT_TABLE = bytes.maketrans(b"#\n.SE", b"00111")
# '#' and '\n' become the byte 0 (wall / visited); open cells stay truthy.
_CELL_TABLE = bytes.maketrans(b"#\n", b"\x00\x00")


def solve_cell(chunk, width, start, goal):
    """Level-by-level BFS over a padded bytearray grid.

    ``chunk`` is the maze bytes (rows joined by '\\n'), ``width`` is the
    row stride including the newline column, and ``start`` / ``goal`` are
    cell indices into ``chunk``.  A wall border is padded above and below;
    the newline column walls off the left and right edges, so no move can
    wrap around the grid.
    """
    grid = bytearray(width)
    grid += chunk.translate(_CELL_TABLE)
    grid += bytes(width)
    start += width
    goal += width
    grid[start] = 0
    frontier = [start]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for cell in frontier:
            nb = cell + 1
            if grid[nb]:
                grid[nb] = 0
                append(nb)
            nb = cell - 1
            if grid[nb]:
                grid[nb] = 0
                append(nb)
            nb = cell + width
            if grid[nb]:
                grid[nb] = 0
                append(nb)
            nb = cell - width
            if grid[nb]:
                grid[nb] = 0
                append(nb)
        if not grid[goal]:
            return dist
        frontier = nxt
    return -1


def solve_bitset(chunk, width, start, goal, cap):
    """Bitset BFS: one integer bit per cell, one BFS level per iteration.

    Returns the distance, -1 when the frontier dies out (no path), or
    None when ``cap`` levels pass without reaching the goal, meaning the
    path is far longer than the Manhattan distance and the cell search
    will be cheaper.
    """
    total = len(chunk)
    remaining = int(chunk.translate(_BIT_TABLE), 2)
    frontier = 1 << (total - 1 - start)
    goal_bit = 1 << (total - 1 - goal)
    remaining ^= frontier
    dist = 0
    while frontier:
        if frontier & goal_bit:
            return dist
        if dist >= cap:
            return None
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << width)
            | (frontier >> width)
        ) & remaining
        remaining ^= frontier
        dist += 1
    return -1


def solve_maze(chunk):
    """Shortest S-to-E move count for one maze, or -1 when unreachable."""
    newline = chunk.find(10)
    cols = len(chunk) if newline < 0 else newline
    width = cols + 1
    rows = (len(chunk) + 1) // width
    start = chunk.find(83)  # 'S'
    goal = chunk.find(69)  # 'E'
    s_row, s_col = divmod(start, width)
    g_row, g_col = divmod(goal, width)
    manhattan = abs(s_row - g_row) + abs(s_col - g_col)
    if manhattan == 1:
        return 1
    # A start or goal walled in on every side can never be left / reached.
    for cell, row, col in ((start, s_row, s_col), (goal, g_row, g_col)):
        if (
            (col == 0 or chunk[cell - 1] == 35)
            and (col == cols - 1 or chunk[cell + 1] == 35)
            and (row == 0 or chunk[cell - width] == 35)
            and (row == rows - 1 or chunk[cell + width] == 35)
        ):
            return -1
    size = len(chunk)
    if size <= 4096 or manhattan <= 48 or cols <= 2 or rows <= 2:
        return solve_cell(chunk, width, start, goal)
    walls = chunk.count(35)  # '#'
    if walls == 0:
        return manhattan
    # Corridor mazes are about half wall; serpentines pack walls into
    # long runs.  Both have paths far longer than the Manhattan distance,
    # which is exactly where the bitset search is slow.
    if walls * 100 >= 47 * size or chunk.count(b"##") * 5 > walls * 2:
        return solve_cell(chunk, width, start, goal)
    answer = solve_bitset(
        chunk, width, start, goal, manhattan + manhattan // 4 + 64
    )
    if answer is None:
        return solve_cell(chunk, width, start, goal)
    return answer


def main():
    try:
        names = listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as handle:
            data = handle.read()
        out_path = "/output/" + (
            name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        )
    else:
        from sys import stdin

        data = stdin.buffer.read()
        out_path = None
    answers = []
    for chunk in data.split(b"\n\n"):
        if chunk.endswith(b"\n"):
            chunk = chunk[:-1]
        if chunk:
            answers.append(str(solve_maze(chunk)))
    text = "\n".join(answers)
    if text:
        text += "\n"
    if out_path is None:
        from sys import stdout

        stdout.write(text)
    else:
        with open(out_path, "w") as handle:
            handle.write(text)


if __name__ == "__main__":
    main()
