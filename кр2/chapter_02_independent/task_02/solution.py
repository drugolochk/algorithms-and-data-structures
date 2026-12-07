from dijkstra import Task, run_tasks


TASK = Task(
    title="Самостоятельное задание 2. Путь от вершины 1 до вершины 6",
    vertices=("1", "2", "3", "4", "5", "6"),
    edges=(
        ("1", "2", 3), ("1", "4", 7), ("1", "5", 8), ("2", "3", 1),
        ("2", "4", 4), ("3", "4", 2), ("3", "6", 3), ("4", "5", 3),
        ("4", "6", 4), ("5", "6", 9),
    ),
    source="1",
    target="6",
    directed=False,
)


if __name__ == "__main__":
    run_tasks((TASK,))
