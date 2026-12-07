import argparse
from fractions import Fraction
from itertools import combinations, product


def profiles(matrix):
    return product(range(len(matrix)), range(len(matrix[0])))


def pure_responses(matrix, row, col):
    first, second = matrix[row][col]
    return (
        first == max(candidate[col][0] for candidate in matrix),
        second == max(payoff[1] for payoff in matrix[row]),
    )


def find_pure_ne(matrix):
    return [cell for cell in profiles(matrix) if all(pure_responses(matrix, *cell))]


def payoffs(matrix, player):
    if player == 0:
        return [tuple(cell[0] for cell in row) for row in matrix]
    return [tuple(cell[1] for cell in col) for col in zip(*matrix)]


def dominance(matrix, player):
    values = payoffs(matrix, player)
    return [
        (i, j) for i, a in enumerate(values) for j, b in enumerate(values)
        if all(x > y for x, y in zip(a, b))
    ]


def indifference(a, b, c, d):
    denominator = a - b - c + d
    if denominator:
        return Fraction(d - b, denominator)
    return None


def find_mixed_ne_2x2(matrix):
    a, b = matrix[0]
    c, d = matrix[1]
    p = indifference(a[1], c[1], b[1], d[1])
    q = indifference(a[0], b[0], c[0], d[0])
    if p is not None and q is not None and 0 < p < 1 and 0 < q < 1:
        return p, q
    return None


def restricted(matrix, rows, cols):
    return tuple(tuple(matrix[i][j] for j in cols) for i in rows)


def solve_linear(equations):
    rows = [list(map(Fraction, equation)) for equation in equations]
    for col in range(len(rows)):
        pivot = next((i for i in range(col, len(rows)) if rows[i][col]), None)
        if pivot is None:
            return None
        rows[col], rows[pivot] = rows[pivot], rows[col]
        scale = rows[col][col]
        rows[col] = [entry / scale for entry in rows[col]]
        for i, row in enumerate(rows):
            if i != col:
                rows[i] = [a - row[col] * b for a, b in zip(row, rows[col])]
    return tuple(row[-1] for row in rows)


def equalizing_mix(values):
    return solve_linear([
        (*(x - y for x, y in zip(row, values[0])), 0) for row in values[1:]
    ] + [(1,) * len(values[0]) + (1,)])


def expected(values, support, weights):
    return tuple(sum(row[i] * weight for i, weight in zip(support, weights))
                 for row in values)


def format_values(values):
    return "(" + ", ".join(map(str, values)) + ")"


def show_cells(matrix, rows, cols):
    for i, j in profiles(matrix):
        a, b = pure_responses(matrix, i, j)
        print(f"{rows[i]}/{cols[j]} {matrix[i][j]}: лучшие ответы A={a}, B={b}")


def task_1():
    matrix = (((4, 3), (1, 4)), ((3, 1), (2, 2)))
    show_cells(matrix, ("A1", "A2"), ("B1", "B2"))
    print(f"Чистые равновесия: {[(i+1, j+1) for i, j in find_pure_ne(matrix)]}")
    print("У A нет доминирующей стратегии; B2 строго доминирует B1.")
    print("После удаления B1:", restricted(matrix, (0, 1), (1,)))
    a, b = matrix[0]
    c, d = matrix[1]
    p = indifference(a[1], c[1], b[1], d[1])
    q = indifference(a[0], b[0], c[0], d[0])
    print(f"Уравнения безразличия: p = {p}, q = {q}")
    assert dominance(matrix, 0) == [] and dominance(matrix, 1) == [(1, 0)]
    assert find_mixed_ne_2x2(matrix) is None
    print("Равновесия с двумя стратегиями у обоих игроков нет.")


def task_2():
    matrix = (((3, 3), (0, 5)), ((5, 0), (1, 1)))
    show_cells(matrix, ("L", "R"), ("L", "R"))
    for player, label in enumerate("AB"):
        assert dominance(matrix, player) == [(1, 0)]
        print(f"{label}: R строго доминирует L")
    reduced = restricted(matrix, (1,), (1,))
    print(f"Упрощённая матрица: {reduced}")
    assert find_pure_ne(reduced) == [(0, 0)] and find_pure_ne(matrix) == [(1, 1)]
    print("Единственное равновесие обеих игр: R/R с выигрышами (1, 1)")
    for i, j in profiles(matrix):
        payoff = matrix[i][j]
        if min(payoff) >= 1 and payoff != (1, 1):
            print(f"Парето-улучшение: {('L', 'R')[i]}/{('L', 'R')[j]} {payoff}")


def task_3():
    matrix = (((5, 5), (0, 3), (4, 2)),
              ((3, 0), (4, 4), (1, 5)),
              ((2, 4), (5, 1), (3, 3)))
    rows = ("Top", "Middle", "Bottom")
    cols = ("Left", "Center", "Right")
    show_cells(matrix, rows, cols)
    print("Чистые NE:", [(rows[i], cols[j]) for i, j in find_pure_ne(matrix)])
    for player, label in enumerate("AB"):
        print(f"Строгое доминирование у {label}: {dominance(matrix, player)}")
    a, b = (payoffs(matrix, player) for player in range(2))
    for row_ids, col_ids in product(combinations(range(3), 2), repeat=2):
        mix = find_mixed_ne_2x2(restricted(matrix, row_ids, col_ids))
        if mix is None:
            continue
        p, q = mix
        u = expected(a, col_ids, (q, 1 - q))
        v = expected(b, row_ids, (p, 1 - p))
        valid = max(u) == u[row_ids[0]] and max(v) == v[col_ids[0]]
        if valid:
            row_names = "/".join(rows[i] for i in row_ids)
            col_names = "/".join(cols[j] for j in col_ids)
            print(f"Смешанное NE: {row_names} и {col_names}, p={p}, q={q}")
            print(f"Ожидаемые выигрыши: {max(u)} и {max(v)}")
    full_p, full_q = equalizing_mix(b), equalizing_mix(a)
    print(f"Полная поддержка: p={format_values(full_p)}, q={format_values(full_q)}")
    if min(full_p) > 0 and min(full_q) > 0:
        u = expected(a, range(3), full_q)
        v = expected(b, range(3), full_p)
        print(f"Полностью смешанное NE: выигрыши {u[0]} и {v[0]}")
    else:
        print("Полностью смешанного NE нет: нужны положительные веса.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Практическая работа № 13")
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
