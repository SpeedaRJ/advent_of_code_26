from pathlib import Path


def read() -> list[str]:
    return Path(__file__).with_name("input.txt").read_text().strip().splitlines()


def find_pattern(barcode: str) -> tuple[int, dict[int, str]]:
    known = [(i, ch) for i, ch in enumerate(barcode) if ch != "?"]
    for k in range(1, len(barcode) + 1):
        seen: dict[int, str] = {}
        for i, ch in known:
            r = i % k
            if r not in seen:
                seen[r] = ch
            elif seen[r] != ch:
                break
        else:
            return k, seen
    return len(barcode), dict(known)


def min_instructions(barcode: str) -> int:
    return find_pattern(barcode)[0]


def solve_one(barcodes: list[str]) -> int:
    return sum(min_instructions(b) for b in barcodes)


def solve_two(barcodes: list[str]) -> int:
    return min_instructions("".join(barcodes))


if __name__ == "__main__":
    data = read()
    print(f"Result 1: {solve_one(data)}")
    print(f"Result 2: {solve_two(data)}")