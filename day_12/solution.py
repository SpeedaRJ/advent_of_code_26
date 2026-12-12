from collections import deque
from heapq import heappop, heappush
from pathlib import Path

DIRS: dict[str, tuple[int, int]] = {
    "N": (-1, 0),
    "E": (0, 1),
    "S": (1, 0),
    "W": (0, -1),
}
OPP: dict[str, str] = {"N": "S", "E": "W", "S": "N", "W": "E"}


def parse_rooms(text: str) -> dict[str, tuple[list[str], list[str]]]:
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    for block in text.strip().split('Room "')[1:]:
        name = block[0]
        body = block.split("\n", 1)[1].strip()
        rec_block, mun_block = [p.strip().splitlines() for p in body.split("\n\n") if p.strip()]
        rooms[name] = (rec_block, mun_block)
    return rooms


def read() -> dict[str, tuple[list[str], list[str]]]:
    return parse_rooms(Path(__file__).with_name("input.txt").read_text())


def mundane_distances(
    rooms: dict[str, tuple[list[str], list[str]]],
) -> dict[str, dict[tuple[str, str], int]]:
    size = len(next(iter(rooms.values()))[1])
    mid = size // 2
    doors = {"N": (0, mid), "E": (mid, size - 1), "S": (size - 1, mid), "W": (mid, 0)}
    result: dict[str, dict[tuple[str, str], int]] = {}

    for name, (_, grid) in rooms.items():
        dmat: dict[tuple[str, str], int] = {}
        for d1, start in doors.items():
            dist = {start: 0}
            q = deque([start])
            while q:
                r, c = q.popleft()
                nd = dist[(r, c)] + 1
                for dr, dc in DIRS.values():
                    nr, nc = r + dr, c + dc
                    if (
                        0 <= nr < size
                        and 0 <= nc < size
                        and grid[nr][nc] == "."
                        and (nr, nc) not in dist
                    ):
                        dist[(nr, nc)] = nd
                        q.append((nr, nc))
            for d2, target in doors.items():
                if d1 != d2 and target in dist:
                    dmat[(d1, d2)] = dist[target]
        result[name] = dmat

    return result


def expand_level(
    rooms: dict[str, tuple[list[str], list[str]]],
    prev_dist: dict[str, dict[tuple[str, str], int]],
) -> dict[str, dict[tuple[str, str], int]]:
    size = len(next(iter(rooms.values()))[0])
    mid = size // 2
    ports = {
        "N": (0, mid, "N"),
        "E": (mid, size - 1, "E"),
        "S": (size - 1, mid, "S"),
        "W": (mid, 0, "W"),
    }
    port_to_side = {v: k for k, v in ports.items()}
    inf = 10**30
    next_dist: dict[str, dict[tuple[str, str], int]] = {}

    for name, (rec, _) in rooms.items():
        dmat: dict[tuple[str, str], int] = {}
        for d1, start in ports.items():
            best: dict[tuple[int, int, str], int] = {start: 0}
            pq: list[tuple[int, tuple[int, int, str]]] = [(0, start)]
            while pq:
                cost, state = heappop(pq)
                if cost > best[state]:
                    continue
                if state in port_to_side and port_to_side[state] != d1:
                    dmat[(d1, port_to_side[state])] = cost

                r, c, sd = state
                sub_d = prev_dist[rec[r][c]]
                for sd2 in "NESW":
                    step_cost = sub_d.get((sd, sd2))
                    if step_cost is not None:
                        nc = cost + step_cost
                        nxt = (r, c, sd2)
                        if nc < best.get(nxt, inf):
                            best[nxt] = nc
                            heappush(pq, (nc, nxt))

                dr, dc = DIRS[sd]
                nr, nc_col = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc_col < size:
                    nxt = (nr, nc_col, OPP[sd])
                    nc = cost + 1
                    if nc < best.get(nxt, inf):
                        best[nxt] = nc
                        heappush(pq, (nc, nxt))
        next_dist[name] = dmat

    return next_dist


def shortest_crossing(
    rooms: dict[str, tuple[list[str], list[str]]],
    expansions: int,
    root: str = "T",
) -> int:
    dist = mundane_distances(rooms)
    for _ in range(expansions + 1):
        dist = expand_level(rooms, dist)
    return dist[root][("W", "E")]


def solve_one(rooms: dict[str, tuple[list[str], list[str]]]) -> int:
    return shortest_crossing(rooms, expansions=8)


if __name__ == "__main__":
    data = read()
    print(f"Result 1: {solve_one(data)}")
