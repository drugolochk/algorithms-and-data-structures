"""Практика 8. Минимальные остовные деревья и сертификаты по разрезам."""

from collections import Counter
from heapq import heappop, heappush


def kruskal(vertices, edges):
    parent = {v: v for v in vertices}
    rank = dict.fromkeys(vertices, 0)

    def root(v):
        if parent[v] != v:
            parent[v] = root(parent[v])
        return parent[v]

    tree = []
    for u, v, weight in sorted(edges, key=lambda e: (e[2], e[:2])):
        a, b = root(u), root(v)
        if a == b:
            continue
        if rank[a] < rank[b]:
            a, b = b, a
        parent[b] = a
        rank[a] += rank[a] == rank[b]
        tree.append((u, v, weight))
    assert len(tree) == len(vertices) - 1
    return tree


def prim(vertices, edges, start):
    incident = {v: [] for v in vertices}
    for u, v, w in edges:
        incident[u].append((w, u, v))
        incident[v].append((w, v, u))
    seen, queue, tree = set(), [], []

    def visit(u):
        seen.add(u)
        for edge in incident[u]:
            if edge[2] not in seen:
                heappush(queue, edge)

    visit(start)
    while queue and len(seen) < len(vertices):
        w, u, v = heappop(queue)
        if v not in seen:
            tree.append((*sorted((u,v)), w))
            visit(v)
    assert len(tree) == len(vertices) - 1
    return tree


def cut(vertices, edges, tree, removed):
    """Фундаментальный разрез после удаления одного ребра дерева."""
    left = {removed[0]}
    for _ in vertices:
        for edge in tree:
            u, v, _ = edge
            if edge != removed and (u in left or v in left):
                left.update((u,v))
    crossing = [e for e in edges if (e[0] in left) != (e[1] in left)]
    return sorted(left), sorted(set(vertices)-left), min(w for _,_,w in crossing)


def weight(edges):
    return sum(w for _,_,w in edges)


def display(name, tree):
    print(f"{name}, сумма = {weight(tree)}")
    labels = [f"{u}–{v} ({w})" for u,v,w in tree]
    for i in range(0, len(labels), 3):
        print("  " + ", ".join(labels[i:i+3]))


def report_cut(vertices, edges, tree, edge):
    a, b, minimum = cut(vertices, edges, tree, edge)
    print(f"{edge[0]}–{edge[1]} ({edge[2]}): "
          f"{{{','.join(a)}}} / {{{','.join(b)}}}, min = {minimum}")
    assert edge[2] == minimum


def sensitivity(vertices, known, hidden):
    tree = kruskal(vertices, known)
    old = weight(tree)
    # Ищем наибольшее ребро на пути между концами неизвестного ребра.
    u, v, _ = hidden
    bottleneck = max(e[2] for e in tree
                     if (u in cut(vertices, known, tree, e)[0])
                     != (v in cut(vertices, known, tree, e)[0]))
    print(f"Для веса x ребра {u}–{v}: минимум = {old} + min(0, x − {bottleneck})")


def task1(hidden=5):
    vertices = "ABCDEFGH"
    known = [("A","B",6), ("A","C",4), ("A","D",8), ("B","C",2), ("B","E",7),
             ("B","F",5), ("C","D",3), ("D","F",5), ("D","G",6), ("E","F",4),
             ("E","H",3), ("F","G",2), ("F","H",8), ("G","H",5)]
    extra = ("D","E",hidden)
    edges = [*known, extra]
    tree, other = kruskal(vertices, edges), prim(vertices, edges, "A")
    print(f"Условный вес D–E: {hidden}")
    display("Краскал", tree)
    display("Прим", other)
    assert weight(tree) == weight(other)
    report_cut(vertices, edges, tree, tree[0])
    sensitivity(vertices, known, extra)


def task2():
    edges = [
        ("СПб","Москва",650), ("СПб","Н. Новгород",1200),
        ("Москва","Н. Новгород",400), ("Москва","Казань",800),
        ("Москва","Ростов",1100), ("Н. Новгород","Казань",400),
        ("Казань","Уфа",500), ("Казань","Самара",450), ("Самара","Уфа",450),
        ("Уфа","Екатеринбург",550), ("Екатеринбург","Тюмень",350),
        ("Ростов","Самара",900), ("Ростов","Волгоград",400),
        ("Волгоград","Самара",850), ("Краснодар","Ростов",250),
    ]
    vertices = sorted({v for u,w,_ in edges for v in (u,w)})
    tree = kruskal(vertices, edges)
    display("Сеть до добавления дороги", tree)
    degree = Counter(v for u,w,_ in tree for v in (u,w))
    highest = max(degree.values())
    print("Центры:", ", ".join(v for v in sorted(degree) if degree[v] == highest),
          "степень", highest)
    new = ("Москва","Казань",500)
    other = kruskal(vertices, [*edges, new])
    print("Изменения:", sorted(set(other)-set(tree)), sorted(set(tree)-set(other)))
    print("Длина после добавления дороги:", weight(other), "км")
    print("Путь Москва → Н. Новгород → Казань: оба ребра по 400 км.")
    assert tree == other


def task3(hidden=2):
    vertices = "12345678"
    known = [("1","2",7), ("1","3",4), ("1","4",9), ("2","3",6), ("2","5",3),
             ("3","4",5), ("3","5",2), ("4","6",7), ("4","7",5), ("5","6",4),
             ("5","8",6), ("6","7",3), ("6","8",5), ("7","8",2)]
    extra = ("2","6",hidden)
    edges = [*known, extra]
    tree, other = kruskal(vertices, edges), prim(vertices, edges, "1")
    print(f"Условный вес 2–6: {hidden}")
    display("Краскал", tree)
    display("Прим", other)
    assert weight(tree) == weight(other)
    for edge in tree:
        report_cut(vertices, edges, tree, edge)
    sensitivity(vertices, known, extra)
    print("Размеры: E = 15, V = 8. Краскал: E log₂ E ≈ 58,6.")
    print("Прим: E log₂ V = 45. Это оценка, а не замер времени.")
