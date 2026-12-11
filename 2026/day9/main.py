import argparse
import itertools
import math
from collections.abc import Callable
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int


class Graph:
    def __init__(self, data: list[str]):
        self.graph = list(map(list, data))
        self.max_x = len(data[0])
        self.max_y = len(data)

    def is_valid(self, x: int, y: int) -> bool:
        return 0 <= x < self.max_x and 0 <= y < self.max_y

    def get(self, x: int, y: int) -> str:
        if not self.is_valid(x, y):
            return "#"
        return self.graph[y][x]

    def set(self, x: int, y: int, val: str) -> None:
        if not self.is_valid(x, y):
            raise ValueError(f"Cannot set an invalid point: ({x}, {y})")
        assert self.get(x, y) in f".{val}"

        self.graph[y][x] = val
        assert self.graph[y][x] == val
        # print(f"Setting ({x},{y}) to {self.graph[y][x]}")

    def __repr__(self) -> str:
        return "\n".join("".join(x) for x in self.graph)


def should_be_j(graph: Graph, pt: Point) -> bool:
    x, y = pt
    if (
        graph.get(x + 1, y) in "#FL|"
        and graph.get(x, y + 1) in "#7F-"
        and graph.get(x - 1, y) in ".-FL"
        and graph.get(x, y - 1) in ".|F7"
    ):
        return True
    return graph.get(x, y - 1) in "F7|" and graph.get(x - 1, y) in "-LF"


def should_be_f(graph: Graph, pt: Point) -> bool:
    """
    >>> should_be_f(Graph(["."]), Point(0,0))
    False
    """
    x, y = pt
    if (
        graph.get(x - 1, y) in "#J7|"
        and graph.get(x, y - 1) in "#LJ-"
        and graph.get(x + 1, y) in ".-J7"
        and graph.get(x, y + 1) in ".|JL"
    ):
        return True
    return graph.get(x + 1, y) in "-J7" and graph.get(x, y + 1) in "|JL"


def should_be_l(graph: Graph, pt: Point) -> bool:
    x, y = pt
    if (
        graph.get(x - 1, y) in "#J7|"
        and graph.get(x, y + 1) in "#7F-"
        and graph.get(x + 1, y) in ".-J7"
        and graph.get(x, y - 1) in ".|F7"
    ):
        return True
    return graph.get(x + 1, y) in "-J7" and graph.get(x, y - 1) in "|F7"


def should_be_7(graph: Graph, pt: Point) -> bool:
    x, y = pt
    if (
        graph.get(x + 1, y) in "#FL|"
        and graph.get(x, y - 1) in "#LJ-"
        and graph.get(x - 1, y) in "-FL."
        and graph.get(x, y + 1) in "|JL."
    ):
        return True
    return graph.get(x - 1, y) in "-FL" and graph.get(x, y + 1) in "|JL"


def should_be_dash(graph: Graph, pt: Point) -> bool:
    x, y = pt
    if graph.get(x - 1, y) in "LF-" and graph.get(x + 1, y) in "7J-":
        return True
    # No vertical neighbour can connect to this tile, so only "-" fits.
    # Above cannot connect down: # - J L ; below cannot connect up: # - F 7
    if graph.get(x, y - 1) in "-#JL" and graph.get(x, y + 1) in "-#F7":
        return True

    return (
        (graph.get(x - 1, y) in "LF-" or graph.get(x + 1, y) in "7J-")
        and graph.get(x, y - 1) in "-#JL"
        and graph.get(x, y + 1) in "-#F7"
    )


def should_be_up_down(graph: Graph, pt: Point) -> bool:
    x, y = pt
    if graph.get(x, y - 1) in "F7|" and graph.get(x, y + 1) in "JL|":
        return True
    # No horizontal neighbour can connect to this tile, so only "|" fits.
    # Left cannot connect right: # | J 7 ; right cannot connect left: # | F L
    if graph.get(x - 1, y) in "#|J7" and graph.get(x + 1, y) in "#|FL":
        return True
    return (
        (graph.get(x, y - 1) in "F7|" or graph.get(x, y + 1) in "JL|")
        and graph.get(x - 1, y) in "|#J7"
        and graph.get(x + 1, y) in "|#FL"
    )


fn_mapping: dict[str, Callable[[Graph, Point], bool]] = {
    "J": should_be_j,
    "F": should_be_f,
    "-": should_be_dash,
    "|": should_be_up_down,
    "7": should_be_7,
    "L": should_be_l,
}


def ecc(graph: Graph, verbose: bool = False) -> Graph:
    if verbose:
        print(f"Original:\n{graph}")
        print()

    changes = True
    while changes:
        changes = False
        for y in range(graph.max_y):
            for x in range(graph.max_x):
                if graph.get(x, y) != ".":
                    continue
                for val, val_fn in fn_mapping.items():
                    if not val_fn(graph, Point(x, y)):
                        continue
                    graph.set(x, y, val)
                    changes = True
                    break

    if verbose:
        print(f"Corrected:\n{graph}")
    return graph


def calc_time(grid: Graph) -> int:
    total_print_time = 0
    for x in range(grid.max_x):
        for y in range(grid.max_y):
            letter = grid.get(x, y)
            match letter:
                case "|":
                    factor = 2
                case "-":
                    factor = 3
                case "F":
                    factor = 5
                case "7":
                    factor = 7
                case "L":
                    factor = 11
                case "J":
                    factor = 13
                case "." | "#":
                    continue
                case _:
                    raise ValueError(f"Unexpected value in map {letter}")
            mult = 1 + y + x * 1000
            # print(f"({x},{y}) => {factor} * {mult}")
            total_print_time += factor * mult

    return total_print_time


CONNECTIONS: dict[str, frozenset[str]] = {
    "|": frozenset("UD"),
    "-": frozenset("LR"),
    "F": frozenset("DR"),
    "7": frozenset("DL"),
    "L": frozenset("UR"),
    "J": frozenset("UL"),
}
SHAPE_FOR = {directions: shape for shape, directions in CONNECTIONS.items()}
DELTAS = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}
OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}


class DSU:
    def __init__(self, size: int):
        self.parent = list(range(size))
        self.components = size

    def copy(self) -> "DSU":
        other = DSU(0)
        other.parent = self.parent[:]
        other.components = self.components
        return other

    def find(self, node: int) -> int:
        parent = self.parent
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(self, a: int, b: int) -> bool:
        root_a, root_b = self.find(a), self.find(b)
        if root_a == root_b:
            return False
        self.parent[root_a] = root_b
        self.components -= 1
        return True


def dot_regions(graph: Graph) -> list[list[Point]]:
    """Split the remaining damaged tiles into connected regions."""
    dots = {
        Point(x, y)
        for y in range(graph.max_y)
        for x in range(graph.max_x)
        if graph.get(x, y) == "."
    }
    regions: list[list[Point]] = []
    seen: set[Point] = set()
    for start in sorted(dots):
        if start in seen:
            continue
        stack = [start]
        seen.add(start)
        region: list[Point] = []
        while stack:
            point = stack.pop()
            region.append(point)
            for dx, dy in DELTAS.values():
                neighbour = Point(point.x + dx, point.y + dy)
                if neighbour in dots and neighbour not in seen:
                    seen.add(neighbour)
                    stack.append(neighbour)
        regions.append(sorted(region))
    return regions


def region_fillings(graph: Graph, region: list[Point]) -> list[dict[Point, str]]:
    """All ways to fill one damaged region so that every tile has exactly two
    connections and no closed loop is formed inside the region."""
    cells = sorted(region)
    index = {point: i for i, point in enumerate(cells)}
    size = len(cells)

    # An edge is either between two damaged tiles ("internal") or from a damaged
    # tile to an already repaired tile ("port"). Every port is forced.
    edges: list[dict[str, object]] = []
    cell_edges: list[list[int]] = [[] for _ in range(size)]
    forced: set[int] = set()

    for i, point in enumerate(cells):
        for direction, (dx, dy) in DELTAS.items():
            neighbour = Point(point.x + dx, point.y + dy)
            if neighbour in index:
                j = index[neighbour]
                if i < j:
                    edge = len(edges)
                    edges.append(
                        {
                            "internal": True,
                            "dirs": {i: direction, j: OPPOSITE[direction]},
                            "cells": (i, j),
                        }
                    )
                    cell_edges[i].append(edge)
                    cell_edges[j].append(edge)
            else:
                tile = graph.get(neighbour.x, neighbour.y)
                if tile in CONNECTIONS and OPPOSITE[direction] in CONNECTIONS[tile]:
                    edge = len(edges)
                    edges.append({"internal": False, "dirs": {i: direction}})
                    cell_edges[i].append(edge)
                    forced.add(edge)

    for i in range(size):
        if len(cell_edges[i]) < 2:
            return []
        if sum(edge in forced for edge in cell_edges[i]) > 2:
            return []

    solutions: list[dict[Point, str]] = []
    state = [0] * len(edges)  # 0 = undecided, 1 = used, -1 = unused
    for edge in forced:
        state[edge] = 1

    def propagate() -> bool:
        changed = True
        while changed:
            changed = False
            for i in range(size):
                chosen = 0
                unknown: list[int] = []
                for edge in cell_edges[i]:
                    if state[edge] == 1:
                        chosen += 1
                    elif state[edge] == 0:
                        unknown.append(edge)
                if chosen > 2 or chosen + len(unknown) < 2:
                    return False
                if chosen == 2:
                    for edge in unknown:
                        state[edge] = -1
                        changed = True
                elif chosen + len(unknown) == 2:
                    for edge in unknown:
                        state[edge] = 1
                        changed = True
        return True

    def search() -> None:
        nonlocal state
        if not propagate():
            return

        # Any cycle made only of tiles inside this region would be a separate
        # loop, which is impossible in the finished single-loop board.
        inside = DSU(size)
        for edge, info in enumerate(edges):
            if state[edge] == 1 and info["internal"]:
                u, v = info["cells"]  # type: ignore[misc]
                if not inside.union(u, v):
                    return

        best = -1
        best_count = None
        for i in range(size):
            chosen = 0
            unknown = 0
            for edge in cell_edges[i]:
                if state[edge] == 1:
                    chosen += 1
                elif state[edge] == 0:
                    unknown += 1
            need = 2 - chosen
            if need == 0:
                continue
            if unknown < need:
                return
            count = math.comb(unknown, need)
            if best_count is None or count < best_count:
                best = i
                best_count = count

        if best < 0:
            filling: dict[Point, str] = {}
            for i, point in enumerate(cells):
                directions = {
                    edges[edge]["dirs"][i]  # type: ignore[index]
                    for edge in cell_edges[i]
                    if state[edge] == 1
                }
                filling[point] = SHAPE_FOR[frozenset(directions)]
            solutions.append(filling)
            return

        chosen_edges = [edge for edge in cell_edges[best] if state[edge] == 1]
        unknown_edges = [edge for edge in cell_edges[best] if state[edge] == 0]
        need = 2 - len(chosen_edges)
        saved = state[:]
        for combo in itertools.combinations(unknown_edges, need):
            state = saved[:]
            for edge in unknown_edges:
                state[edge] = 1 if edge in combo else -1
            search()
        state = saved

    search()
    return solutions


def filling_edges(filling: dict[Point, str]) -> set[tuple[Point, Point]]:
    """Undirected cell-to-cell edges used by a filling."""
    edges: set[tuple[Point, Point]] = set()
    for point, tile in filling.items():
        for direction in CONNECTIONS[tile]:
            dx, dy = DELTAS[direction]
            neighbour = Point(point.x + dx, point.y + dy)
            edges.add((min(point, neighbour), max(point, neighbour)))
    return edges


def part1(graph: Graph) -> int:
    result = ecc(graph)

    assert graph.get(graph.max_x - 1, graph.max_y - 1) in "J#"
    assert graph.get(0, 0) in "F#"

    return calc_time(result)


def repair_loop(graph: Graph) -> Graph:
    # Work on a copy so that part1's partially repaired board is left intact.
    work = Graph(["".join(row) for row in graph.graph])
    ecc(work, verbose=False)

    regions = dot_regions(work)
    options: list[list[tuple[dict[Point, str], set[tuple[Point, Point]]]]] = []
    for region in regions:
        fillings = region_fillings(work, region)
        if not fillings:
            raise ValueError(f"No valid repair for region at {region[0]}")
        options.append([(filling, filling_edges(filling)) for filling in fillings])

    trace_cells = [
        Point(x, y)
        for y in range(work.max_y)
        for x in range(work.max_x)
        if work.get(x, y) != "#"
    ]
    index = {point: i for i, point in enumerate(trace_cells)}
    joined = DSU(len(trace_cells))

    # Add the connections that are already repaired. Iterate over D/R only so
    # that each undirected edge is added exactly once.
    for point in trace_cells:
        tile = work.get(point.x, point.y)
        if tile not in CONNECTIONS:
            continue
        for direction in CONNECTIONS[tile]:
            if direction not in "DR":
                continue
            dx, dy = DELTAS[direction]
            neighbour = Point(point.x + dx, point.y + dy)
            if work.get(neighbour.x, neighbour.y) in CONNECTIONS:
                joined.union(index[point], index[neighbour])

    # Any region can be the one that closes the loop; pick the one with the
    # fewest choices so the final branching factor is small.
    order = list(range(len(regions)))
    if order:
        last = min(order, key=lambda i: len(options[i]))
        order = [i for i in order if i != last] + [last]

    solutions: list[list[tuple[int, dict[Point, str]]]] = []

    def search(
        step: int,
        current: DSU,
        chosen: list[tuple[int, dict[Point, str]]],
    ) -> None:
        if len(solutions) > 1:
            return
        if step == len(order):
            if current.components == 1:
                solutions.append(list(chosen))
            return

        is_last = step == len(order) - 1
        for filling, edges in options[order[step]]:
            nxt = current.copy()
            possible = True
            for a, b in edges:
                if not nxt.union(index[a], index[b]) and not is_last:
                    possible = False
                    break
            if possible:
                chosen.append((order[step], filling))
                search(step + 1, nxt, chosen)
                chosen.pop()

    search(0, joined, [])
    if len(solutions) != 1:
        raise ValueError(f"Expected a unique closed loop, found {len(solutions)}")

    board = [list(row) for row in work.graph]
    for _, filling in solutions[0]:
        for point, tile in filling.items():
            board[point.y][point.x] = tile
    return Graph(["".join(row) for row in board])


def part2(graph: Graph) -> int:
    return calc_time(repair_loop(graph))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=str)
    args = parser.parse_args()
    file_name = args.input_file

    with open(file_name) as f:
        data = [line.strip() for line in f if line.strip()]

    graph = Graph(data)
    print(f"Part 1: {part1(graph)}")
    print(f"Part 2: {part2(graph)}")
