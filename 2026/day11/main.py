import argparse


def parse_var(var: str, acc: int) -> int:
    if var == "acc":
        return acc
    return int(var)


def parse_cond(cond: str, acc: int) -> bool:
    lhs, opt, rhs = cond.split(" ")
    l = parse_var(lhs, acc)
    r = parse_var(rhs, acc)
    match opt:
        case "<":
            return l < r
        case ">":
            return l > r
    raise ValueError(f"Unexpected opt ({opt}): {cond}")


def apply_update(code: str, acc: int) -> int:
    lhs, opt, rhs = code.strip().split(" ")
    l = parse_var(lhs, acc)
    r = parse_var(rhs, acc)

    match opt:
        case "+":
            return l + r
        case "-":
            return l - r
        case "*":
            return l * r
        case "/":
            return l // r

    raise ValueError(f"Unexpected opt ({opt}): code")



def execute(code_line: str, acc: int) -> int:
    lhs, rhs = code_line.split(" = ")
    assert lhs == "acc"
    cond = None
    if "if" in rhs:
        update, cond = rhs.split(" if ")
    else:
        update = rhs

    if cond is not None and not parse_cond(cond, acc):
        return acc

    return apply_update(update, acc)


def part1(code: list[str]) -> int:
    acc = 2026
    for line in code:
        acc = execute(line, acc)
    return acc


Interval = tuple[int, int]


def inverse_update(update: str) -> tuple[str, int]:
    """Describe the inverse of `acc = <update>`.

    ("shift", d)   -> acc_before = acc_after + d
    ("reflect", c) -> acc_before = c - acc_after
    """
    lhs, opt, rhs = update.split(" ")
    match opt:
        case "+":
            k = int(rhs) if lhs == "acc" else int(lhs)
            return ("shift", -k)
        case "-":
            if lhs == "acc":
                return ("shift", int(rhs))
            return ("reflect", int(lhs))
    raise ValueError(f"Unexpected opt ({opt}): {update}")


def map_intervals(intervals: list[Interval], kind: tuple[str, int]) -> list[Interval]:
    name, k = kind
    if name == "shift":
        return [(lo + k, hi + k) for lo, hi in intervals]
    return [(k - hi, k - lo) for lo, hi in intervals]


def clip(
    intervals: list[Interval], lo: int | None = None, hi: int | None = None
) -> list[Interval]:
    out = []
    for a, b in intervals:
        a = max(a, lo) if lo is not None else a
        b = min(b, hi) if hi is not None else b
        if a <= b:
            out.append((a, b))
    return out


def merge(first: list[Interval], second: list[Interval]) -> list[Interval]:
    merged: list[Interval] = []
    for lo, hi in sorted(first + second):
        if merged and lo <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def preimages(code: list[str], target: int) -> list[Interval]:
    """All accumulator values that make the program finish with `target`.

    The preimage of a single value is always a union of integer intervals,
    so we can track it symbolically instead of enumerating values.
    """
    values: list[Interval] = [(target, target)]

    for line in reversed(code):
        lhs, rhs = line.split(" = ")
        assert lhs == "acc"
        if " if " in rhs:
            update, cond = rhs.split(" if ")
        else:
            update, cond = rhs, None

        kind = inverse_update(update)
        if cond is None:
            values = map_intervals(values, kind)
            continue

        _, opt, threshold = cond.split(" ")
        t = int(threshold)
        if opt == "<":
            # cond true: acc < t, cond false: acc >= t
            inline = clip(values, t, None)
            reflected = clip(map_intervals(values, kind), None, t - 1)
        else:
            # cond true: acc > t, cond false: acc <= t
            inline = clip(values, None, t)
            reflected = clip(map_intervals(values, kind), t + 1, None)
        values = merge(inline, reflected)

    return values


def part2(code: list[str]) -> int:
    intervals = preimages(code, 2026)
    return sum(hi - lo + 1 for lo, hi in intervals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=str)
    args = parser.parse_args()
    file_name = args.input_file

    with open(file_name) as f:
        program = f.readlines()

    print(f"Part 1: {part1(program)}")
    print(f"Part 2: {part2(program)}")
