from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path


def read() -> dict[int, set[int]]:
    graph: dict[int, set[int]] = defaultdict(set)
    for line in Path(__file__).with_name("input.txt").read_text().strip().splitlines():
        left, right = line.split("-")
        u = int(left)
        for v in map(int, right.split(",")):
            graph[u].add(v)
            graph[v].add(u)
    return graph


def bfs_distances(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist


def solve_one(graph: dict[int, set[int]]) -> int:
    min_deg = min(len(nbrs) for nbrs in graph.values())
    corners = [node for node, nbrs in graph.items() if len(nbrs) == min_deg]
    corner_dists = [bfs_distances(graph, c) for c in corners]

    for node in graph:
        if len({d[node] for d in corner_dists}) == 1:
            return node

    raise ValueError("No unique middle light found")


def unfold_grid(graph: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    corners = [node for node, nbrs in graph.items() if len(nbrs) == 2]
    start = corners[0]
    right, _ = graph[start]

    row = [start, right]
    while len(graph[row[-1]]) != 2:
        prev, cur = row[-2], row[-1]
        nxt = next(n for n in graph[cur] if n != prev and len(graph[n]) < 4)
        row.append(nxt)

    grid = [row]
    placed = set(row)
    while True:
        next_row = [
            below[0]
            for above in grid[-1]
            if (below := [n for n in graph[above] if n not in placed])
        ]
        if len(next_row) != len(row):
            break
        grid.append(next_row)
        placed.update(next_row)

    return {node: (r, c) for r, line in enumerate(grid) for c, node in enumerate(line)}


def solve_two(
    graph: dict[int, set[int]],
    anchors: dict[int, tuple[int, int]] | None = None,
    target_id: int = 2026,
) -> tuple[int, int]:
    if anchors is None:
        anchors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}

    coords = unfold_grid(graph)
    (id1, (x1, y1)), (id2, (x2, y2)), (id3, (x3, y3)) = anchors.items()

    r1, c1 = coords[id1]
    r2, c2 = coords[id2]
    r3, c3 = coords[id3]

    dr2, dc2 = r2 - r1, c2 - c1
    dr3, dc3 = r3 - r1, c3 - c1
    dx2, dy2 = x2 - x1, y2 - y1
    dx3, dy3 = x3 - x1, y3 - y1

    det = dr2 * dc3 - dr3 * dc2
    ux = Fraction(dx2 * dc3 - dx3 * dc2, det)
    uy = Fraction(dy2 * dc3 - dy3 * dc2, det)
    vx = Fraction(dr2 * dx3 - dr3 * dx2, det)
    vy = Fraction(dr2 * dy3 - dr3 * dy2, det)

    rt, ct = coords[target_id]
    dr, dc = rt - r1, ct - c1
    x = x1 + dr * ux + dc * vx
    y = y1 + dr * uy + dc * vy
    return int(x), int(y)


if __name__ == "__main__":
    data = read()
    print(f"Result 1: {solve_one(data)}")
    print(f"Result 1: {solve_two(data)}")
