import argparse
from functools import reduce
from operator import xor


def xor_sum(heaps):
    return reduce(xor, heaps, 0)


def legal_moves(heaps):
    for index, size in enumerate(heaps):
        for removed in range(1, size + 1):
            yield index, removed


def apply_move(heaps, move):
    index, removed = move
    return heaps[:index] + (heaps[index] - removed,) + heaps[index + 1:]


def winning_moves(heaps):
    total = xor_sum(heaps)
    for index, size in enumerate(heaps):
        target = size ^ total
        if target < size:
            yield index, size - target


def misere_nim_winner(heaps):
    if max(heaps, default=0) <= 1:
        first_wins = sum(heaps) % 2 == 0
    else:
        first_wins = xor_sum(heaps) != 0
    return 1 if first_wins else 2


def describe(move):
    index, removed = move
    return f"кучка №{index + 1}, взять {removed}"


def task_1():
    heaps = (1, 3, 5)
    total = xor_sum(heaps)
    bits = " XOR ".join(f"{size:03b}" for size in heaps)
    print(f"Позиция {heaps}: {bits} = {total:03b} = {total}")
    print(f"Выигрышная позиция: {'да' if total else 'нет'}")
    moves = list(winning_moves(heaps))
    for move in moves:
        result = apply_move(heaps, move)
        assert xor_sum(result) == 0
        print(f"{describe(move)} -> {result}, XOR = {xor_sum(result)}")
    assert moves == [
        move for move in legal_moves(heaps) if not xor_sum(apply_move(heaps, move))
    ]
    print(f"Первый выигрышный ход: {describe(moves[0])}")


def task_2():
    heaps = (2, 3, 4, 5)
    print(f"Позиция {heaps}: XOR = {xor_sum(heaps)}")
    for move in legal_moves(heaps):
        result = apply_move(heaps, move)
        total = xor_sum(result)
        assert total != 0
        print(f"{describe(move)} -> {result}, XOR = {total}")
    print("\nСимуляция оптимальной игры")
    player = 1
    while any(heaps):
        move = next(winning_moves(heaps), None)
        if move is None:
            move = next(legal_moves(heaps))
        heaps = apply_move(heaps, move)
        print(f"Игрок {player}: {describe(move)} -> {heaps}")
        player = 3 - player
    print(f"Победитель: игрок {3 - player}")


def task_3():
    heaps = (7, 7, 7)
    move = next(winning_moves(heaps))
    result = apply_move(heaps, move)
    print(f"Обычный Ним {heaps}: XOR = {xor_sum(heaps)}, победит игрок 1")
    print(f"{describe(move)} -> {result}, XOR = {xor_sum(result)}")
    print("\nMisère Nim")
    cases = [(heaps, 1), ((1, 1, 1), 2), ((1, 1), 1),
             ((2, 2), 2), ((3, 4, 5), 1), ((1, 2, 3), 2)]
    for position, expected in cases:
        winner = misere_nim_winner(position)
        assert winner == expected
        print(f"{position}: победит игрок {winner}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Практическая работа № 11")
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
