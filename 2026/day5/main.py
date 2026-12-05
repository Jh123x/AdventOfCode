#!/usr/bin/python

import argparse
from itertools import product
from typing import Callable

class Fn:
    def __init__(self, name:str, fn: Callable[[int],int]):
        self.name = name
        self.fn = fn

    def apply(self, no:int) -> int:
        return self.fn(no)

    def __repr__(self) -> str:
        return self.name

def parse_inst(inst: str) -> Fn:
    """
    >>> parse_inst('[*9]').apply(10)
    90
    """
    inner = inst[1:-1]
    if inner == 'oct':
        return Fn("oct", lambda x: int(oct(x)[2:]))
    if inner == 'bksp':
        return Fn('bksp', lambda x: int(str(x)[:-1]) if len(str(x)) > 1 else 0)
    if '->' in inner :
        left, right = inner.split('->')
        return Fn(f'{left}->{right}', lambda x: int(str(x).replace(left, right)))
    if '*' in inner:
        val = int(inner[1:])
        return Fn(f"*{val}",lambda x: x * val)
    if '/' in inner:
        val = int(inner[1:])
        return Fn(f"/{val}", lambda x: x // val)
    return Fn(inner, lambda x: int(str(x) + inner))


def parse_insts(raw_inst: list[str]) -> list[Fn]:
    """
    >>> parse_insts(['[9]'])
    [9]
    >>> parse_insts(['[90]'])[0].apply(0)
    90
    """
    return [parse_inst(inst) for inst in raw_inst] 

def part1(raw_inst: list[str]) -> int:
    inst = parse_insts(raw_inst)
    s = set()
    for ops in product(inst, repeat=3):
        curr = 0
        for opt in ops:
            curr = opt.apply(curr)
        s.add(curr)
    return sum(s)

def part2(raw_inst: list[str]) -> int:
    insts = parse_insts(raw_inst)
    s = set([0])
    while True:
        new_set = set(s)
        for no in s:
            for inst in insts:
                new_no = inst.apply(no)
                if new_no >= 10_000:
                    continue
                new_set.add(new_no)
        if len(new_set) <= len(s):
            break
        s = new_set
    return sum(s)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input_file', type=str)
    args = parser.parse_args()

    file_name = args.input_file

    with open(file_name) as f:
        data = list(map(lambda x: x.strip(), f.readline().split(" ")))

    print(f"Part 1: {part1(data)}")
    print(f"Part 2: {part2(data)}")
