import re
from fractions import Fraction
from pathlib import Path

AT_RE = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
BETWEEN_RE = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def read() -> list[str]:
    return Path(__file__).with_name("input.txt").read_text().strip().splitlines()


def parse(lines: list[str]) -> list[tuple]:
    rules: list[tuple] = []
    for line in lines:
        if m := AT_RE.match(line):
            rules.append(("at", m.group(1), int(m.group(2)), int(m.group(3))))
        elif m := FROM_RE.match(line):
            rules.append(
                ("from", m.group(1), int(m.group(2)), int(m.group(3)), m.group(4))
            )
        elif m := BETWEEN_RE.match(line):
            rules.append(("between", m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
    return rules


def resolve_locations(lines: list[str]) -> dict[str, tuple[Fraction, Fraction]]:
    rules = parse(lines)
    names = sorted(
        {
            name
            for r in rules
            for name in (
                (r[1],)
                if r[0] == "at"
                else (r[1], r[4])
                if r[0] == "from"
                else (r[1], r[2], r[3])
            )
        }
    )
    idx_of = {name: i for i, name in enumerate(names)}
    pivots: dict[int, tuple[dict[int, Fraction], Fraction, Fraction]] = {}

    def add_equation(coeffs: dict[int, Fraction], rx: int, ry: int) -> None:
        row = {c: v for c, v in coeffs.items() if v != 0}
        rhs_x, rhs_y = Fraction(rx), Fraction(ry)
        while row:
            lead = min(row)
            if lead in pivots:
                p_row, p_x, p_y = pivots[lead]
                factor = row[lead]
                for col, val in p_row.items():
                    nv = row.get(col, Fraction(0)) - factor * val
                    if nv == 0:
                        row.pop(col, None)
                    else:
                        row[col] = nv
                rhs_x -= factor * p_x
                rhs_y -= factor * p_y
            else:
                inv = Fraction(1) / row[lead]
                pivots[lead] = (
                    {col: val * inv for col, val in row.items()},
                    rhs_x * inv,
                    rhs_y * inv,
                )
                return

    for rule in rules:
        kind = rule[0]
        if kind == "at":
            _, a, x, y = rule
            add_equation({idx_of[a]: Fraction(1)}, x, y)
        elif kind == "from":
            _, y_name, dx, dy, x_name = rule
            row: dict[int, Fraction] = {}
            row[idx_of[y_name]] = row.get(idx_of[y_name], Fraction(0)) + 1
            row[idx_of[x_name]] = row.get(idx_of[x_name], Fraction(0)) - 1
            add_equation(row, dx, dy)
        elif kind == "between":
            _, z_name, x_name, y_name = rule
            row = {}
            for name, weight in ((z_name, 2), (x_name, -1), (y_name, -1)):
                row[idx_of[name]] = row.get(idx_of[name], Fraction(0)) + weight
            add_equation(row, 0, 0)

    # Back-substitute to reduced row echelon form
    for col in sorted(pivots, reverse=True):
        p_row, p_x, p_y = pivots[col]
        for other in list(pivots):
            if other < col and col in pivots[other][0]:
                o_row, o_x, o_y = pivots[other]
                factor = o_row[col]
                for k, v in p_row.items():
                    nv = o_row.get(k, Fraction(0)) - factor * v
                    if nv == 0:
                        o_row.pop(k, None)
                    else:
                        o_row[k] = nv
                pivots[other] = (o_row, o_x - factor * p_x, o_y - factor * p_y)

    return {
        names[col]: (rx, ry)
        for col, (row, rx, ry) in pivots.items()
        if len(row) == 1
    }


def format_coord(coord: tuple[Fraction, Fraction]) -> str:
    x, y = coord
    assert x.denominator == 1 and y.denominator == 1, f"Non-integer coord: {coord}"
    return f"{int(x)},{int(y)}"


def solve_one(lines: list[str]) -> str:
    return format_coord(resolve_locations(lines)["SHOVEL"])


def solve_two(lines: list[str]) -> str:
    return format_coord(resolve_locations(lines)["X"])


if __name__ == "__main__":
    data = read()
    print(f"Result 1: {solve_one(data)}")
    print(f"Result 2: {solve_two(data)}")
