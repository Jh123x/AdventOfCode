#!/usr/bin/python

"""2026 day 8: recovering a password from an exponentially long string.

The string is built by repeatedly appending a reversed slice of what is
already there.  Direct construction is impossible for part 2 (the answer
starts around position 10**14), so instead we index into the string
recursively.

Let ``s = len(seed)`` and let ``S_k`` be the string after ``k`` extensions.
Each extension ``k`` appends ``reversed(S_k[k : 2*k+1])``, which has length
``k+1``, so

    |S_k| = L_k = s + k*(k+1)/2.

The appended block therefore occupies exactly the positions
``[L_k, L_{k+1})``.  For a position ``p`` in that block with offset
``d = p - L_k``,

    S_{k+1}[p] = S_k[k : 2*k+1][k-d] = S_k[2*k-d].

That maps ``p`` to a strictly smaller index (for ``s >= 2``), so applying the
map until the index lies inside the seed gives the required character.  The
index shrinks roughly like ``sqrt(p)`` each step, hence the loop runs
``O(log log p)`` times -- six iterations for the part 2 position.  For any
64-bit position the chain has at most six levels, so producing ``length``
characters costs O(length) with a small constant, matching the Omega(length)
lower bound of having to emit that many characters.  ``part1`` also shares
one block lookup across the whole requested run whenever its positions are
still inside the same triangular block, which is what keeps the Python
constant small.
"""

from math import isqrt
import argparse

PART2_OFFSET = 100_000_000_000_000


def char_at(seed: str, pos: int) -> str:
    """Return ``seed``'s infinite extension at 0-based index ``pos``.

    >>> char_at('abcde', 0)
    'a'
    >>> char_at('abcde', 5)      # S_1 = abcdea
    'a'
    >>> char_at('abcde', 8)      # S_2 = abcdeacb, then 'e' is appended
    'e'
    >>> char_at('rhkgtncq', 10**14 + 1319)
    'k'
    """
    s = len(seed)
    while pos >= s:
        # Largest k with L_k <= pos.  L_k = s + k(k+1)/2, so
        # k = floor((sqrt(1 + 8(pos - s)) - 1) / 2).
        k = (isqrt(1 + 8 * (pos - s)) - 1) // 2
        # pos_new = 2k - (pos - L_k), simplified.  It is < pos.
        pos = s + k * (k + 5) // 2 - pos
    return seed[pos]


def part1(seed: str, start: int, length: int) -> str:
    """Return ``length`` characters starting at 1-based position ``start``.

    >>> part1('abcde', 1, 5)
    'abcde'
    >>> part1('abcde', 60, 8)
    'dceacbed'
    >>> part1('abcde', 60 + PART2_OFFSET, 8)
    'edebcaac'
    """
    # Inlined, hoisted version of char_at: this is the hot path, and keeping
    # ``s``/``8*s-1`` local saves a surprising amount of time.  Equivalence
    # with char_at (and with the literal baseline) is covered by the tests.
    s = len(seed)
    c = 8 * s - 1
    positions = [start - 1 + i for i in range(length)]
    lo = start - 1
    hi = lo + length - 1

    # All requested positions start out adjacent.  While they all sit in the
    # same triangular block, one isqrt serves the whole group: k is monotone
    # in p, so k(min) == k(max) implies every position has that same k.
    # The transform reverses the group, hence the bounds swap.
    while lo >= s and hi >= s:
        klo = (isqrt(8 * lo - c) - 1) // 2
        khi = (isqrt(8 * hi - c) - 1) // 2
        if klo != khi:
            break
        base = s + klo * (klo + 5) // 2
        positions = [base - q for q in positions]
        lo, hi = base - hi, base - lo

    out = []
    append = out.append
    for q in positions:
        while q >= s:
            k = (isqrt(8 * q - c) - 1) // 2
            q = s + k * (k + 5) // 2 - q
        append(seed[q])
    return ''.join(out)


def part2(seed: str, start: int, length: int) -> str:
    """Part 1 with the password start shifted by ``PART2_OFFSET``.

    >>> part2('abcde', 60, 8)
    'edebcaac'
    """
    return part1(seed, start + PART2_OFFSET, length)


def parse_input(file_name: str) -> tuple[str, int, int]:
    """Parse a seed / password start / password length file.

    >>> parse_input('test.txt')
    ('abcde', 60, 8)
    """
    with open(file_name) as f:
        data = tuple(map(lambda x: x.strip(), f.readlines()))

    assert len(data) == 3, "Wrong file format"
    phrase, seed = data[0].split(': ')
    assert phrase == 'Seed'
    phrase, start = data[1].split(': ')
    assert phrase == 'Password start'
    start = int(start)
    phrase, length = data[2].split(': ')
    assert phrase == 'Password length'
    length = int(length)
    return seed, start, length


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input_file', type=str)
    args = parser.parse_args()

    seed, start, length = parse_input(args.input_file)

    print(f"Part 1: {part1(seed, start, length)}")
    print(f"Part 2: {part2(seed, start, length)}")
