from math import isqrt
from pathlib import Path


def read() -> tuple[str, int, int]:
    lines = Path(__file__).with_name("input.txt").read_text().strip().splitlines()
    seed = lines[0].split(": ", 1)[1]
    start = int(lines[1].split(": ", 1)[1])
    length = int(lines[2].split(": ", 1)[1])
    return seed, start, length


def char_at(seed: str, pos: int) -> str:
    seed_len = len(seed)
    p = pos
    while p >= seed_len:
        d = p - seed_len
        n = (isqrt(8 * d + 1) + 1) // 2
        offset = d - (n - 1) * n // 2
        p = 2 * n - 2 - offset
    return seed[p]


def password(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


def solve_one(seed: str, start: int, length: int) -> str:
    return password(seed, start, length)


def solve_two(seed: str, start: int, length: int) -> str:
    return password(seed, start + 100_000_000_000_000, length)


if __name__ == "__main__":
    seed, start, length = read()
    print(f"Result 1: {solve_one(seed, start, length)}")
    print(f"Result 2: {solve_two(seed, start, length)}")
