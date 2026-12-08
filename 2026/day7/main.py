#!/usr/bin/python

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



def parse_raw_inst(raw_insts: list[str], target: list[str]) -> Graph:
    insts = []
    for raw_inst in raw_insts:
        insts.extend(parse_inst(raw_inst.strip()))

    processing = set(range(len(insts)))
    graph = Graph()

    while True:
        new_set = set()
        for p in processing:
            inst, deps, raw = insts[p]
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
        # part 2.
        ...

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
        
    graph = parse_raw_inst(data, targets)

    print(f"Part 1: {graph.get_by_name(targets[0])}")
    print(f"Part 2: {graph.get_by_name(targets[1])}")

