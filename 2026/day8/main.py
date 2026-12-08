import argparse



def part1(seed: str, start:int, length:int) -> str:
    curr = list(seed)
    ptr = 0
    while len(curr) < start + length:
        curr.extend(reversed(curr[ptr:(2*ptr+1)]))
        ptr += 1

    return ''.join(curr[start-1: start-1+length])

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input_file', type=str)
    args = parser.parse_args()
    file_name = args.input_file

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

    print(f"Part 1: {part1(seed, start, length)}")
    print(f"Part 2: {part1(seed, start + 100000000000000, length)}")

