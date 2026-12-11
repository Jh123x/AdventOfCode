#!/usr/bin/python

"""Small worked examples for day 7.

Run from this directory:

    python3 -m unittest test_main -v

Each fixture is tiny enough to check by hand:

    test.txt   the puzzle's part-1 example (SHOVEL)
    test2.txt  minimal part-2 case: propagation cannot start, yet X is fixed
    test3.txt  mixed `at` / `from` / `between`, shuffled, plus a decoy chain
    test4.txt  a three-point cycle that only the linear solve can untangle
    test5.txt  midpoints that land on .5 (not integers)

Part 1 is a dependency walk.  Part 2 is not: X's component cannot be reached
by that walk, so the part-2 tests hand ``part_2`` the raw instruction lines
and let it solve the whole component.  ``part2()`` below is the only place the
tests touch that function, so adapt it if you settle on a different signature.
"""

import contextlib
import doctest
import inspect
import io
import os
import unittest

import main
from main import Graph, Point, parse_inst, parse_point, parse_raw_inst

HERE = os.path.dirname(os.path.abspath(__file__))
REAL_INPUT = "input.txt"


def load(name: str) -> list[str]:
    """Read an instruction file, dropping blank lines."""
    with open(os.path.join(HERE, name)) as f:
        return [line.strip() for line in f if line.strip()]


def part1(name: str, targets: list[str]) -> Graph:
    """Resolve targets with ordinary propagation (the part-1 answer)."""
    return parse_raw_inst(load(name), targets)


def part2(name: str, target: str = "X"):
    """Resolve any target from raw lines - part 2 needs every constraint."""
    return main.part_2(load(name), target)


# The stub still takes a single already-resolved Graph, which cannot carry the
# constraints X needs.  Skip until it takes (instructions, target) instead.
PART2_READY = len(inspect.signature(main.part_2).parameters) >= 2


class TestPoint(unittest.TestCase):
    def test_add(self):
        self.assertEqual(Point(1, 2) + Point(3, 4), Point(4, 6))

    def test_sub(self):
        self.assertEqual(Point(1, 2) - Point(3, 4), Point(-2, -2))

    def test_neg(self):
        self.assertEqual(-Point(3, -4), Point(-3, 4))

    def test_btwn(self):
        self.assertEqual(Point(0, 0).btwn(Point(10, 4)), Point(5, 2))

    def test_btwn_is_symmetric(self):
        a, b = Point(3, 7), Point(11, -1)
        self.assertEqual(a.btwn(b), b.btwn(a))

    def test_ext_reflects_a_through_the_middle(self):
        self.assertEqual(Point(5, 2).ext(Point(0, 0)), Point(10, 4))

    def test_ext_round_trips(self):
        a, b = Point(3, 7), Point(-1, 3)
        self.assertEqual(a.btwn(b).ext(a), b)

    def test_wrong_type_is_rejected(self):
        with self.assertRaises(ValueError):
            Point(0, 0) + (1, 2)

    @unittest.expectedFailure
    def test_btwn_keeps_half_integers(self):
        # Known bug: //2 floors (0+1)//2 to 0 instead of 0.5.  The real input
        # has half-integer midpoints (see test5.txt), so this must be exact.
        self.assertEqual(Point(0, 0).btwn(Point(1, 1)), Point(0.5, 0.5))


class TestParse(unittest.TestCase):
    def test_parse_point_signed(self):
        self.assertEqual(parse_point("+100,-10"), Point(100, -10))
        self.assertEqual(parse_point("-3,+4"), Point(-3, 4))

    def test_at_rule_has_no_dependencies(self):
        insts = parse_inst("A is at 1,2")
        self.assertEqual(len(insts), 1)
        self.assertEqual(insts[0].dependencies, set())
        self.assertEqual(insts[0].fn(Graph()).get_by_name("A"), Point(1, 2))

    def test_relative_rule_works_both_ways(self):
        insts = parse_inst("B is +2,-3 from A")
        self.assertEqual(len(insts), 2)

        forward = next(i for i in insts if i.dependencies == {"A"})
        backward = next(i for i in insts if i.dependencies == {"B"})

        g = Graph()
        g.add("A", Point(10, 10))
        self.assertEqual(forward.fn(g).get_by_name("B"), Point(12, 7))

        g = Graph()
        g.add("B", Point(12, 7))
        self.assertEqual(backward.fn(g).get_by_name("A"), Point(10, 10))

    def test_between_rule_works_all_three_ways(self):
        insts = parse_inst("M is between A and B")
        self.assertEqual(len(insts), 3)

        g = Graph()
        g.add("A", Point(0, 0))
        g.add("B", Point(10, 4))
        self.assertEqual(
            next(i for i in insts if i.dependencies == {"A", "B"})
            .fn(g).get_by_name("M"),
            Point(5, 2),
        )

        g = Graph()
        g.add("A", Point(0, 0))
        g.add("M", Point(5, 2))
        self.assertEqual(
            next(i for i in insts if i.dependencies == {"A", "M"})
            .fn(g).get_by_name("B"),
            Point(10, 4),
        )

        g = Graph()
        g.add("B", Point(10, 4))
        g.add("M", Point(5, 2))
        self.assertEqual(
            next(i for i in insts if i.dependencies == {"B", "M"})
            .fn(g).get_by_name("A"),
            Point(0, 0),
        )


class TestGraph(unittest.TestCase):
    def test_add_and_look_up(self):
        g = Graph()
        g.add("A", Point(1, 2))
        self.assertEqual(g.get_by_name("A"), Point(1, 2))
        self.assertEqual(g.get_point(Point(1, 2)), {"A"})
        self.assertEqual(g.get_point(Point(0, 0)), set())

    def test_missing_name_raises(self):
        with self.assertRaises(KeyError):
            Graph().get_by_name("NOPE")

    def test_inconsistent_duplicate_is_rejected(self):
        g = Graph()
        g.add("A", Point(1, 2))
        with self.assertRaises(AssertionError):
            g.add("A", Point(1, 3))


class TestPart1(unittest.TestCase):
    def test_puzzle_example(self):
        g = part1("test.txt", ["SHOVEL"])
        self.assertEqual(g.get_by_name("SHOVEL"), Point(10185, 13797))

    def test_instruction_order_does_not_matter(self):
        g = parse_raw_inst(list(reversed(load("test.txt"))), ["SHOVEL"])
        self.assertEqual(g.get_by_name("SHOVEL"), Point(10185, 13797))

    def test_mixed_offsets_and_midpoints(self):
        g = part1("test3.txt", ["SHOVEL", "UNRELATED"])
        self.assertEqual(g.get_by_name("SHOVEL"), Point(105, 48))
        self.assertEqual(g.get_by_name("UNRELATED"), Point(4, -4))

    def test_real_input(self):
        g = part1(REAL_INPUT, ["SHOVEL"])
        self.assertEqual(g.get_by_name("SHOVEL"), Point(10473, 16877))

    def test_unresolvable_target_raises(self):
        # test2.txt is deliberately not solvable by propagation alone.
        # parse_raw_inst prints a diagnostic before raising; keep it quiet.
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError):
                part1("test2.txt", ["X"])


@unittest.skipUnless(PART2_READY, "part_2 still takes a resolved Graph; see PART2_READY")
class TestPart2(unittest.TestCase):
    def test_minimal_case_propagation_cannot_start(self):
        # X = mid(A, P) and P = mid(X, B): each rule needs the other's answer.
        # Solving gives X = (2A + B) / 3 = (6, 4).
        self.assertEqual(part2("test2.txt"), Point(6, 4))

    def test_three_point_cycle(self):
        # X = mid(A,P), P = mid(B,Q), Q = mid(C,X) -> X = (4A + 2B + C) / 7.
        self.assertEqual(part2("test4.txt"), Point(4, 1))

    def test_half_integer_intermediate_points(self):
        self.assertEqual(part2("test5.txt", "SHOVEL"), Point(1, 1))

    def test_real_input(self):
        # X's component has free degrees of freedom elsewhere, but X itself is
        # pinned down uniquely.
        self.assertEqual(part2(REAL_INPUT), Point(12939, 11091))


class TestDoctests(unittest.TestCase):
    def test_module_doctests(self):
        # verbose=False so `-m unittest -v` (which leaves -v in sys.argv)
        # does not make doctest echo every example.
        failures, _ = doctest.testmod(main, verbose=False)
        self.assertEqual(failures, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
