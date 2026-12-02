"""Практика 9. Эйлеровы маршруты, китайский почтальон и цикл Гамильтона."""

from collections import Counter
from itertools import combinations

from practice07 import astar, weighted_graph


def edge_key(u, v):
    return tuple(sorted((u, v)))


def adjacency(vertices, edges):
    graph = {v: [] for v in vertices}
    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)
    return graph


def reachable(graph, start):
    seen, pending = {start}, [start]
    while pending:
        for v in graph[pending.pop()]:
            if v not in seen:
                seen.add(v)
                pending.append(v)
    return seen


def fleury(vertices, edges):
    graph = adjacency(vertices, edges)
    active = [v for v in graph if graph[v]]
    odd = [v for v in graph if len(graph[v]) % 2]
    if not active:
        return list(vertices[:1])
    start = odd[0] if odd else active[0]
    if len(odd) not in (0, 2) or not set(active) <= reachable(graph, start):
        return []
    route = [start]
    for _ in edges:
        u = route[-1]
        for v in sorted(graph[u]):
            only_edge = len(graph[u]) == 1
            graph[u].remove(v)
            graph[v].remove(u)
            if only_edge or v in reachable(graph, u):
                break
            graph[u].append(v)
            graph[v].append(u)
        else:
            raise AssertionError("Не найдено допустимое ребро")
        route.append(v)
    assert Counter(map(lambda e: edge_key(*e), zip(route, route[1:]))) == Counter(
        edge_key(u, v) for u, v in edges)
    return route


def pairings(vertices):
    """Фиксируем первую вершину, перебираем её партнёров."""
    if not vertices:
        yield []
        return
    for i, v in enumerate(vertices[1:], 1):
        for rest in pairings(vertices[1:i] + vertices[i+1:]):
            yield [(vertices[0], v), *rest]


def hamilton(graph, start):
    def search(path, remaining):
        if not remaining:
            return path + [start] if start in graph[path[-1]] else []
        for v in sorted(remaining.intersection(graph[path[-1]])):
            result = search(path + [v], remaining - {v})
            if result:
                return result
        return []
    return search([start], set(graph) - {start})


def task1():
    vertices = "ABCDEFG"
    edges = [tuple(e) for e in "AB AC AD BC BE CD CE CF DF EF EG FG".split()]
    graph = adjacency(vertices, edges)
    degree = {v: len(row) for v,row in graph.items()}
    odd = [v for v in vertices if degree[v] % 2]
    print("Степени:", degree)
    print("Граф связен:", reachable(graph, "A") == set(vertices))
    print("Нечётные вершины:", ", ".join(odd))
    route = fleury(vertices, edges)
    print("Маршрут Флёри:", " → ".join(route) if route else "не существует")
    assert len(odd) == 4 and not route


def task2():
    vertices = "ABCDEFG"
    edges = [("A","B",6), ("A","C",3), ("A","D",8), ("B","D",5), ("B","E",4),
             ("C","D",2), ("C","F",7), ("D","E",3), ("D","F",6),
             ("E","F",4), ("E","G",5), ("F","G",2)]
    graph = weighted_graph(vertices, edges)
    odd = [v for v in graph if len(graph[v]) % 2]
    print("Нечётные вершины:", ", ".join(odd))
    paths = {}
    for u, v in combinations(odd, 2):
        paths[u,v], cost, _ = astar(graph, u, v)
        print(f"d({u},{v}) = {cost}, путь {' → '.join(paths[u,v])}")

    weights = {edge_key(u,v): w for u,v,w in edges}

    def duplicates(pairs):
        return [edge_key(a,b) for pair in pairs
                for a,b in zip(paths[pair], paths[pair][1:])]

    def extra_cost(pairs):
        return sum(weights[e] for e in duplicates(pairs))

    options = list(pairings(odd))
    for pairs in options:
        print("Пары", ", ".join(f"{u}–{v}" for u,v in pairs), "=", extra_cost(pairs))
    best = min(options, key=extra_cost)
    repeated = duplicates(best)
    print("Повторные рёбра:", ", ".join("–".join(e) for e in repeated))
    route = fleury(vertices, list(weights) + repeated)
    total = sum(weights.values()) + extra_cost(best)
    print("Цикл:", " → ".join(route))
    print(f"Длина = {sum(weights.values())} + {extra_cost(best)} = {total}")
    assert route[0] == route[-1]
    assert sum(weights[edge_key(u,v)] for u,v in zip(route,route[1:])) == total


def task3():
    vertices = "ABCDEF"
    edges = [tuple(e) for e in "AB AC AF BC BD CD CE DE DF EF".split()]
    graph = adjacency(vertices, edges)
    degree = {v: len(row) for v,row in graph.items()}
    route = hamilton(graph, "A")
    threshold = len(vertices) / 2
    print("Степени:", degree)
    print("Условие Дирака:", all(d >= threshold for d in degree.values()))
    print("Гамильтонов цикл:", " → ".join(route) if route else "не найден")
    print("Для n = 6 имеется до 5! / 2 = 60 порядков без учёта разворота.")
    assert route[0] == route[-1] and sorted(route[:-1]) == list(vertices)
    assert all(v in graph[u] for u,v in zip(route, route[1:]))
