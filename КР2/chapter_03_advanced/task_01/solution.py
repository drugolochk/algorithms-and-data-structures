from dijkstra import Task, run_tasks


TASK = Task(
    title="Задание повышенной трудности 1. Маршруты от склада S",
    vertices=("S", "A", "B", "C", "D", "E", "F", "G"),
    edges=(
        ("S", "A", 10), ("S", "B", 15), ("A", "C", 12), ("A", "D", 15),
        ("B", "E", 10), ("C", "F", 5), ("D", "F", 10), ("D", "G", 20),
        ("E", "G", 5), ("F", "G", 10),
    ),
    source="S",
    unit="мин",
)


if __name__ == "__main__":
    run_tasks((TASK,))
