from dijkstra import Task, run_tasks


TASK = Task(
    title="Пример 2. Расстояния от вершины 1",
    vertices=("1", "2", "3", "4", "5", "6"),
    edges=(
        ("1", "2", 7), ("1", "3", 9), ("1", "6", 14),
        ("2", "3", 10), ("2", "4", 15), ("3", "4", 11),
        ("3", "6", 2), ("4", "5", 6), ("5", "6", 9),
    ),
    source="1",
    directed=False,
)


if __name__ == "__main__":
    run_tasks((TASK,))
