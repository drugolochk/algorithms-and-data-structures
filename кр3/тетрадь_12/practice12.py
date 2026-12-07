import argparse
from math import inf


def minimax(tree, maximizing=True):
    if isinstance(tree, int):
        return tree, 1, ()
    children = [minimax(child, not maximizing) for child in tree]
    select = max if maximizing else min
    index = select(range(len(children)), key=lambda i: children[i][0])
    value, _, path = children[index]
    return value, sum(child[1] for child in children), (index + 1,) + path


def leaf_count(tree):
    if isinstance(tree, int):
        return 1
    return sum(map(leaf_count, tree))


def alphabeta(tree, alpha=-inf, beta=inf, maximizing=True, path=()):
    if isinstance(tree, int):
        return tree, 1, 0
    value = -inf if maximizing else inf
    visited = skipped = 0
    for index, child in enumerate(tree, 1):
        child_path = path + (index,)
        score, seen, cut = alphabeta(child, alpha, beta, not maximizing, child_path)
        visited += seen
        skipped += cut
        if maximizing:
            value = max(value, score)
            alpha = max(alpha, value)
        else:
            value = min(value, score)
            beta = min(beta, value)
        label = ".".join(map(str, child_path))
        print(f"{label}: оценка {score}, α = {alpha}, β = {beta}")
        remaining = tree[index:]
        if alpha >= beta and remaining:
            count = sum(map(leaf_count, remaining))
            print(f"  Отсечение: {remaining}, листьев пропущено: {count}")
            skipped += count
            break
    return value, visited, skipped


def task_1():
    tree = ((5, 7, 2), (9, 4, 6), (3, 8, 1))
    for number, branch in enumerate(tree, 1):
        print(f"MIN {number}: min{branch} = {minimax(branch, False)[0]}")
    value, visited, path = minimax(tree)
    print(f"MAX: max(2, 4, 1) = {value}")
    print(f"Выбор MAX: ветвь {path[0]}, затем ответ MIN: лист {path[1]}")
    print(f"Просмотрено листьев: {visited}")


def task_2():
    tree = ((4, 8, 6), (2, 9, 5), (7, 3, 8))
    print(f"Листья слева направо: {tree}")
    print("В корне: α = -inf, β = inf")
    value, visited, skipped = alphabeta(tree)
    plain_value, plain_visited, _ = minimax(tree)
    assert value == plain_value and visited + skipped == plain_visited
    print(f"Минимакс: значение {plain_value}, просмотрено {plain_visited}")
    print(f"α-β: значение {value}, просмотрено {visited}, пропущено {skipped}")


def task_3():
    tree = ((1, 0, 0), (-1, 1), (0, -1), (0, 1))
    choices = [minimax(branch, False)[0] for branch in tree]
    print(f"Листья: {tree}")
    print(f"Оценки ходов X: {choices}")
    value, _, path = minimax(tree)
    optimal = [number for number, score in enumerate(choices, 1) if score == value]
    print(f"Все оптимальные ходы X: {optimal}")
    for number in optimal:
        for reply, score in enumerate(tree[number - 1], 1):
            if score == value:
                print(f"Оптимальная последовательность: X{number} -> O{reply} -> {score}")
    assert value == 0
    print(f"Выбранный путь: X{path[0]} -> O{path[1]}. Корень = {value} (ничья)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Практическая работа № 12")
    parser.add_argument("task", type=int, nargs="?", choices=(1, 2, 3),
                        help="номер задания, по умолчанию запускаются все задания")
    selected = parser.parse_args().task
    tasks = (task_1, task_2, task_3)
    if selected is None:
        for number, run in enumerate(tasks, 1):
            print(f"\nЗадание {number}")
            run()
    else:
        tasks[selected - 1]()
