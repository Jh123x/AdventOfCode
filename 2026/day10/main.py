"""Advent of Code 2026 day 10: Icy Expanse.

Part 1 sends one instruction to one robot at a time, so each robot only needs
its own shortest path to a shelter.

Part 2 broadcasts every instruction to all robots at once, so a search state is
the tuple of *all* robot positions.  A plain BFS over that product space is
exponential in the number of robots (a 12-robot region has on the order of
17**12 configurations), which is why the previous version never finished.  A*
with the admissible heuristic "the robot furthest from its shelter still needs
at least that many more broadcast steps" prunes the same search down to a few
hundred thousand states.
"""

import argparse
import heapq
from collections import deque

DELTAS = ((-1, 0), (1, 0), (0, -1), (0, 1))


class Graph:
    def __init__(self, raw_graph: list[str]) -> None:
        height, width = len(raw_graph), len(raw_graph[0])

        # Number every walkable cell so search states can be tuples of ints.
        cell_id = [[-1] * width for _ in range(height)]
        self.cells: list[tuple[int, int]] = []
        for x in range(height):
            for y in range(width):
                if raw_graph[x][y] != "#":
                    cell_id[x][y] = len(self.cells)
                    self.cells.append((x, y))
        n = len(self.cells)

        # next_cell[d][c] is where a robot on cell c ends up after being told
        # direction d; walking into a crystal leaves it where it is.
        self.next_cell = [list(range(n)) for _ in range(4)]
        for c, (x, y) in enumerate(self.cells):
            for d, (dx, dy) in enumerate(DELTAS):
                nx, ny = x + dx, y + dy
                if 0 <= nx < height and 0 <= ny < width and raw_graph[nx][ny] != "#":
                    self.next_cell[d][c] = cell_id[nx][ny]

        self.robots = [
            cell_id[x][y]
            for x in range(height)
            for y in range(width)
            if raw_graph[x][y] == "@"
        ]
        shelters = [
            cell_id[x][y]
            for x in range(height)
            for y in range(width)
            if raw_graph[x][y] == "S"
        ]

        # BFS from each shelter over the reversed move graph; because moves are
        # symmetric this holds the distance from every cell to that shelter.
        reverse = [[] for _ in range(n)]
        for d in range(4):
            for c in range(n):
                reverse[self.next_cell[d][c]].append(c)
        self.shelter_distance: list[list[int]] = []
        for shelter in shelters:
            dist = [-1] * n
            dist[shelter] = 0
            queue = deque([shelter])
            while queue:
                c = queue.popleft()
                for previous in reverse[c]:
                    if dist[previous] == -1:
                        dist[previous] = dist[c] + 1
                        queue.append(previous)
            self.shelter_distance.append(dist)

        # Every robot can reach exactly one shelter (the regions are disjoint
        # pockets), which fixes the robot -> shelter assignment.
        self.goals: list[int] = []
        self.dist: list[list[int]] = []
        for robot in self.robots:
            reachable = [
                i
                for i, dist in enumerate(self.shelter_distance)
                if dist[robot] != -1
            ]
            assert len(reachable) == 1, f"Robot can reach {len(reachable)} shelters"
            shelter = reachable[0]
            self.goals.append(shelters[shelter])
            self.dist.append(self.shelter_distance[shelter])
        self.goals = tuple(self.goals)

    def part1(self) -> int:
        return sum(dist[robot] for dist, robot in zip(self.dist, self.robots))

    def part2(self) -> int:
        next_cell = self.next_cell
        goals = self.goals
        dist = self.dist
        start = tuple(self.robots)
        if start == goals:
            return 0

        def heuristic(state: tuple[int, ...]) -> int:
            # Each robot individually needs at least this many steps, and one
            # broadcast moves every robot by at most one cell, so this never
            # overestimates the remaining time (admissible and consistent).
            return max(d[c] for d, c in zip(dist, state))

        # (f, -g, g, state): among equal f, expand the deeper state first.
        queue = [(heuristic(start), 0, 0, start)]
        best = {start: 0}
        done: set[tuple[int, ...]] = set()
        while queue:
            _, _, steps, state = heapq.heappop(queue)
            if state in done:
                continue
            if state == goals:
                return steps
            done.add(state)

            next_steps = steps + 1
            for d in range(4):
                following = tuple(next_cell[d][c] for c in state)
                if following in done or best.get(following, 1 << 60) <= next_steps:
                    continue
                best[following] = next_steps
                heapq.heappush(
                    queue,
                    (
                        next_steps + heuristic(following),
                        -next_steps,
                        next_steps,
                        following,
                    ),
                )
        raise AssertionError("No sequence of instructions reaches every shelter")


def parse_graphs(raw_graphs: str) -> list[Graph]:
    return [Graph(block.split("\n")) for block in raw_graphs.strip().split("\n\n")]


def part1(graphs: list[Graph]) -> int:
    result = 1
    for graph in graphs:
        result *= graph.part1()
    return result


def part2(graphs: list[Graph]) -> int:
    result = 1
    for graph in graphs:
        result *= graph.part2()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=str)
    args = parser.parse_args()
    file_name = args.input_file

    with open(file_name) as f:
        results = f.read()

    graphs = parse_graphs(results)

    print(f"Part 1: {part1(graphs)}")
    print(f"Part 2: {part2(graphs)}")
