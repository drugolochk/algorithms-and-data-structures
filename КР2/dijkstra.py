"""Алгоритм Дейкстры и вывод результатов для заданий тетради № 2."""

from dataclasses import dataclass
from heapq import heappop, heappush
from math import inf


@dataclass(frozen=True)
class Task:
    title: str
    vertices: tuple[str, ...]
    edges: tuple[tuple[str, str, int], ...]
    source: str
    target: str | None = None
    directed: bool = True
    unit: str = ""

    def arcs(self):
        for start, end, weight in self.edges:
            yield start, end, weight
            if not self.directed:
                yield end, start, weight


@dataclass(frozen=True)
class Step:
    vertex: str
    updates: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class Result:
    distances: dict[str, int | float]
    previous: dict[str, str]
    steps: tuple[Step, ...]

    def path_to(self, target):
        if self.distances[target] == inf:
            return ()
        path = [target]
        while path[-1] in self.previous:
            path.append(self.previous[path[-1]])
        return tuple(reversed(path))


def dijkstra(task):
    neighbors = {vertex: [] for vertex in task.vertices}
    if task.source not in neighbors or (
        task.target is not None and task.target not in neighbors
    ):
        raise ValueError("Начальная и конечная вершины должны принадлежать графу")
    for start, end, weight in task.arcs():
        if start not in neighbors or end not in neighbors:
            raise ValueError("Концы ребра должны принадлежать графу")
        if weight < 0:
            raise ValueError("Алгоритм Дейкстры требует неотрицательных весов")
        neighbors[start].append((end, weight))

    distances = dict.fromkeys(task.vertices, inf)
    distances[task.source] = 0
    previous = {}
    steps = []
    queue = [(0, task.source)]
    while queue:
        distance, vertex = heappop(queue)
        if distance != distances[vertex]:
            continue
        updates = []
        for neighbor, weight in neighbors[vertex]:
            candidate = distance + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                previous[neighbor] = vertex
                updates.append((neighbor, candidate))
                heappush(queue, (candidate, neighbor))
        steps.append(Step(vertex, tuple(updates)))
    return Result(distances, previous, tuple(steps))


def shortest_paths(task, result, target):
    """Перечислить все простые кратчайшие пути до заданной вершины."""
    distances = result.distances
    if distances[target] == inf:
        return

    predecessors = {vertex: [] for vertex in task.vertices}
    for start, end, weight in task.arcs():
        if distances[start] != inf and distances[start] + weight == distances[end]:
            if start not in predecessors[end]:
                predecessors[end].append(start)

    def walk(backwards):
        vertex = backwards[-1]
        if vertex == task.source:
            yield tuple(reversed(backwards))
            return
        for parent in predecessors[vertex]:
            if parent not in backwards:
                yield from walk((*backwards, parent))

    yield from walk((target,))


def trace_rows(task, result):
    labels = dict.fromkeys(task.vertices, inf)
    labels[task.source] = 0
    settled = set()
    yield ("0", "—", *(str_label(labels[v]) for v in task.vertices))
    for number, step in enumerate(result.steps, 1):
        settled.add(step.vertex)
        labels.update(step.updates)
        values = (str_label(labels[v]) + ("*" if v in settled else "")
                  for v in task.vertices)
        yield (str(number), step.vertex, *values)


def str_label(value):
    return "∞" if value == inf else str(value)


def format_path(task, path):
    separator = " → " if task.directed else " — "
    return separator.join(path) if path else "нет пути"


def run_tasks(tasks):
    for task in tasks:
        result = dijkstra(task)
        print(task.title)
        rows = [("Шаг", "Вершина", *task.vertices), *trace_rows(task, result)]
        widths = [max(map(len, column)) for column in zip(*rows)]
        for row in rows:
            print("  ".join(value.rjust(width) for value, width in zip(row, widths)))
        targets = (task.target,) if task.target is not None else task.vertices
        for target in targets:
            if task.target is None:
                paths = (result.path_to(target),)
            else:
                paths = tuple(shortest_paths(task, result, target)) or ((),)
            distance = str_label(result.distances[target])
            unit = f" {task.unit}" if task.unit and distance != "∞" else ""
            for path in paths:
                print(f"  {target}: {format_path(task, path)} = {distance}{unit}")
        print()
