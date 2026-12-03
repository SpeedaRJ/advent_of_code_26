from itertools import combinations
from pathlib import Path


def read() -> str:
    return Path(__file__).with_name("input.txt").read_text().strip().splitlines()


def solve_one(grid: list[str]) -> int:
    rows = [[c for c, ch in enumerate(line) if ch == "#"] for line in grid]
    trees = {(r, c) for r, cols in enumerate(rows) for c in cols}

    count = 0
    for r, cols in enumerate(rows):
        for c1, c2 in combinations(cols, 2):
            d = c2 - c1
            if (r + d, c1) in trees and (r + d, c2) in trees:
                count += 1

    return count


def solve_two(grid: list[str]) -> int:
    trees = {
        (r, c) for r, line in enumerate(grid) for c, ch in enumerate(line) if ch == "#"
    }

    count = 0
    for (r1, c1), (r2, c2) in combinations(sorted(trees), 2):
        dr, dc = r2 - r1, c2 - c1
        if dc > 0 and (r1 + dc, c1 - dr) in trees and (r2 + dc, c2 - dr) in trees:
            count += 1

    return count


if __name__ == "__main__":
    data = read()
    print(f"Result 1: {solve_one(data)}")
    print(f"Result 2: {solve_two(data)}")
