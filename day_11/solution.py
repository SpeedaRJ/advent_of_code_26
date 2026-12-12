import re
from pathlib import Path

INST_RE = re.compile(
    r"^acc = (?:(acc \+ )?(-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)


def read() -> list[str]:
    return Path(__file__).with_name("input.txt").read_text().strip().splitlines()


def parse(lines: list[str]) -> list[tuple[str, int, str | None, int | None]]:
    instructions: list[tuple[str, int, str | None, int | None]] = []
    for line in lines:
        m = INST_RE.match(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line}")
        if m.group(1) is not None:
            op, val = "add", int(m.group(2))
        elif m.group(3) is not None:
            op, val = "sub", int(m.group(3))
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
        cond_op = m.group(4)
        cond_val = int(m.group(5)) if m.group(5) is not None else None
        instructions.append((op, val, cond_op, cond_val))
    return instructions


def run(lines: list[str], acc: int) -> int:
    for op, val, cond_op, cond_val in parse(lines):
        if cond_op == "<" and not (acc < cond_val):
            continue
        if cond_op == ">" and not (acc > cond_val):
            continue
        if op == "add":
            acc = acc + val
        else:
            acc = val - acc
    return acc


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        prev_lo, prev_hi = merged[-1]
        if lo <= prev_hi + 1:
            if hi > prev_hi:
                merged[-1] = (prev_lo, hi)
        else:
            merged.append((lo, hi))
    return merged


def preimage_intervals(
    lines: list[str], target: int
) -> list[tuple[int, int]]:
    """Trace all integer inputs mapping to `target` by inverting each step."""
    intervals: list[tuple[int, int]] = [(target, target)]

    for op, val, cond_op, cond_val in reversed(parse(lines)):
        next_intervals: list[tuple[int, int]] = []

        # Branch where the guard is false (instruction skipped: a == b)
        if cond_op == "<":
            for lo, hi in intervals:
                nlo = max(lo, cond_val)
                if nlo <= hi:
                    next_intervals.append((nlo, hi))
        elif cond_op == ">":
            for lo, hi in intervals:
                nhi = min(hi, cond_val)
                if lo <= nhi:
                    next_intervals.append((lo, nhi))

        # Branch where the guard is true (or absent): a = f^{-1}(b)
        for lo, hi in intervals:
            if op == "add":
                alo, ahi = lo - val, hi - val
            else:
                alo, ahi = val - hi, val - lo

            if cond_op == "<":
                ahi = min(ahi, cond_val - 1)
            elif cond_op == ">":
                alo = max(alo, cond_val + 1)

            if alo <= ahi:
                next_intervals.append((alo, ahi))

        intervals = merge_intervals(next_intervals)

    return intervals


def solve_one(lines: list[str]) -> int:
    return run(lines, 2026)


def solve_two(lines: list[str]) -> int:
    return sum(hi - lo + 1 for lo, hi in preimage_intervals(lines, 2026))


if __name__ == "__main__":
    data = read()
    print(f"Result 1: {solve_one(data)}")
    print(f"Result 2: {solve_two(data)}")
