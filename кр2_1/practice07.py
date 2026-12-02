"""Практика 7. A* на графах и на клетчатой карте."""

from heapq import heappop, heappush
from math import hypot, inf


def weighted_graph(vertices, edges):
    graph = {v: [] for v in vertices}
    for u, v, weight in edges:
        graph[u].append((v, weight))
        graph[v].append((u, weight))
    return graph


def astar(graph, start, goal=None, h=lambda _: 0):
    """При равных f предпочитаем меньший g, затем имя вершины."""
    queue = [(h(start), 0, start)]
    dist, prev, expanded = {start: 0}, {}, []
    while queue:
        _, g, u = heappop(queue)
        if g != dist[u]:
            continue  # Устаревший элемент очереди.
        expanded.append(u)
        if u == goal:
            path = [u]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return path[::-1], g, expanded
        for v, weight in graph[u]:
            candidate = g + weight
            if candidate < dist.get(v, inf):
                dist[v], prev[v] = candidate, u
                heappush(queue, (candidate + h(v), candidate, v))
    return [], dist if goal is None else inf, expanded


def compare(graph, start, goal, heuristics):
    runs = []
    for name, h in heuristics:
        path, cost, order = astar(graph, start, goal, h)
        print(f"{name}: стоимость {cost}, извлечений {len(order)}")
        print("Путь:", " → ".join(map(str, path)))
        runs.append((path, cost, order))
    return runs


def task1():
    edges = [("A","B",3), ("A","C",5), ("B","E",7), ("B","D",4),
             ("C","D",2), ("C","F",6), ("D","E",3), ("D","G",8),
             ("E","H",5), ("F","G",4), ("G","H",2), ("G","T",7), ("H","T",6)]
    xy = dict(zip("ABCDEFGHT", [(0,0),(1,2),(1,-2),(2,0),(2,3),
                                 (2,-3),(3,-1),(3,3),(4,1)]))
    graph = weighted_graph(xy, edges)
    x, y = xy["T"]

    def manhattan(v):
        a, b = xy[v]
        return abs(a-x) + abs(b-y)

    _, true, _ = astar(graph, "T")
    print("Координаты:", xy)
    print("h:", {v: manhattan(v) for v in xy})
    print("d до T:", true)
    assert all(manhattan(v) <= true[v] for v in xy)
    a, d = compare(graph, "A", "T", [("A*", manhattan), ("Дейкстра", lambda _: 0)])
    assert a[:2] == d[:2]
    return xy, edges, a[0]


def task2():
    maze = ("S..#....", ".#.#.##.", ".#....#.", ".####.#.",
            "....#...", "###.###.", "........", ".#####.G")
    # Для вывода используем координаты строк и столбцов от 1 до 8.
    graph = {(r, c): [] for r in range(1, 9) for c in range(1, 9)
             if maze[r-1][c-1] != "#"}
    for r, c in graph:
        for dr, dc in ((1,0), (-1,0), (0,1), (0,-1)):
            v = (r+dr, c+dc)
            if v in graph:
                graph[r,c].append((v, 1))
    start, goal = (1,1), (8,8)
    heuristics = [
        ("A* Манхэттен", lambda v: abs(8-v[0]) + abs(8-v[1])),
        ("A* Евклид", lambda v: hypot(8-v[0], 8-v[1])),
        ("Дейкстра", lambda _: 0),
    ]
    print("Лабиринт:")
    print("\n".join(maze))
    runs = []
    for name, h in heuristics:
        route, cost, order = astar(graph, start, goal, h)
        print(f"{name}: длина {cost}, извлечений {len(order)}")
        runs.append((route, cost, order))
    for (name, _), (route, _, _) in zip(heuristics, runs):
        print(name)
        for i in range(0, len(route), 7):
            print("  " + " → ".join(map(str, route[i:i+7])))
    print("Пути двух эвристик совпали:", runs[0][0] == runs[1][0])
    assert len({cost for _, cost, _ in runs}) == 1
    return maze, runs


def task3():
    h = dict(zip("ABCDEFGHT", [8,7,6,5,4,3,3,2,0]))
    edges = [("A","B",2), ("A","C",4), ("B","D",5), ("C","D",7),
             ("C","E",7), ("D","F",3), ("E","F",2), ("E","G",6),
             ("F","H",4), ("G","H",3), ("H","T",5)]
    graph = weighted_graph(h, edges)
    _, true, _ = astar(graph, "T")
    print("Вершина", "  ".join(h))
    print("h        " + " ".join(f"{h[v]:2}" for v in h))
    print("d до T   " + " ".join(f"{true[v]:2}" for v in h))
    print("Переоценки:", [v for v in h if h[v] > true[v]] or "нет")
    print("Несогласованные дуги:", [(u,v) for u in graph for v,w in graph[u]
                                       if h[u] > w + h[v]] or "нет")
    a, d = compare(graph, "A", "T", [("A*", h.__getitem__), ("h=0", lambda _: 0)])
    for name, run in (("A*", a), ("h=0", d)):
        print(name, "порядок:", " → ".join(run[2]))
    assert a[1] == d[1]
