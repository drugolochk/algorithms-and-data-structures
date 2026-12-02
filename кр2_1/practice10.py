"""Практика 10. Раскраска, клики и расписание."""

from itertools import combinations
from practice09 import adjacency


def colors_used(graph, colors, v):
    return {colors[u] for u in graph[v] if u in colors}


def greedy(graph):
    colors = {}
    for v in graph:
        used = colors_used(graph, colors, v)
        colors[v] = next(c for c in range(1, len(graph)+1) if c not in used)
    return colors


def welsh_powell(graph):
    remaining = sorted(graph, key=lambda v: (-len(graph[v]), v))
    colors, color = {}, 0
    while remaining:
        group = set()
        color += 1
        for v in remaining:
            if group.isdisjoint(graph[v]):
                colors[v] = color
                group.add(v)
        remaining = [v for v in remaining if v not in group]
    return colors


def maximal_cliques(graph):
    neighbors = {v: set(row) for v,row in graph.items()}

    def visit(r, p, x):
        if not p and not x:
            yield tuple(sorted(r))
            return
        pivot = min(p | x, key=lambda v: (-len(p & neighbors[v]), v))
        for v in sorted(p - neighbors[pivot]):
            yield from visit(r | {v}, p & neighbors[v], x & neighbors[v])
            p.remove(v)
            x.add(v)

    return sorted(visit(set(), set(graph), set()))


def minimum_coloring(graph):
    lower = max(map(len, maximal_cliques(graph)))
    upper = max(welsh_powell(graph).values())
    order = sorted(graph, key=lambda v: (-len(graph[v]), v))
    colors = {}

    def search(i, limit):
        if i == len(order):
            return True
        v = order[i]
        used = colors_used(graph, colors, v)
        for c in range(1, limit+1):
            if c in used:
                continue
            colors[v] = c
            if search(i+1, limit):
                return True
            del colors[v]
        return False

    for k in range(lower, upper+1):
        if search(0, k):
            return colors


def show_colors(name, graph, colors):
    assert set(graph) == set(colors)
    assert all(colors[u] != colors[v] for u in graph for v in graph[u])
    print(f"{name}, цветов = {max(colors.values())}")
    print("  " + ", ".join(f"{v}={colors[v]}" for v in sorted(colors)))


def task1():
    edges = [tuple(e) for e in "AB AC AD AE BC BF CD CF CG DE DG EH FG FH GH".split()]
    graph = adjacency("ABCDEFGH", edges)
    show_colors("Жадный", graph, greedy(graph))
    show_colors("Вельш–Пауэлл", graph, welsh_powell(graph))
    optimal = minimum_coloring(graph)
    show_colors("Точный перебор", graph, optimal)
    print("Наибольшая клика:", " ".join(max(maximal_cliques(graph), key=len)))
    return graph, optimal


def task2():
    edges = [tuple(e) for e in "AB AC AD BC BD CD CE DF EF EG FG FH GH".split()]
    graph = adjacency("ABCDEFGH", edges)
    complement = [(u,v) for u,v in combinations(graph,2) if v not in graph[u]]
    groups = maximal_cliques(graph)
    print("Максимальные клики:", "  ".join("".join(c) for c in groups))
    print("Рёбра дополнения:", " ".join(u+v for u,v in complement))
    independent = maximal_cliques(adjacency(graph, complement))
    print("Независимые множества:", "  ".join("".join(c) for c in independent))
    biggest = max(groups, key=len)
    print("Наибольшая клика:", "".join(biggest), "⇒ χ ≥", len(biggest))
    for group in independent:
        assert all(v not in graph[u] for u,v in combinations(group,2))


def task3():
    lessons = ("M1","M2","M3","P1","P2","P3")
    edges = [("M1","M2"), ("M1","M3"), ("M1","P1"), ("M2","M3"),
             ("M2","P2"), ("M3","P1"), ("M3","P2"), ("M3","P3"),
             ("P1","P2"), ("P1","P3"), ("P2","P3")]
    graph = adjacency(lessons, edges)
    colors = welsh_powell(graph)
    optimal = minimum_coloring(graph)
    show_colors("Расписание", graph, colors)
    assert max(colors.values()) == max(optimal.values())
    for slot in range(1, max(colors.values())+1):
        print(f"Слот {slot}:", ", ".join(v for v in lessons if colors[v] == slot))
    print("Клика, задающая нижнюю границу:",
          ", ".join(max(maximal_cliques(graph), key=len)))
    print("Все занятия распределены, конфликтов внутри слотов нет.")
    return graph, colors
