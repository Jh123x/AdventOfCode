#!/usr/bin/python

import argparse
from itertools import combinations
from collections import deque, namedtuple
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
    >>> compose(rotate_right,rotate_right,rotate_right,rotate_right)(Point(200,30))
    Point(x=200, y=30)
    """
    x, y = pt
    if x > 0 and y > 0:
        return Point(x, -y)
    if x > 0 and y < 0:
        return Point(-x, y)
    if x < 0 and y > 0:
        return Point(-x, y)
    return Point(x, -y)
    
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

def find_translation(relative_coords: tuple[Point,Point,Point], abs_coords: tuple[Point,Point,Point]) -> Callable[[Point], Point]:
    assert len(relative_coords) == len(abs_coords) == 3
    p1,p2,p3 = relative_coords
    ap1, ap2, ap3 = abs_coords

    # dx
    dx12 = p1[0] - p2[0]
    dx13 = p1[0] - p3[0]
    dx23 = p2[0] - p3[0]

    # dy
    dy12 = p1[1] - p2[1]
    dy13 = p1[1] - p3[1]
    dy23 = p2[1] - p3[1]

    # adx
    adx12 = ap1[0] - ap2[0]
    adx13 = ap1[0] - ap3[0]
    adx23 = ap2[0] - ap3[0]

    # ady
    ady12 = ap1[1] - ap2[1]
    ady13 = ap1[1] - ap3[1]
    ady23 = ap2[1] - ap3[1]

    # From the coords given
    assert adx12 == 18
    assert adx13 == -9
    assert adx23 == -27

    assert ady12 == -29
    assert ady13 == -5
    assert ady23 == 24

    x1, y1 = p1
    ax1, ay1 = ap1

    # All possible cases (Reflect / Rotate + Translate)
    if adx12 == dx12 and adx13 == dx13 and dx23 == adx23 and ady12 == dy12 and ady13 == dy13 and ady23 == dy23:
        return translate(ax1-x1, ay1-y1)

    if adx12 == dx12 and adx13 == dx13 and adx23 == dx23 and ady12 == -dy12 and ady13 == -dy13 and ady23 == -dy23:
        transform = compose(translate(ax1-x1, -ay1-y1), rotate_right, rotate_right, rotate_right)
        assert transform(p1) == ap1, f"{p1} -> {transform(p1)} != {ap1} (1)"
        assert transform(p2) == ap2, f"{p2} -> {transform(p2)} != {ap2} (2)"
        assert transform(p3) == ap3, f"{p3} -> {transform(p3)} != {ap3} (3)"
        return transform

    ...


def part2(graph: Graph) -> Point:
    corners = graph.get_corners()
    corner_paths = [graph.get_path(node1, node2) for node1, node2 in combinations(corners, 2)]
    edge = min(corner_paths, key=lambda x: len(x))
    edges = tuple(filter(lambda x: len(x) == len(edge), corner_paths))
    n = len(edge)
    impt_coords = (1,2,3,2026)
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
            
    # Build relative positions
    visited = set(edge + other_edge)
    for x in range(1, n):
        for y in range(1, n):
            left = am[x-1][y]
            up = am[x][y-1]
            candidates = graph.get_neighbors(left).intersection(graph.get_neighbors(up))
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
    assert 2026 in uniq_elems, "Target not in set"
    
    coords: tuple[Point, Point, Point] = (Point(47,30), Point(29,59), Point(56,35))

    # Assert True => each point is move by (0, 1) or (1, 0)
    path1 = graph.get_path(1, 2)
    assert len(path1) - 1 == get_man_dist(coords[0], coords[1]), f"Path is {path1}"
    path2 = graph.get_path(2, 3)
    assert len(path2) - 1 == get_man_dist(coords[1], coords[2]), f"Path is {path2}"
    path3 = graph.get_path(1, 3)
    assert len(path3) - 1 == get_man_dist(coords[0], coords[2]), f"Path is {path3}"

    # Find translation
    translate_fn = find_translation(tuple([relative_coords[i] for i in range(1, 4)]), coords)

    return translate_fn(relative_coords[2026])

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input_file', type=str)
    args = parser.parse_args()
    file = args.input_file

    with open(file) as f:
        raw_data = f.readlines()

    edges = []
    for row in raw_data:
        edges.extend(parse_node(row.strip()))
    graph = Graph(edges)

    print(f"Part 1: {part1(graph)}")
    print(f"Part 2: {part2(graph)}")

