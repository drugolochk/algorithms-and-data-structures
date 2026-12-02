"""Практика 6. Пути с отрицательными весами и валютный арбитраж."""

from math import inf, log, prod


def bellman_ford(vertices, edges, source=None):
    """Без источника начальные нули имитируют рёбра из суперисточника."""
    dist = {v: 0 if source is None or v == source else inf for v in vertices}
    prev = {}
    for _ in vertices:
        changed = None
        for u, v, weight in edges:
            candidate = dist[u] + weight
            if candidate < dist[v] - 1e-12:
                dist[v], prev[v], changed = candidate, u, v
        if changed is None:
            return dist, prev, []
    # После |V| переходов по предшественникам вершина лежит на цикле.
    for _ in vertices:
        changed = prev[changed]
    cycle = [changed]
    current = prev[changed]
    while current != changed:
        cycle.append(current)
        current = prev[current]
    return dist, prev, [changed, *reversed(cycle)]


def path_to(prev, target):
    path = [target]
    while path[-1] in prev:
        path.append(prev[path[-1]])
    return path[::-1]


def floyd_warshall(vertices, edges):
    adjacency = {u: {v: 0 if u == v else inf for v in vertices} for u in vertices}
    for u, v, weight in edges:
        adjacency[u][v] = min(adjacency[u][v], weight)
    dist = {u: row.copy() for u, row in adjacency.items()}
    for k in vertices:
        for u in vertices:
            for v in vertices:
                dist[u][v] = min(dist[u][v], dist[u][k] + dist[k][v])
    return adjacency, dist


def matrix(data):
    print("      " + "".join(f"{v:>5}" for v in data))
    for u, row in data.items():
        print(f"{u:>5} " + "".join(f"{v:>5}" for v in row.values()).replace("inf", "  ∞"))


def task1():
    vertices = "SABCDT"
    edges = [("S","A",4), ("S","B",3), ("A","B",-2), ("A","C",7),
             ("B","C",5), ("B","D",8), ("C","D",-1), ("C","T",6), ("D","T",3)]
    dist, prev, cycle = bellman_ford(vertices, edges, "S")
    print("Расстояния от S:", dist)
    print("Путь:", " → ".join(path_to(prev, "T")), "вес =", dist["T"])
    print("Отрицательный цикл:", cycle or "нет")
    assert list(dist.values()) == [0, 4, 2, 7, 6, 9] and not cycle


def task2(unknown=3, negative_arc=("2", "4")):
    vertices = "12345"
    u, v = negative_arc
    edges = [("1","2",5), ("1","3",10), ("2","3",3), ("3","4",2),
             ("3","5",7), ("4","5",4), ("5","1",12), (u,v,-2), (v,u,unknown)]
    adjacency, dist = floyd_warshall(vertices, edges)
    print(f"Приняты дуги {u}→{v} = −2, {v}→{u} = {unknown}")
    print("Матрица смежности:")
    matrix(adjacency)
    marked = [v for v in vertices if dist[v][v] < 0]
    if marked:
        _, _, cycle = bellman_ford(vertices, edges)
        print("Отрицательная диагональ:", ", ".join(marked))
        print("Отрицательный цикл:", " → ".join(cycle))
    else:
        print("Матрица кратчайших расстояний:")
        matrix(dist)
        print("Отрицательных циклов нет.")
    assert bool(marked) == (unknown < 2)


def task3():
    rates = {("USD","EUR"): .85, ("EUR","GBP"): 1.15, ("GBP","USD"): 1.05,
             ("USD","JPY"): 145, ("JPY","GBP"): .0075}
    weights = [(u, v, -log(r)) for (u, v), r in rates.items()]
    _, _, cycle = bellman_ford(("USD","EUR","GBP","JPY"), weights)
    # Граф содержит два простых цикла. Сравниваем их при одном обходе.
    cycles = [["USD","EUR","GBP","USD"], ["USD","JPY","GBP","USD"]]
    print("Беллман–Форд:", " → ".join(cycle))
    for route in cycles:
        factor = prod(rates[edge] for edge in zip(route, route[1:]))
        capital = 1000 * factor
        print(f"{' → '.join(route)}: ×{factor:.6f}")
        print(f"  Итог {capital:.2f} USD, чистая прибыль {capital-1000:.2f} USD")
    assert cycle and prod(rates[e] for e in zip(cycle, cycle[1:])) > 1
