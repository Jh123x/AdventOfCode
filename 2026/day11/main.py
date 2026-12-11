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


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=str)
    args = parser.parse_args()
    file_name = args.input_file

    with open(file_name) as f:
        program = f.readlines()

    print(f"Part 1: {part1(program)}")
