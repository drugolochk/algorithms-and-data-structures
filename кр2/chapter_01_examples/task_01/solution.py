from dijkstra import Task, run_tasks


TASK = Task(
    title="Пример 1. Путь от v1 до v6",
    vertices=("v1", "v2", "v3", "v4", "v5", "v6"),
    edges=(
        ("v1", "v2", 2), ("v1", "v3", 5), ("v2", "v4", 3),
        ("v3", "v2", 1), ("v3", "v4", 1), ("v3", "v5", 1),
        ("v4", "v6", 5), ("v5", "v4", 1), ("v5", "v6", 2),
    ),
    source="v1",
    target="v6",
)


if __name__ == "__main__":
    run_tasks((TASK,))
