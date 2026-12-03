from collections import Counter
from itertools import pairwise
from pathlib import Path

COLORS = "roygbv"
N = len(COLORS)
COLOR_IDX = {c: i for i, c in enumerate(COLORS)}


def read() -> str:
    return Path(__file__).with_name("input.txt").read_text().strip()


def step_distance(current: int, target: int) -> int:
    return (target - current) % N or N


def solve_one(data: str) -> int:
    indices = [COLOR_IDX[c] for c in data.strip()]
    return sum(step_distance(a, b) for a, b in pairwise([0, *indices]))


def solve_two(data: str) -> int:
    counts = Counter(COLOR_IDX[c] for c in data.strip())
    total_distance = 0
    current = 0

    while counts:
        best_step, best_idx = max((step_distance(current, idx), idx) for idx in counts)
        n = counts.pop(best_idx)
        total_distance += best_step + (n - 1) * N
        current = best_idx

    return total_distance


if __name__ == "__main__":
    data = read()
    print(f"Result 1: {solve_one(data)}")
    print(f"Result 2: {solve_two(data)}")
