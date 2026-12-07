from dijkstra import Task, run_tasks


TASK = Task(
    title="Самостоятельное задание 3. Доставка в торговый центр",
    vertices=("S", "A", "B", "C", "T"),
    edges=(
        ("S", "A", 5), ("S", "B", 10), ("A", "C", 3),
        ("A", "T", 12), ("B", "C", 2), ("C", "T", 4),
    ),
    source="S",
    target="T",
    unit="мин",
)


if __name__ == "__main__":
    run_tasks((TASK,))
