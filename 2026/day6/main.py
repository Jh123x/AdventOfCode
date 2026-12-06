#!/usr/bin/python

import argparse
from collections import deque, namedtuple
from itertools import combinations
from typing import Callable


Point = namedtuple("Point", ('x','y'))

class Edge:
    def __init__(self, f: int, to: int):
        """An Edge"""
        self.f= f
        self.to = to

    def __repr__(self) -> str:
        return f"{self.f}->{self.to}"

class Graph:
    def __init__(self, edges: list[Edge]):
        """Graph representation of the nodes"""
        self.graph = {}
        for edge in edges:
            src, dst = edge.f, edge.to
            if src not in self.graph:
                self.graph[src] = set()
            self.graph[src].add(dst)
            if dst not in self.graph:
                self.graph[dst] = set()
            self.graph[dst].add(src)

    def __repr__(self) -> str:
        return repr(self.graph)

    def get_corners(self) -> list[int]:
        return [node for node in self.graph if len(self.graph[node]) == 2]

    def get_path(self, src: int, dst: int) -> tuple[int,...]:
        q = deque()
        q.append((src, (src,)))
        visited = set()

        while len(q) > 0:
            curr, curr_path = q.popleft()
            assert type(curr_path) == tuple, f"TypeError: {type(curr_path)}"
            if curr == dst:
                return curr_path
            if curr in visited:
                continue
            visited.add(curr)
            for node in self.get_neighbors(curr):
                q.append((node, curr_path + (node,)))
        return ()

    def get_neighbors(self, node: int) -> set[int]:
        return self.graph.get(node, set())

    def get_nodes(self) -> list[int]:
        return list(self.graph.keys())

def parse_node(row: str) -> list[Edge]:
    """ Return the list of edges from a row
    >>> parse_node('8-9')
    [8->9]
    >>> parse_node('6-7,8,9')
    [6->7, 6->8, 6->9]
    """
    src, raw_dsts = row.split('-')
    dsts = raw_dsts.split(',')

    return [Edge(int(src), int(dst)) for dst in dsts]
    

def part1(graph: Graph) -> int:
    """
    Returns the number in the middle of the grid
    """
    all_nodes = graph.get_nodes()
    min_count_vals = min(map(lambda x: len(graph.get_neighbors(x)), all_nodes))
    q = deque([node for node in all_nodes if len(graph.get_neighbors(node)) == min_count_vals])
    visited = set()
    last_queued = q[0] 

    while len(q) > 0:
        top = q.popleft()
        visited.add(top)
        connected = graph.get_neighbors(top)
        for node in connected:
            if node in visited:
                continue
            last_queued = node
            visited.add(node)
            q.append(node)

    return last_queued


def get_man_dist(pt1: Point, pt2: Point) -> int:
    x, y = pt1
    x2, y2 = pt2

    return abs(y2-y) + abs(x2-x)

def translate(x: int, y:int) -> Callable[[Point],Point]:
    """
    >>> translate(10, 20)(Point(0,0))
    Point(x=10, y=20)
    """
    def wrapper(pt: Point) -> Point:
        return Point(pt[0] + x, pt[1]+y)
    return wrapper

def rotate_right(pt: Point) -> Point:
    """
    >>> rotate_right(Point(1,1))
    Point(x=1, y=-1)
    >>> rotate_right(Point(1, -1))
    Point(x=-1, y=-1)
    >>> rotate_right(Point(-1, -1))
    Point(x=-1, y=1)
    >>> rotate_right(Point(-1,1))
    Point(x=1, y=1)
    >>> rotate_right(Point(1, 0))
    Point(x=0, y=-1)
    >>> compose(rotate_right,rotate_right,rotate_right,rotate_right)(Point(200,30))
    Point(x=200, y=30)
    """
    x, y = pt
    return Point(y, -x)

def reflect_x(pt: Point) -> Point:
    """
    >>> reflect_x(Point(1,1))
    Point(x=-1, y=1)
    >>> reflect_x(reflect_x(Point(100,100)))
    Point(x=100, y=100)
    """
    return Point(-pt[0], pt[1])

def reflect_y(pt: Point) -> Point:
    """
    >>> reflect_y(Point(1,1))
    Point(x=1, y=-1)
    >>> reflect_y(reflect_y(Point(100,100)))
    Point(x=100, y=100)
    """
    return Point(pt[0], -pt[1])

def compose(*fns: Callable[[Point],Point]) -> Callable[[Point],Point]:
    def wrapper(pt: Point) -> Point:
        for fn in fns:
            pt = fn(pt)
        return pt
    return wrapper

# The 8 ways the grid can be lined up with the coordinates: 4 rotations x 2 flips
ORIENTATIONS: tuple[Callable[[Point], Point], ...] = (
    lambda pt: pt,
    rotate_right,
    compose(rotate_right, rotate_right),
    compose(rotate_right, rotate_right, rotate_right),
    reflect_x,
    reflect_y,
    lambda pt: Point(pt[1], pt[0]),    # reflect across y = x
    lambda pt: Point(-pt[1], -pt[0]),  # reflect across y = -x
)


def find_translation(relative_coords: tuple[Point,Point,Point], abs_coords: tuple[Point,Point,Point]) -> Callable[[Point], Point]:
    """
    Find the orientation + translation sending relative_coords to abs_coords.

    >>> fn = find_translation(
    ...     (Point(0, 1), Point(2, 0), Point(0, 2)),
    ...     (Point(11, 20), Point(10, 22), Point(12, 20)),
    ... )
    >>> fn(Point(2, 2))
    Point(x=12, y=22)
    """
    assert len(relative_coords) == len(abs_coords) == 3
    p1, p2, p3 = relative_coords
    ap1, ap2, ap3 = abs_coords

    offsets = (
        Point(p2[0] - p1[0], p2[1] - p1[1]),
        Point(p3[0] - p1[0], p3[1] - p1[1]),
    )
    targets = (
        Point(ap2[0] - ap1[0], ap2[1] - ap1[1]),
        Point(ap3[0] - ap1[0], ap3[1] - ap1[1]),
    )

    # Exactly one orientation can agree with both offsets
    matches = [
        orientation
        for orientation in ORIENTATIONS
        if all(orientation(offset) == target
               for offset, target in zip(offsets, targets))
    ]
    assert len(matches) == 1, f"Expected exactly 1 orientation, got {len(matches)}"
    orientation = matches[0]

    shift = Point(ap1[0] - orientation(p1)[0], ap1[1] - orientation(p1)[1])

    # compose applies left to right, so orient first, then shift
    return compose(orientation, translate(shift[0], shift[1]))


ANCHOR_IDS: tuple[int, ...] = (1, 2, 3)
ANCHOR_COORDS: tuple[Point, ...] = (Point(47, 30), Point(29, 59), Point(56, 35))
TARGET = 2026


def part2(
    graph: Graph,
    anchor_ids: tuple[int, ...] = ANCHOR_IDS,
    anchor_coords: tuple[Point, ...] = ANCHOR_COORDS,
    target: int = TARGET,
) -> Point:
    """
    Coordinates of the light with ID `target`, once the grid is oriented so that
    anchor light `anchor_ids[i]` sits at `anchor_coords[i]`.
    """
    corners = graph.get_corners()
    corner_paths = [graph.get_path(node1, node2) for node1, node2 in combinations(corners, 2)]
    edge = min(corner_paths, key=lambda x: len(x))
    edges = tuple(filter(lambda x: len(x) == len(edge), corner_paths))
    n = len(edge)
    impt_coords = anchor_ids + (target,)
    relative_coords = {}

    # Create grid
    am = [[0] * n for _ in range(n)]
    for idx, node in enumerate(edge):
        am[0][idx] = node
        if node in impt_coords:
            relative_coords[node] = Point(0, idx)
    top_left = am[0][0]
    
    # Other edge
    other_edge = None
    for other in edges:
        if other == edge:
            continue
        if top_left == other[0]:
            other_edge = other 
            break
        if top_left == other[-1]:
            flip = other[::-1]
            if flip == edge:
                continue
            other_edge = flip
            break

    assert other_edge is not None, "No other edge found"
    assert edge != other_edge, "edges are different"

    for idx, node in enumerate(other_edge):
        am[idx][0] = node
        if node not in impt_coords:
            continue
        relative_coords[node] = Point(idx, 0)
            
    # Build relative positions: every other light is the one unplaced light that
    # is wired to both the light to its left and the light above it
    visited = set(edge + other_edge)
    for x in range(1, n):
        for y in range(1, n):
            above = am[x-1][y]
            left = am[x][y-1]
            candidates = graph.get_neighbors(above).intersection(graph.get_neighbors(left))
            for c in candidates:
                if c in visited:
                    continue
                am[x][y] = c
                if c in impt_coords:
                    relative_coords[c] = Point(x, y)
                visited.add(c)
                break
    
    # Ensure all are tiled correctly
    uniq_elems = set([am[x][y] for x in range(n) for y in range(n)])
    assert len(uniq_elems) == n * n, f"There are less than {n*n} elems: got {len(uniq_elems)}"
    assert target in uniq_elems, "Target not in set"
    for node in impt_coords:
        assert node in relative_coords, f"Light {node} was never placed"

    # Every wire is one step, so graph distance == manhattan distance
    for (a, ac), (b, bc) in combinations(zip(anchor_ids, anchor_coords), 2):
        path = graph.get_path(a, b)
        assert len(path) - 1 == get_man_dist(ac, bc), f"Path is {path}"

    # Find translation
    translate_fn = find_translation(
        tuple(relative_coords[i] for i in anchor_ids),
        tuple(anchor_coords),
    )

    return translate_fn(relative_coords[target])

def parse_anchor(raw: str) -> tuple[int, Point]:
    """ Parse one --anchor argument, e.g. '1:47,30'
    >>> parse_anchor('1:47,30')
    (1, Point(x=47, y=30))
    """
    node, coords = raw.split(':')
    x, y = coords.split(',')

    return int(node), Point(int(x), int(y))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input_file', type=str)
    parser.add_argument('--anchor', action='append', metavar='ID:X,Y',
                        help='pin light ID at coordinates X,Y (3 anchors, e.g. 1:47,30)')
    parser.add_argument('--target', type=int, default=TARGET,
                        help=f'light to locate (default {TARGET})')
    args = parser.parse_args()
    file = args.input_file

    with open(file) as f:
        raw_data = f.readlines()

    edges = []
    for row in raw_data:
        edges.extend(parse_node(row.strip()))
    graph = Graph(edges)

    print(f"Part 1: {part1(graph)}")
    if args.anchor:
        anchors = [parse_anchor(raw) for raw in args.anchor]
        print(f"Part 2: {part2(graph, tuple(i for i, _ in anchors), tuple(c for _, c in anchors), args.target)}")
    else:
        print(f"Part 2: {part2(graph, target=args.target)}")
