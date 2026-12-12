from collections import deque
from heapq import heappop, heappush
from itertools import permutations
from math import prod
from pathlib import Path

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def read() -> list[list[str]]:
    raw = Path(__file__).with_name("input.txt").read_text().strip()
    return [block.splitlines() for block in raw.split("\n\n") if block.strip()]


def bfs_distances(
    grid: list[str], start: tuple[int, int]
) -> dict[tuple[int, int], int]:
    rows, cols = len(grid), len(grid[0])
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        d = dist[(r, c)] + 1
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if (
                0 <= nr < rows
                and 0 <= nc < cols
                and grid[nr][nc] != "#"
                and (nr, nc) not in dist
            ):
                dist[(nr, nc)] = d
                q.append((nr, nc))
    return dist


def min_matching_cost(
    positions: tuple[tuple[int, int], ...],
    shelters: list[tuple[int, int]],
    dist_from_shelter: list[dict[tuple[int, int], int]],
) -> int:
    k = len(positions)
    m = len(shelters)
    if k == 1:
        p = positions[0]
        return min(dist_from_shelter[j][p] for j in range(m))
    if k <= 5 and m <= 6:
        best = 10**18
        for perm in permutations(range(m), k):
            total = 0
            for i, j in enumerate(perm):
                total += dist_from_shelter[j][positions[i]]
                if total >= best:
                    break
            else:
                best = total
        return best

    # Hungarian algorithm (O(k^2 * m)) fallback for larger components
    cost = [[dist_from_shelter[j][positions[i]] for j in range(m)] for i in range(k)]
    u = [0] * (k + 1)
    v = [0] * (m + 1)
    p_match = [0] * (m + 1)
    way = [0] * (m + 1)
    for i in range(1, k + 1):
        p_match[0] = i
        j0 = 0
        minv = [10**18] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p_match[j0]
            delta = 10**18
            j1 = 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p_match[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p_match[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p_match[j0] = p_match[j1]
            j0 = j1
            if j0 == 0:
                break
    return -v[0]


def solve_component(
    grid: list[str],
    robots: list[tuple[int, int]],
    shelters: list[tuple[int, int]],
) -> int:
    dist_from_shelter = [bfs_distances(grid, s) for s in shelters]
    if len(robots) == 1:
        r0 = robots[0]
        return min(d[r0] for d in dist_from_shelter)

    rows, cols = len(grid), len(grid[0])
    shelter_set = set(shelters)
    start = tuple(sorted(robots))

    h0 = min_matching_cost(start, shelters, dist_from_shelter)
    pq: list[tuple[int, int, tuple[tuple[int, int], ...]]] = [(h0, 0, start)]
    best_g: dict[tuple[tuple[int, int], ...], int] = {start: 0}

    while pq:
        _, g, state = heappop(pq)
        if g > best_g.get(state, 10**18):
            continue
        if all(pos in shelter_set for pos in state):
            return g

        occupied = set(state)
        ng = g + 1
        for i, (r, c) in enumerate(state):
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and grid[nr][nc] != "#"
                    and (nr, nc) not in occupied
                ):
                    nxt_list = list(state)
                    nxt_list[i] = (nr, nc)
                    nxt = tuple(sorted(nxt_list))
                    if ng < best_g.get(nxt, 10**18):
                        best_g[nxt] = ng
                        h = min_matching_cost(nxt, shelters, dist_from_shelter)
                        heappush(pq, (ng + h, ng, nxt))

    raise ValueError("No valid path to shelters found")


def min_region_instructions(grid: list[str]) -> int:
    rows, cols = len(grid), len(grid[0])
    visited: set[tuple[int, int]] = set()
    total = 0

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "#" or (r, c) in visited:
                continue
            comp_robots: list[tuple[int, int]] = []
            comp_shelters: list[tuple[int, int]] = []
            q = deque([(r, c)])
            visited.add((r, c))
            while q:
                cr, cc = q.popleft()
                ch = grid[cr][cc]
                if ch == "@":
                    comp_robots.append((cr, cc))
                elif ch == "S":
                    comp_shelters.append((cr, cc))
                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if (
                        0 <= nr < rows
                        and 0 <= nc < cols
                        and grid[nr][nc] != "#"
                        and (nr, nc) not in visited
                    ):
                        visited.add((nr, nc))
                        q.append((nr, nc))
            if comp_robots:
                total += solve_component(grid, comp_robots, comp_shelters)

    return total


def extract_chambers(
    grid: list[str],
) -> list[tuple[int, int, int, list[list[int]], list[list[list[int]]], list[int]]]:
    """Extract each isolated robot chamber as an indexed transition automaton."""
    rows, cols = len(grid), len(grid[0])
    chambers = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch != "@":
                continue
            idx: dict[tuple[int, int], int] = {(r, c): 0}
            cells = [(r, c)]
            q = deque([(r, c)])
            shelters: list[int] = []
            while q:
                cr, cc = q.popleft()
                if grid[cr][cc] == "S":
                    shelters.append(idx[(cr, cc)])
                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if (
                        0 <= nr < rows
                        and 0 <= nc < cols
                        and grid[nr][nc] != "#"
                        and (nr, nc) not in idx
                    ):
                        idx[(nr, nc)] = len(cells)
                        cells.append((nr, nc))
                        q.append((nr, nc))

            if len(shelters) != 1:
                raise ValueError(f"Expected 1 shelter per chamber, found {len(shelters)}")
            n = len(cells)
            shelter = shelters[0]
            trans = [[0] * n for _ in range(4)]
            rev: list[list[list[int]]] = [[[] for _ in range(n)] for _ in range(4)]
            for u, (cr, cc) in enumerate(cells):
                for d, (dr, dc) in enumerate(DIRS):
                    v = idx.get((cr + dr, cc + dc), u)
                    trans[d][u] = v
                    rev[d][v].append(u)

            # Single-robot BFS distance to shelter
            dist1 = [-1] * n
            dist1[shelter] = 0
            dq = deque([shelter])
            while dq:
                u = dq.popleft()
                nd = dist1[u] + 1
                for d in range(4):
                    for p in rev[d][u]:
                        if dist1[p] == -1:
                            dist1[p] = nd
                            dq.append(p)

            chambers.append((n, 0, shelter, trans, rev, dist1))
    return chambers


def pairwise_broadcast_dist(
    c1: tuple[int, int, int, list[list[int]], list[list[list[int]]], list[int]],
    c2: tuple[int, int, int, list[list[int]], list[list[list[int]]], list[int]],
) -> list[int]:
    """Exact reverse BFS over a pair of chambers for an admissible PDB heuristic."""
    n1, _, s1, _, rev1, _ = c1
    n2, _, s2, _, rev2, _ = c2
    inf = 10**9
    dist = [inf] * (n1 * n2)
    goal = s1 * n2 + s2
    dist[goal] = 0
    q = deque([goal])
    while q:
        st = q.popleft()
        nd = dist[st] + 1
        u1, u2 = divmod(st, n2)
        for d in range(4):
            r1 = rev1[d][u1]
            if not r1:
                continue
            r2 = rev2[d][u2]
            if not r2:
                continue
            for p1 in r1:
                base = p1 * n2
                for p2 in r2:
                    pst = base + p2
                    if dist[pst] == inf:
                        dist[pst] = nd
                        q.append(pst)
    return dist


def min_broadcast_instructions(grid: list[str]) -> int:
    chambers = extract_chambers(grid)
    k = len(chambers)
    if k == 1:
        return chambers[0][5][chambers[0][1]]

    if k == 2:
        # Fast A* with single-robot max-distance heuristic for large 2-robot mazes
        n0, st0, sh0, tr0, _, d0 = chambers[0]
        n1, st1, sh1, tr1, _, d1 = chambers[1]
        start_id = st0 * n1 + st1
        goal_id = sh0 * n1 + sh1
        h0 = d0[st0] if d0[st0] >= d1[st1] else d1[st1]
        inf = 10**9
        best = [inf] * (n0 * n1)
        best[start_id] = 0
        pq: list[tuple[int, int, int]] = [(h0, 0, start_id)]
        while pq:
            _, g, sid = heappop(pq)
            if g > best[sid]:
                continue
            if sid == goal_id:
                return g
            u0, u1 = divmod(sid, n1)
            ng = g + 1
            for d in range(4):
                v0 = tr0[d][u0]
                v1 = tr1[d][u1]
                nid = v0 * n1 + v1
                if ng < best[nid]:
                    best[nid] = ng
                    hv = d0[v0] if d0[v0] >= d1[v1] else d1[v1]
                    heappush(pq, (ng + hv, ng, nid))
        raise ValueError("No broadcast sequence found")

    # k >= 3: precompute pairwise exact Pattern Databases and run A*
    pairs = [
        (i, j, chambers[j][0], pairwise_broadcast_dist(chambers[i], chambers[j]))
        for i in range(k)
        for j in range(i + 1, k)
    ]
    trans = [c[3] for c in chambers]
    start = tuple(c[1] for c in chambers)
    goal = tuple(c[2] for c in chambers)
    inf = 10**9

    def heuristic(state: tuple[int, ...]) -> int:
        m = 0
        for i, j, nj, dist in pairs:
            v = dist[state[i] * nj + state[j]]
            if v > m:
                m = v
        return m

    h0 = heuristic(start)
    pq2: list[tuple[int, int, tuple[int, ...]]] = [(h0, 0, start)]
    best_g: dict[tuple[int, ...], int] = {start: 0}

    while pq2:
        _, g, state = heappop(pq2)
        if g > best_g.get(state, inf):
            continue
        if state == goal:
            return g
        ng = g + 1
        for d in range(4):
            nxt = tuple(trans[i][d][state[i]] for i in range(k))
            if ng < best_g.get(nxt, inf):
                best_g[nxt] = ng
                hv = heuristic(nxt)
                if hv < inf:
                    heappush(pq2, (ng + hv, ng, nxt))

    raise ValueError("No broadcast sequence found")


def solve_one(regions: list[list[str]]) -> int:
    return prod(min_region_instructions(region) for region in regions)


def solve_two(regions: list[list[str]]) -> int:
    return prod(min_broadcast_instructions(region) for region in regions)


if __name__ == "__main__":
    data = read()
    print(f"Result 1: {solve_one(data)}")
    print(f"Result 2: {solve_two(data)}")
