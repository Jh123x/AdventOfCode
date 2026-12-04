#!/usr/bin/python

import argparse
from itertools import islice

ALL_COLORS = 'roygvb'
def batched(iterable, n, *, strict=False):
    # batched('ABCDEFG', 3) ? ABC DEF G
    if n < 1:
        raise ValueError('n must be at least one')
    iterator = iter(iterable)
    while batch := tuple(islice(iterator, n)):
        if strict and len(batch) != n:
            raise ValueError('batched(): incomplete batch')
        yield batch

def is_correct_chunk(inst: str, chunk_size: int) -> bool:
    """
    >>> is_correct_chunk('??????', 1)
    True
    >>> is_correct_chunk('roygvb', 6)
    True
    >>> is_correct_chunk('royroyroy', 3)
    True
    >>> is_correct_chunk('royroyroy', 4)
    False
    >>> is_correct_chunk('?oyr?yro?', 4)
    False
    >>> is_correct_chunk('?oyr?yro?', 3)
    True
    """

    if len(inst) == chunk_size:
        return True
    
    constraints = ['?'] * chunk_size
    for curr_set in batched(inst, chunk_size):
        for idx, c in enumerate(curr_set):
            # print(idx, c, constraints)
            curr_chr = constraints[idx]
            if curr_chr == c or c == '?':
                continue
            if curr_chr == '?':
                constraints[idx] = c
                continue
            # print('hit')
            return False
    return True

def min_repeat(inst: str) -> int:
    """
    >>> min_repeat('rrrrrr')
    1
    >>> min_repeat('rbrbrbrbrb')
    2
    >>> min_repeat('roygvb')
    6
    """

    for l in range(1, len(inst)):
        if not is_correct_chunk(inst, l):
            continue
        return l
    return len(inst)
    
def part1(instructions: list[str]) -> int:
    return sum(min_repeat(inst) for inst in instructions)

def part2(instructions: list[str]) -> int:
    return min_repeat(''.join(instructions))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=str)
    args = parser.parse_args()
    file_name = args.input_file

    with open(file_name) as f:
        data = list(map(lambda x: x.strip(), f.readlines()))
    
    print(f"Part 1: {part1(data)}")
    print(f"Part 2: {part2(data)}")
