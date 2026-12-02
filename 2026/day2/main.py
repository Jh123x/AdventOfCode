#!/usr/bin/python

import os
import argparse
from collections import Counter

BASE_PATH = os.path.dirname(__file__)
lookup = 'roygbv'

def part1(instructions: str) -> int:
    """Takes in an instruction and check the distance travelled"""
    prev = 'r'
    ctr = 0
    for inst in instructions:
        if inst == prev:
            ctr += len(lookup)
        elif lookup.index(prev) < lookup.index(inst):
            ctr += lookup.index(inst) - lookup.index(prev)
        else:
            ctr += lookup.index(inst) - lookup.index(prev) + len(lookup)
        prev = inst
    return ctr

def part2(instructions: str) -> int:
    ctr = Counter(instructions)
    curr = 'r'
    new_instructions = []
    
    while len(ctr) > 0:
        if curr in ctr:
            new_instructions.append(ctr[curr] * curr)
            del ctr[curr]
            continue
        curr = lookup[(lookup.index(curr) - 1 + len(lookup)) % len(lookup)]

    return part1(''.join(new_instructions))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input_file', type=str)
    args = parser.parse_args()
    with open(os.path.join(BASE_PATH, args.input_file)) as f:
        program = f.read().strip()
    print(f"Program: {program}")
    print(f"Part 1: {part1(program)}")
    print(f"Part 2: {part2(program)}")


