#!/usr/bin/python

from fractions import Fraction
from typing import Callable, NamedTuple, Literal
import argparse

class Point(NamedTuple):
    x: int
    y: int

    def __add__(self, other: object) -> Point:
        if type(other) != Point:
            raise ValueError("Only Points can add each other")
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other: object) -> Point:
        if type(other) != Point:
            raise ValueError("Only Points can subtract each other")
        return Point(self.x - other.x, self.y - other.y)

    def __neg__(self) -> Point:
        return Point(-self.x, -self.y)

    def btwn(self, other: object) -> Point:
        if type(other) != Point:
            raise ValueError("Points can only be between points")
        return Point((self.x + other.x) // 2, (self.y+other.y)//2)

    def ext(self, other:object) -> Point:
        """
        Returns the other side when self is the middle and the other is one of the sides.
        >>> Point(0,0).ext(Point(1,0))
        Point(x=-1, y=0)
        """
        if type(other) != Point:
            raise ValueError("Points can only extend points")
        return self + (self - other)

class Graph:
    def __init__(self):
        self.graph: dict[str, Point] = {}
        self.rev_lookup: dict[Point,set[str]] = {}

    def add(self, name: str, pt: Point):
        if name in self.graph:
            assert pt == self.graph[name], "Consistency issue"
            return

        self.graph[name] = pt
        if pt not in self.rev_lookup:
            self.rev_lookup[pt] = set()

        self.rev_lookup[pt].add(name)

    def get_by_name(self, name: str) -> Point:
        if name not in self.graph:
            raise KeyError(f"{name} is not in the graph")
        return self.graph[name]
    
    def get_nodes(self) -> set[str]:
        return set(self.graph.keys())

    def get_point(self, pt: Point) -> set[str]:
        return self.rev_lookup.get(pt, set())

class Inst(NamedTuple):
    fn: Callable[[Graph], Graph]
    dependencies: set[str]
    raw: str
    opt: Literal['at', 'from', 'between']

    def __repr__(self) -> str:
        return f"{self.raw} ({self.dependencies})"


def parse_point(raw_point: str) -> Point:
    """
    >>> parse_point('+100,-10')
    Point(x=100, y=-10)
    """
    raw_x, raw_y = raw_point.split(',')
    return Point(int(raw_x), int(raw_y))

def parse_inst(inst: str) -> list[Inst]:
    raw = inst.split(" ")
    name = raw[0]
    assert raw[1] == 'is'
    opt = raw[2]
    match opt:
        case 'at':
            assert len(raw) == 4
            def at(g:Graph) -> Graph:
                g.add(name, parse_point(raw[3]))
                return g
            return [Inst(at, set(), inst, 'at')]
        case 'between':
            assert raw[4] == 'and', print(inst)
            assert len(raw) == 6
            name1, name2 = raw[3], raw[5]

            def btwn(g: Graph) -> Graph:
                pt1 = g.get_by_name(name1)
                pt2 = g.get_by_name(name2)
                g.add(name, pt1.btwn(pt2)) 
                return g

            def btwn2(g: Graph) -> Graph:
                pt1 = g.get_by_name(name1)
                pt2 = g.get_by_name(name)
                g.add(name2, pt2.ext(pt1))
                return g

            def btwn3(g: Graph) -> Graph:
                pt1 = g.get_by_name(name2)
                pt2 = g.get_by_name(name)
                g.add(name1, pt2.ext(pt1))
                return g

            return [
                    Inst(btwn, set((name1, name2)), inst, 'between'),
                    Inst(btwn2, set((name1, name)), inst, 'between'),
                    Inst(btwn3, set((name2, name)), inst, 'between'),
            ]
        case _:
            assert raw[3] == 'from', inst
            assert len(raw) == 5
            pt = parse_point(raw[2])
            other = raw[-1]
            def base(g: Graph) -> Graph:
                s = g.get_by_name(other)
                g.add(name, s + pt)
                return g
            
            def base2(g: Graph) -> Graph:
                s = g.get_by_name(name)
                g.add(other, s - pt)
                return g

            return [
                    Inst(base, set([other]), inst, 'from'),
                    Inst(base2, set([name]), inst, 'from'),
            ]



Relation = (
    tuple[Literal['at'], str, Point]
    | tuple[Literal['from'], str, Point, str]
    | tuple[Literal['between'], str, str, str]
)


def parse_relation(inst: str) -> Relation:
    """Turn one raw instruction into a relation tuple.

    >>> parse_relation('A is at 1,2')
    ('at', 'A', Point(x=1, y=2))
    >>> parse_relation('B is +2,-3 from A')
    ('from', 'B', Point(x=2, y=-3), 'A')
    >>> parse_relation('M is between A and B')
    ('between', 'M', 'A', 'B')
    """
    raw = inst.split()
    name = raw[0]
    assert raw[1] == 'is', inst
    match raw[2]:
        case 'at':
            assert len(raw) == 4, inst
            return ('at', name, parse_point(raw[3]))
        case 'between':
            assert len(raw) == 6 and raw[4] == 'and', inst
            return ('between', name, raw[3], raw[5])
        case _:
            assert len(raw) == 5 and raw[3] == 'from', inst
            return ('from', name, parse_point(raw[2]), raw[4])


def solve_linear(
    equations: list[tuple[dict[str, int], Fraction]],
    names: list[str],
    target: str | None = None,
) -> dict[str, Fraction]:
    """Solve ``sum(coeff * var) == rhs``.

    Without ``target`` every variable must be pinned down.  With ``target``
    only that variable needs a unique value: the rest of its component may
    still have free degrees of freedom, as long as none of them can move
    ``target``.  Raises ValueError when the system is inconsistent or the
    requested variable is not uniquely determined.
    """
    index = {name: i for i, name in enumerate(names)}
    n = len(names)
    matrix = []
    for coeffs, rhs in equations:
        row = [Fraction(0)] * (n + 1)
        for name, coeff in coeffs.items():
            row[index[name]] += Fraction(coeff)
        row[n] = Fraction(rhs)
        matrix.append(row)

    pivot_row = 0
    pivots: list[int] = []
    for col in range(n):
        pivot = next(
            (r for r in range(pivot_row, len(matrix)) if matrix[r][col] != 0),
            None,
        )
        if pivot is None:
            continue
        matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
        scale = matrix[pivot_row][col]
        matrix[pivot_row] = [v / scale for v in matrix[pivot_row]]
        for r in range(len(matrix)):
            if r != pivot_row and matrix[r][col] != 0:
                factor = matrix[r][col]
                matrix[r] = [
                    a - factor * b for a, b in zip(matrix[r], matrix[pivot_row])
                ]
        pivots.append(col)
        pivot_row += 1
        if pivot_row == len(matrix):
            break

    for r in range(pivot_row, len(matrix)):
        if all(matrix[r][c] == 0 for c in range(n)) and matrix[r][n] != 0:
            raise ValueError("Instruction set is inconsistent")

    if target is not None:
        col = index[target]
        if col not in pivots:
            raise ValueError(f"{target} is not uniquely determined")
        row = pivots.index(col)
        free = [c for c in range(n) if c not in pivots]
        if any(matrix[row][c] != 0 for c in free):
            raise ValueError(f"{target} is not uniquely determined")
        return {target: matrix[row][n]}

    if len(pivots) != n:
        missing = [names[c] for c in range(n) if c not in pivots]
        raise ValueError(f"Instruction set is underdetermined for: {missing}")

    solution = [Fraction(0)] * n
    for r, col in enumerate(pivots):
        solution[col] = matrix[r][n]
    return {name: solution[i] for i, name in enumerate(names)}


def _coord_equations(
    relations: list[Relation], component: set[str], coord: Literal['x', 'y']
) -> list[tuple[dict[str, int], Fraction]]:
    """Build the linear equations for one coordinate of a component."""
    equations: list[tuple[dict[str, int], Fraction]] = []
    for rel in relations:
        kind, name = rel[0], rel[1]
        if name not in component:
            continue
        if kind == 'at':
            equations.append(({name: 1}, Fraction(getattr(rel[2], coord))))
        elif kind == 'from':
            _, _, delta, other = rel
            equations.append(
                ({name: 1, other: -1}, Fraction(getattr(delta, coord)))
            )
        else:
            _, _, a, b = rel
            equations.append(({name: 2, a: -1, b: -1}, Fraction(0)))
    return equations


def part_2(raw_insts: list[str], target: str = "X") -> Point:
    """Solve the whole constraint component containing ``target``.

    Unlike part 1's propagation, this handles cycles such as
    ``X between A and P`` / ``P between X and B``.
    """
    relations = [parse_relation(line.strip()) for line in raw_insts if line.strip()]

    neighbours: dict[str, set[str]] = {}
    for rel in relations:
        if rel[0] == 'at':
            _, name, _ = rel
            neighbours.setdefault(name, set())
        elif rel[0] == 'from':
            _, name, _, other = rel
            neighbours.setdefault(name, set()).add(other)
            neighbours.setdefault(other, set()).add(name)
        else:
            _, name, a, b = rel
            neighbours.setdefault(name, set()).update((a, b))
            neighbours.setdefault(a, set()).add(name)
            neighbours.setdefault(b, set()).add(name)

    if target not in neighbours:
        raise KeyError(f"{target} is not in the instructions")

    component: set[str] = set()
    stack = [target]
    while stack:
        name = stack.pop()
        if name in component:
            continue
        component.add(name)
        stack.extend(neighbours[name] - component)

    names = sorted(component)
    xs = solve_linear(_coord_equations(relations, component, 'x'), names, target)
    ys = solve_linear(_coord_equations(relations, component, 'y'), names, target)

    x, y = xs[target], ys[target]
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"{target} is not at integer coordinates: {x},{y}")
    return Point(int(x), int(y))


def parse_raw_inst(raw_insts: list[str], target: list[str]) -> Graph:
    insts = []
    for raw_inst in raw_insts:
        insts.extend(parse_inst(raw_inst.strip()))

    processing = set(range(len(insts)))
    graph = Graph()

    while True:
        new_set = set()
        for p in processing:
            inst, deps, raw, _opt = insts[p]
            if len(deps.difference(graph.get_nodes())) > 0:
                new_set.add(p)
                continue
            try:
                graph = inst(graph)
            except Exception as e:
                print(raw, deps)
                raise e
        if len(new_set) == len(processing):
            break
        processing = new_set

    target_diff = set(target).difference(graph.get_nodes())
    if len(target_diff) > 0:
        # Propagation alone cannot resolve these (usually a dependency cycle).
        # Use part_2(), which solves the constraint component as a linear system.
        raise ValueError(f"Could not resolve by propagation: {sorted(target_diff)}")

    return graph


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input_file', type=str)
    parser.add_argument('--targets', type=str, default='SHOVEL,X')
    args = parser.parse_args()
    file_name = args.input_file
    targets = args.targets.split(',')

    with open(file_name) as f:
        data = f.readlines()
        
    graph = parse_raw_inst(data, [targets[0]])
    print(f"Part 1: {graph.get_by_name(targets[0])}")

    if len(targets) > 1:
        print(f"Part 2: {part_2(data, targets[1])}")

