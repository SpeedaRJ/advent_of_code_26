from collections import deque
from pathlib import Path

SHAPES: dict[str, tuple[int, int, int, int]] = {
    "|": (1, 0, 1, 0),
    "-": (0, 1, 0, 1),
    "F": (0, 1, 1, 0),
    "7": (0, 0, 1, 1),
    "L": (1, 1, 0, 0),
    "J": (1, 0, 0, 1),
}

MASK_TO_SHAPE: dict[tuple[int, int, int, int], str] = {v: k for k, v in SHAPES.items()}

PRINT_TIME: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

DIRS: tuple[tuple[int, int], ...] = ((-1, 0), (0, 1), (1, 0), (0, -1))
OPP: tuple[int, ...] = (2, 3, 0, 1)


def read() -> list[str]:
    return Path(__file__).with_name("input.txt").read_text().strip().splitlines()


def deduce(grid: list[str]) -> list[str]:
    rows, cols = len(grid), len(grid[0])
    board = [list(row) for row in grid]

    def try_deduce(r: int, c: int) -> str | None:
        if board[r][c] != ".":
            return None
        must_on = 0
        must_off = 0
        state = [-1, -1, -1, -1]
        for d, (dr, dc) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols) or board[nr][nc] == "#":
                state[d] = 0
                must_off += 1
            else:
                nb = board[nr][nc]
                if nb != ".":
                    bit = SHAPES[nb][OPP[d]]
                    state[d] = bit
                    if bit:
                        must_on += 1
                    else:
                        must_off += 1

        if must_on == 2:
            mask = tuple(1 if s == 1 else 0 for s in state)
            return MASK_TO_SHAPE[mask]
        if must_off == 2:
            mask = tuple(0 if s == 0 else 1 for s in state)
            return MASK_TO_SHAPE[mask]
        return None

    queue: deque[tuple[int, int]] = deque(
        (r, c) for r in range(rows) for c in range(cols) if board[r][c] == "."
    )
    in_queue: set[tuple[int, int]] = set(queue)

    while queue:
        r, c = queue.popleft()
        in_queue.discard((r, c))
        shape = try_deduce(r, c)
        if shape is not None:
            board[r][c] = shape
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and board[nr][nc] == "."
                    and (nr, nc) not in in_queue
                ):
                    queue.append((nr, nc))
                    in_queue.add((nr, nc))

    return ["".join(row) for row in board]


def repair_single_loop(grid: list[str]) -> list[str]:
    rows, cols = len(grid), len(grid[0])
    total_traces = sum(ch != "#" for row in grid for ch in row)

    # Edge states: -1 = unknown, 0 = disconnected, 1 = connected
    h = [[-1] * (cols - 1) for _ in range(rows)]
    v = [[-1] * cols for _ in range(rows - 1)]

    # Union-Find over trace tiles to detect premature sub-loops
    n_cells = rows * cols
    parent = list(range(n_cells))
    size = [1] * n_cells

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra == rb:
            return
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]

    def get_edge(r: int, c: int, d: int) -> int:
        if d == 0:
            return 0 if r == 0 else v[r - 1][c]
        if d == 1:
            return 0 if c == cols - 1 else h[r][c]
        if d == 2:
            return 0 if r == rows - 1 else v[r][c]
        return 0 if c == 0 else h[r][c - 1]

    queue: deque[tuple[int, int]] = deque()
    in_queue: set[tuple[int, int]] = set()

    def enqueue(r: int, c: int) -> None:
        if 0 <= r < rows and 0 <= c < cols and grid[r][c] != "#":
            if (r, c) not in in_queue:
                queue.append((r, c))
                in_queue.add((r, c))

    def set_edge(r: int, c: int, d: int, val: int) -> bool:
        nr, nc = r + DIRS[d][0], c + DIRS[d][1]
        if not (0 <= nr < rows and 0 <= nc < cols):
            if val == 1:
                raise ValueError("Cannot connect outside board")
            return False
        if d == 0:
            cur = v[r - 1][c]
            if cur == val:
                return False
            if cur != -1:
                raise ValueError("Edge conflict")
            v[r - 1][c] = val
        elif d == 1:
            cur = h[r][c]
            if cur == val:
                return False
            if cur != -1:
                raise ValueError("Edge conflict")
            h[r][c] = val
        elif d == 2:
            cur = v[r][c]
            if cur == val:
                return False
            if cur != -1:
                raise ValueError("Edge conflict")
            v[r][c] = val
        else:
            cur = h[r][c - 1]
            if cur == val:
                return False
            if cur != -1:
                raise ValueError("Edge conflict")
            h[r][c - 1] = val

        if val == 1:
            a = r * cols + c
            b = nr * cols + nc
            ra, rb = find(a), find(b)
            if ra == rb and size[ra] < total_traces:
                raise ValueError("Premature sub-loop")
            union(a, b)

        enqueue(r, c)
        enqueue(nr, nc)
        return True

    # Seed known edges from obstructions and undamaged traces
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "#":
                for d in range(4):
                    set_edge(r, c, d, 0)
            elif ch in SHAPES:
                for d, bit in enumerate(SHAPES[ch]):
                    set_edge(r, c, d, bit)
            else:
                enqueue(r, c)

    unknown_h = [(r, c) for r in range(rows) for c in range(cols - 1) if h[r][c] == -1]
    unknown_v = [(r, c) for r in range(rows - 1) for c in range(cols) if v[r][c] == -1]

    while True:
        # 1. Propagate degree-2 constraints on queued cells
        while queue:
            r, c = queue.popleft()
            in_queue.discard((r, c))
            st = [get_edge(r, c, d) for d in range(4)]
            on = st.count(1)
            off = st.count(0)
            if on > 2 or off > 2:
                raise ValueError(f"Invalid degree at ({r}, {c})")
            if on == 2 and -1 in st:
                for d in range(4):
                    if st[d] == -1:
                        set_edge(r, c, d, 0)
            elif off == 2 and -1 in st:
                for d in range(4):
                    if st[d] == -1:
                        set_edge(r, c, d, 1)

        # 2. Forbid any unknown edge that would close a premature sub-loop
        changed = False
        next_h: list[tuple[int, int]] = []
        for r, c in unknown_h:
            if h[r][c] != -1:
                continue
            ra, rb = find(r * cols + c), find(r * cols + c + 1)
            if ra == rb and size[ra] < total_traces:
                set_edge(r, c, 1, 0)
                changed = True
            else:
                next_h.append((r, c))
        unknown_h = next_h

        next_v: list[tuple[int, int]] = []
        for r, c in unknown_v:
            if v[r][c] != -1:
                continue
            ra, rb = find(r * cols + c), find((r + 1) * cols + c)
            if ra == rb and size[ra] < total_traces:
                set_edge(r, c, 2, 0)
                changed = True
            else:
                next_v.append((r, c))
        unknown_v = next_v

        if not changed:
            break

    result: list[str] = []
    for r in range(rows):
        row_chars: list[str] = []
        for c in range(cols):
            if grid[r][c] == "#":
                row_chars.append("#")
            else:
                st = tuple(get_edge(r, c, d) for d in range(4))
                row_chars.append("." if -1 in st else MASK_TO_SHAPE[st])
        result.append("".join(row_chars))
    return result


def repair_single_loop(grid: list[str]) -> list[str]:
    rows, cols = len(grid), len(grid[0])
    total_traces = sum(ch != "#" for row in grid for ch in row)

    h = [[-1] * (cols - 1) for _ in range(rows)]
    v = [[-1] * cols for _ in range(rows - 1)]

    n_cells = rows * cols
    parent = list(range(n_cells))
    size = [1] * n_cells

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra == rb:
            return
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]

    def get_edge(r: int, c: int, d: int) -> int:
        if d == 0:
            return 0 if r == 0 else v[r - 1][c]
        if d == 1:
            return 0 if c == cols - 1 else h[r][c]
        if d == 2:
            return 0 if r == rows - 1 else v[r][c]
        return 0 if c == 0 else h[r][c - 1]

    queue: deque[tuple[int, int]] = deque()
    in_queue: set[tuple[int, int]] = set()

    def enqueue(r: int, c: int) -> None:
        if 0 <= r < rows and 0 <= c < cols and grid[r][c] != "#":
            if (r, c) not in in_queue:
                queue.append((r, c))
                in_queue.add((r, c))

    def set_edge(r: int, c: int, d: int, val: int) -> bool:
        nr, nc = r + DIRS[d][0], c + DIRS[d][1]
        if not (0 <= nr < rows and 0 <= nc < cols):
            if val == 1:
                raise ValueError("Cannot connect outside board")
            return False
        if d == 0:
            cur = v[r - 1][c]
            if cur == val:
                return False
            if cur != -1:
                raise ValueError("Edge conflict")
            v[r - 1][c] = val
        elif d == 1:
            cur = h[r][c]
            if cur == val:
                return False
            if cur != -1:
                raise ValueError("Edge conflict")
            h[r][c] = val
        elif d == 2:
            cur = v[r][c]
            if cur == val:
                return False
            if cur != -1:
                raise ValueError("Edge conflict")
            v[r][c] = val
        else:
            cur = h[r][c - 1]
            if cur == val:
                return False
            if cur != -1:
                raise ValueError("Edge conflict")
            h[r][c - 1] = val

        if val == 1:
            a = r * cols + c
            b = nr * cols + nc
            ra, rb = find(a), find(b)
            if ra == rb and size[ra] < total_traces:
                raise ValueError("Premature sub-loop")
            union(a, b)

        enqueue(r, c)
        enqueue(nr, nc)
        return True

    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "#":
                for d in range(4):
                    set_edge(r, c, d, 0)
            elif ch in SHAPES:
                for d, bit in enumerate(SHAPES[ch]):
                    set_edge(r, c, d, bit)
            else:
                enqueue(r, c)

    unknown_h = [(r, c) for r in range(rows) for c in range(cols - 1) if h[r][c] == -1]
    unknown_v = [(r, c) for r in range(rows - 1) for c in range(cols) if v[r][c] == -1]

    while True:
        while queue:
            r, c = queue.popleft()
            in_queue.discard((r, c))
            st = [get_edge(r, c, d) for d in range(4)]
            on = st.count(1)
            off = st.count(0)
            if on > 2 or off > 2:
                raise ValueError(f"Invalid degree at ({r}, {c})")
            if on == 2 and -1 in st:
                for d in range(4):
                    if st[d] == -1:
                        set_edge(r, c, d, 0)
            elif off == 2 and -1 in st:
                for d in range(4):
                    if st[d] == -1:
                        set_edge(r, c, d, 1)

        changed = False
        next_h: list[tuple[int, int]] = []
        for r, c in unknown_h:
            if h[r][c] != -1:
                continue
            ra, rb = find(r * cols + c), find(r * cols + c + 1)
            if ra == rb and size[ra] < total_traces:
                set_edge(r, c, 1, 0)
                changed = True
            else:
                next_h.append((r, c))
        unknown_h = next_h

        next_v: list[tuple[int, int]] = []
        for r, c in unknown_v:
            if v[r][c] != -1:
                continue
            ra, rb = find(r * cols + c), find((r + 1) * cols + c)
            if ra == rb and size[ra] < total_traces:
                set_edge(r, c, 2, 0)
                changed = True
            else:
                next_v.append((r, c))
        unknown_v = next_v

        if not changed:
            break

    result: list[str] = []
    for r in range(rows):
        row_chars: list[str] = []
        for c in range(cols):
            if grid[r][c] == "#":
                row_chars.append("#")
            else:
                st = tuple(get_edge(r, c, d) for d in range(4))
                row_chars.append("." if -1 in st else MASK_TO_SHAPE[st])
        result.append("".join(row_chars))
    return result


def print_time(grid: list[str]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in PRINT_TIME:
                total += PRINT_TIME[ch] * (1 + r + 1000 * c)
    return total


def solve_one(grid: list[str]) -> int:
    return print_time(deduce(grid))


def solve_two(grid: list[str]) -> int:
    return print_time(repair_single_loop(grid))


if __name__ == "__main__":
    data = read()
    print(f"Result 1: {solve_one(data)}")
    print(f"Result 2: {solve_two(data)}")
