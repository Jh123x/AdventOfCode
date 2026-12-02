#!/usr/bin/python

import os
from collections import Counter
from typing import List

BASE_PATH = os.path.dirname(__file__)
FILE_NAME = os.path.join(BASE_PATH, 'input.txt')
FILE_NAME = os.path.join(BASE_PATH, 'test.txt')


def part1(data: List[int]) -> int:
    """Get the top 3 most common frequency"""
    counter = Counter(data)
    prod = 1
    for no in list(map(lambda x: x[0], sorted(counter.items(), key=lambda x: -x[1])))[:3]:
        prod *= no
    return prod
    
def part2(data: List[int]) -> int:
    """Get the top 3 least common frequency"""
    counter = Counter(data)
    prod = 1
    for no in list(map(lambda x: x[0], sorted(counter.items(), key=lambda x: x[1])))[:3]:
        prod *= no
    return prod
        

if __name__ == '__main__':
    with open(FILE_NAME) as f:
        data = list(map(lambda x: int(x), f.readlines()))

    print(f"Part 1: {part1(data)}")
    print(f"Part 2: {part2(data)}")
