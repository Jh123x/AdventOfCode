#!/usr/bin/python

import os
import unittest
from itertools import combinations

from main import (
    ANCHOR_COORDS,
    ANCHOR_IDS,
    ORIENTATIONS,
    TARGET,
    Edge,
    Graph,
    Point,
    compose,
    find_translation,
    get_man_dist,
    parse_node,
    parse_anchor,
    part1,
    part2,
    reflect_x,
    reflect_y,
    rotate_right,
    translate,
)


HERE = os.path.dirname(os.path.abspath(__file__))

# The puzzle's small example: 4 9 2 / 1 6 5 / 3 8 7
EXAMPLE_IDS = [
    [4, 9, 2],
    [1, 6, 5],
    [3, 8, 7],
]

# Coordinates the example gives for lights 1, 2 and 3
EXAMPLE_ANCHORS = (Point(11, 20), Point(10, 22), Point(12, 20))


def build_grid(ids: list[list[int]]) -> Graph:
    """Build the unit-wire graph of a grid of light IDs."""
    edges = []
    for row, line in enumerate(ids):
        for col, node in enumerate(line):
            if col + 1 < len(line):
                edges.append(Edge(node, line[col + 1]))
            if row + 1 < len(ids):
                edges.append(Edge(node, ids[row + 1][col]))
    return Graph(edges)


def grid_ids(rows: int, cols: int) -> list[list[int]]:
    """Lay lights 1..rows*cols out row by row."""
    return [[1 + r * cols + c for c in range(cols)] for r in range(rows)]


def grid_coord(node: int, cols: int) -> Point:
    """Where `grid_ids` puts `node`."""
    return Point((node - 1) % cols, (node - 1) // cols)


def apply(fn, pt: Point, shift: Point) -> Point:
    moved = fn(pt)
    return Point(moved.x + shift.x, moved.y + shift.y)


def load_graph(name: str) -> Graph:
    edges = []
    with open(os.path.join(HERE, name)) as f:
        for row in f:
            if row.strip():
                edges.extend(parse_node(row.strip()))
    return Graph(edges)


class TestParseNode(unittest.TestCase):
    def test_single_connection(self):
        edges = parse_node("8-9")
        self.assertEqual(len(edges), 1)
        self.assertEqual((edges[0].f, edges[0].to), (8, 9))

    def test_many_connections(self):
        edges = parse_node("6-7,8,9")
        self.assertEqual([(e.f, e.to) for e in edges], [(6, 7), (6, 8), (6, 9)])

    def test_ids_are_ints(self):
        edge = parse_node("12-34")[0]
        self.assertIsInstance(edge.f, int)
        self.assertIsInstance(edge.to, int)

    def test_row_is_undirected_single_edge(self):
        self.assertEqual(repr(parse_node("7-8")[0]), "7->8")


class TestParseAnchor(unittest.TestCase):
    def test_parses_id_and_coordinates(self):
        self.assertEqual(parse_anchor("1:47,30"), (1, Point(47, 30)))

    def test_negative_coordinates(self):
        self.assertEqual(parse_anchor("9:-4,2"), (9, Point(-4, 2)))


class TestGraph(unittest.TestCase):
    def test_connections_are_undirected(self):
        graph = Graph([Edge(1, 2)])
        self.assertIn(2, graph.get_neighbors(1))
        self.assertIn(1, graph.get_neighbors(2))

    def test_unknown_node_has_no_neighbors(self):
        self.assertEqual(Graph([Edge(1, 2)]).get_neighbors(99), set())

    def test_corners_of_example(self):
        # 4 9 2 / 1 6 5 / 3 8 7 -> corners are 4, 2, 3 and 7
        self.assertEqual(set(build_grid(EXAMPLE_IDS).get_corners()), {2, 3, 4, 7})

    def test_path_between_opposite_corners(self):
        path = build_grid(EXAMPLE_IDS).get_path(4, 7)
        self.assertEqual(len(path) - 1, 4)  # 4 wires across a 3x3 grid
        self.assertEqual((path[0], path[-1]), (4, 7))

    def test_path_to_itself(self):
        self.assertEqual(build_grid(EXAMPLE_IDS).get_path(5, 5), (5,))

    def test_path_length_matches_manhattan_on_example(self):
        for a, b in ((1, 2), (1, 3), (2, 3)):
            graph = build_grid(EXAMPLE_IDS)
            self.assertEqual(
                len(graph.get_path(a, b)) - 1,
                get_man_dist(EXAMPLE_ANCHORS[a - 1], EXAMPLE_ANCHORS[b - 1]),
            )


class TestManhattan(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(get_man_dist(Point(0, 0), Point(3, 4)), 7)
        self.assertEqual(get_man_dist(Point(47, 30), Point(29, 59)), 47)

    def test_is_symmetric(self):
        a, b = Point(1, 9), Point(-4, 2)
        self.assertEqual(get_man_dist(a, b), get_man_dist(b, a))


class TestTransforms(unittest.TestCase):
    def test_rotate_right_quarter_turn(self):
        self.assertEqual(rotate_right(Point(1, 0)), Point(0, -1))
        self.assertEqual(rotate_right(Point(0, -1)), Point(-1, 0))
        self.assertEqual(rotate_right(Point(0, 1)), Point(1, 0))

    def test_rotate_right_four_times(self):
        once = compose(rotate_right, rotate_right, rotate_right, rotate_right)
        for pt in (Point(0, 0), Point(3, -5), Point(-7, 2)):
            self.assertEqual(once(pt), pt)

    def test_reflections_are_involutions(self):
        for pt in (Point(3, 4), Point(-2, 0)):
            self.assertEqual(reflect_x(reflect_x(pt)), pt)
            self.assertEqual(reflect_y(reflect_y(pt)), pt)

    def test_compose_applies_left_to_right(self):
        # translate first, then rotate: (1,0) -> (2,0) -> (0,-2)
        fn = compose(translate(1, 0), rotate_right)
        self.assertEqual(fn(Point(1, 0)), Point(0, -2))


class TestFindTranslation(unittest.TestCase):
    def test_recovers_every_orientation(self):
        relative = (Point(0, 1), Point(2, 0), Point(0, 2))  # example lights 1, 2, 3
        probe = Point(2, 2)  # example light 7
        shift = Point(100, 200)

        for orientation in ORIENTATIONS:
            with self.subTest(orientation=orientation):
                absolute = tuple(apply(orientation, p, shift) for p in relative)
                fn = find_translation(relative, absolute)

                self.assertEqual(fn(probe), apply(orientation, probe, shift))
                for rel_pt, abs_pt in zip(relative, absolute):
                    self.assertEqual(fn(rel_pt), abs_pt)

    def test_example_light_seven(self):
        fn = find_translation(
            (Point(0, 1), Point(2, 0), Point(0, 2)),
            EXAMPLE_ANCHORS,
        )
        self.assertEqual(fn(Point(2, 2)), Point(12, 22))

    def test_pure_translation(self):
        fn = find_translation(
            (Point(0, 0), Point(1, 0), Point(0, 1)),
            (Point(5, 5), Point(6, 5), Point(5, 6)),
        )
        self.assertEqual(fn(Point(0, 0)), Point(5, 5))

    def test_real_input_anchor_distances_are_consistent(self):
        # the anchors are only usable if their wiring distance equals their
        # coordinate distance, i.e. every wire is exactly one step
        graph = load_graph("input.txt")
        for (a, ac), (b, bc) in combinations(zip(ANCHOR_IDS, ANCHOR_COORDS), 2):
            self.assertEqual(len(graph.get_path(a, b)) - 1, get_man_dist(ac, bc))

    def test_collinear_anchors_are_rejected(self):
        with self.assertRaises(AssertionError):
            find_translation(
                (Point(0, 0), Point(1, 0), Point(2, 0)),
                (Point(0, 0), Point(1, 0), Point(2, 0)),
            )

    def test_non_isometric_anchors_are_rejected(self):
        with self.assertRaises(AssertionError):
            find_translation(
                (Point(0, 0), Point(1, 0), Point(0, 1)),
                (Point(0, 0), Point(1, 0), Point(0, 2)),
            )


class TestPart1(unittest.TestCase):
    def test_example(self):
        self.assertEqual(part1(build_grid(EXAMPLE_IDS)), 6)

    def test_example_file(self):
        self.assertEqual(part1(load_graph("test.txt")), 6)

    def test_real_input(self):
        self.assertEqual(part1(load_graph("input.txt")), 787)


class TestPart2(unittest.TestCase):
    def test_example_light_seven(self):
        graph = build_grid(EXAMPLE_IDS)
        self.assertEqual(part2(graph, (1, 2, 3), EXAMPLE_ANCHORS, 7), Point(12, 22))

    def test_example_middle_light(self):
        graph = build_grid(EXAMPLE_IDS)
        self.assertEqual(part2(graph, (1, 2, 3), EXAMPLE_ANCHORS, 6), Point(11, 21))

    def test_example_file(self):
        self.assertEqual(
            part2(load_graph("test.txt"), (1, 2, 3), EXAMPLE_ANCHORS, 7),
            Point(12, 22),
        )

    def test_real_input(self):
        self.assertEqual(part2(load_graph("input.txt")), Point(32, 50))

    def test_every_orientation_on_generated_grids(self):
        # (side, anchor ids, target) - anchors must not be collinear
        cases = (
            (3, (1, 2, 4), 9),
            (4, (1, 2, 5), 16),
            (5, (1, 2, 6), 25),
        )
        shifts = (Point(0, 0), Point(100, -200))

        for side, anchor_ids, target in cases:
            graph = build_grid(grid_ids(side, side))
            for orientation in ORIENTATIONS:
                for shift in shifts:
                    with self.subTest(side=side, orientation=orientation, shift=shift):
                        absolute = tuple(
                            apply(orientation, grid_coord(node, side), shift)
                            for node in anchor_ids
                        )
                        self.assertEqual(
                            part2(graph, anchor_ids, absolute, target),
                            apply(orientation, grid_coord(target, side), shift),
                        )


class TestDoctests(unittest.TestCase):
    def test_module_doctests(self):
        import doctest
        import main

        failures, _ = doctest.testmod(main)
        self.assertEqual(failures, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
