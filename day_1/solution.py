from collections import Counter
from math import prod
from pathlib import Path


def read() -> list[int]:
    lines = Path(__file__).with_name("input.txt").read_text().splitlines()
    return [int(line) for line in lines if line]


def solve(data: list[int], least_common: bool = False) -> int:
    ranked = Counter(data).most_common()
    picked = ranked[-3:] if least_common else ranked[:3]
    return prod(num for num, _ in picked)


if __name__ == "__main__":
    data = read()
    print(f"Solution 1: {solve(data)}")
    print(f"Solution 2: {solve(data, least_common=True)}")
