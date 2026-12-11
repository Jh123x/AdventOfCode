import argparse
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
    True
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


def ecc(graph: Graph) -> Graph:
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


def part1(graph: Graph) -> int:
    result = ecc(graph)

    assert graph.get(graph.max_x - 1, graph.max_y - 1) in "J#"
    assert graph.get(0, 0) in "F#"

    return calc_time(result)


def part2(graph: Graph) -> int:
    result = ecc(graph)

    # DFS to ensure pass through all

    return calc_time(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=str)
    args = parser.parse_args()
    file_name = args.input_file

    with open(file_name) as f:
        data = [x.strip() for x in f]

    graph = Graph(data)
    print(f"Part 1: {part1(graph)}")
