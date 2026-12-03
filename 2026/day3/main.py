#!/usr/bin/python

import argparse

Point = tuple[int, int]

def part1(mp: list[str]) -> int:
    n = len(mp)
    count = 0
    for width in range(1, n):
        for x in range(n-width):
            for y in range(n-width):
                if mp[x][y] == mp[x+width][y] == mp[x][y+width] == mp[x+width][y+width] == '#':
                    count += 1
    return count


def get_sq(pt1: Point, pt2: Point) -> tuple[Point,Point]:
    """
    Straight lines
    >>> get_sq((0,0),(0,1))
    ((1, 0), (1, 1))
    >>> get_sq((0,0),(0,2))
    ((2, 0), (2, 2))

    Diagnonal lines
    >>> get_sq((0,1),(1,4))
    ((3, 0), (4, 3))
    """

    dx = pt2[0] - pt1[0]
    dy = pt2[1] - pt1[1]
    return (
        (pt1[0] + dy, pt1[1] - dx),
        (pt2[0] + dy, pt2[1] - dx),
    )

def is_square(l:int, pts: set[Point], *pt: Point) -> bool:
    return all(0 <= p[0] < l and 0<= p[1] < l and p in pts for p in pt)
                    

def part2(mp: list[str]) -> int:
    points = set()
    for x, row in enumerate(mp):
        for y, val in enumerate(row):
            if val != '#':
                continue
            points.add((x,y))

    return sum(sum(int( pt1 != pt2 and is_square(len(mp), points, pt1, pt2, *get_sq(pt1,pt2))) for pt2 in points) for pt1 in points) // 4
    

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=str)
    args = parser.parse_args()
    file_name = args.input_file

    with open(file_name) as f:
        data = f.readlines()
        mp = list(map(lambda x: x.strip(), data))

    print(f"Part 1: {part1(mp)}")
    print(f"Part 2: {part2(mp)}")
