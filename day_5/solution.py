from collections.abc import Callable
from pathlib import Path


def read() -> list[str]:
    return Path(__file__).with_name("input.txt").read_text().split()


def parse_button(token: str) -> Callable[[int], int]:
    op = token.strip("[]")
    if op == "oct":
        return lambda v: int(format(v, "o"))
    if op == "bksp":
        return lambda v: v // 10
    if op.startswith("*"):
        factor = int(op[1:])
        return lambda v: v * factor
    if op.startswith("/"):
        divisor = int(op[1:])
        return lambda v: v // divisor
    if "->" in op:
        old, new = op.split("->")
        return lambda v: int(str(v).replace(old, new))
    return lambda v: int(f"{v}{op}")


def reachable_sum(
    tokens: list[str],
    max_presses: int | None = None,
    max_value: int | None = None,
) -> int:
    buttons = [parse_button(t) for t in tokens]
    seen = {0}
    frontier = {0}
    steps = 0

    while frontier and (max_presses is None or steps < max_presses):
        next_frontier = set()
        for val in frontier:
            for press in buttons:
                nxt = press(val)
                if (max_value is None or nxt <= max_value) and nxt not in seen:
                    seen.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        steps += 1

    return sum(seen)


def solve_one(tokens: list[str]) -> int:
    return reachable_sum(tokens, max_presses=3)


def solve_two(tokens: list[str]) -> int:
    return reachable_sum(tokens, max_value=9999)


if __name__ == "__main__":
    data = read()
    print(f"Result 1: {solve_one(data)}")
    print(f"Result 2: {solve_two(data)}")