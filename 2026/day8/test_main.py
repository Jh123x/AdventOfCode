#!/usr/bin/python

"""Tests for the day 8 password solver.

The naive builder below is the reference ("baseline") implementation: it
performs exactly the operations described by the puzzle.  The fast solver is
checked against it exhaustively on inputs small enough to build directly, and
against the two worked examples at full size.
"""

import os
import unittest

from main import PART2_OFFSET, char_at, part1, part2, parse_input


HERE = os.path.dirname(os.path.abspath(__file__))


def baseline(seed: str, start: int, length: int) -> str:
    """The literal puzzle algorithm, for small ``start`` only."""
    curr = list(seed)
    ptr = 0
    while len(curr) < start + length:
        curr.extend(reversed(curr[ptr:(2 * ptr + 1)]))
        ptr += 1
    return ''.join(curr[start - 1:start - 1 + length])


def build(seed: str, size: int) -> str:
    """Build the extension until it has at least ``size`` characters."""
    curr = list(seed)
    ptr = 0
    while len(curr) < size:
        curr.extend(reversed(curr[ptr:(2 * ptr + 1)]))
        ptr += 1
    return ''.join(curr)


SEEDS = ('ab', 'abc', 'abcde', 'rhkgtncq', 'xyzxyz')


class TestExamples(unittest.TestCase):
    def test_small_example(self):
        self.assertEqual(part1('abcde', 60, 8), 'dceacbed')

    def test_small_example_part2(self):
        self.assertEqual(part2('abcde', 60, 8), 'edebcaac')

    def test_example_file(self):
        self.assertEqual(parse_input(os.path.join(HERE, 'test.txt')), ('abcde', 60, 8))
        seed, start, length = parse_input(os.path.join(HERE, 'test.txt'))
        self.assertEqual(part2(seed, start, length), 'edebcaac')

    def test_real_input(self):
        seed, start, length = parse_input(os.path.join(HERE, 'input.txt'))
        self.assertEqual((seed, start, length), ('rhkgtncq', 1320, 16))
        self.assertEqual(part1(seed, start, length), 'qckhtgkcntgrrkhh')
        self.assertEqual(part2(seed, start, length), 'kgthkrqtncthkrqc')


class TestCharAt(unittest.TestCase):
    def test_every_built_character(self):
        # char_at must agree with the literal construction at every index,
        # including the first character of every appended block.
        for seed in SEEDS:
            text = build(seed, 3000)
            for pos, expected in enumerate(text):
                with self.subTest(seed=seed, pos=pos):
                    self.assertEqual(char_at(seed, pos), expected)

    def test_appended_block_boundaries(self):
        # L_k = s + k(k+1)/2 starts each appended block; check both sides.
        for seed in SEEDS:
            s = len(seed)
            for k in range(0, 120):
                limit = s + k * (k + 1) // 2
                text = build(seed, limit + 2)
                for pos in range(limit - 2, limit + 2):
                    if 0 <= pos < len(text):
                        with self.subTest(seed=seed, k=k, pos=pos):
                            self.assertEqual(char_at(seed, pos), text[pos])


class TestEquivalentToBaseline(unittest.TestCase):
    def test_exhaustive_small_starts(self):
        # Every seed, every start in the first 400 characters, every length
        # 1..16 (crossing many block boundaries) must match the baseline.
        for seed in SEEDS:
            for start in range(1, 401):
                for length in range(1, 17):
                    with self.subTest(seed=seed, start=start, length=length):
                        self.assertEqual(
                            part1(seed, start, length),
                            baseline(seed, start, length),
                        )

    def test_a_million_is_still_reachable(self):
        # The baseline is still feasible here; the fast solver must match it.
        for seed in ('ab', 'rhkgtncq'):
            for start in (10**6, 10**6 + 1, 10**6 + 12345):
                self.assertEqual(part1(seed, start, 16), baseline(seed, start, 16))


if __name__ == '__main__':
    unittest.main(verbosity=2)
