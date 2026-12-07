import argparse
from fractions import Fraction
from itertools import permutations
from math import ceil, factorial
from pathlib import Path


def second_price(bids):
    ordered = sorted(bids, key=bids.get, reverse=True)
    return ordered[0], bids[ordered[1]]


def dutch_auction(values, step):
    start = ceil(max(values.values()) / step) * step
    for price in range(start, -1, -step):
        for player, value in values.items():
            if value >= price:
                return player, price


def expected_revenues(bidders, ceiling):
    top_mean = Fraction(bidders * ceiling, bidders + 1)
    second_mean = Fraction((bidders - 1) * ceiling, bidders + 1)
    first_price_mean = Fraction(bidders - 1, bidders) * top_mean
    return (second_mean, first_price_mean, first_price_mean, second_mean)


def nash_bargaining(total, disagreement):
    available = total - sum(disagreement)
    if available < 0:
        raise ValueError("Точка разногласия находится вне допустимого множества")
    gain = Fraction(available, 2)
    return tuple(value + gain for value in disagreement)


def shapley_value(players, values):
    totals = dict.fromkeys(players, 0)
    for order in permutations(players):
        coalition = frozenset()
        for player in order:
            expanded = coalition | {player}
            totals[player] += values[expanded] - values[coalition]
            coalition = expanded
    return {player: Fraction(total, factorial(len(players)))
            for player, total in totals.items()}


def save_plot(path, title, body):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 460"
width="720" height="460" role="img">
<title>{title}</title>
<rect width="720" height="460" fill="white"/>
<g font-family="Arial, sans-serif" font-size="16" fill="#18283b">
<text x="360" y="38" font-size="24" text-anchor="middle">{title}</text>
{body}
</g>
</svg>
"""
    path.write_text(svg, encoding="utf-8")
    print(f"График сохранён: {path.name}")


def bargaining_plot(total, disagreement, solution, path):
    scale = 40

    def x(value):
        return 95 + float(value) * scale

    def y(value):
        return 401 - float(value) * scale

    d1, d2 = disagreement
    end_x, end_y = total - d2, total - d1
    points = f"{x(d1)},{y(d2)} {x(d1)},{y(end_y)} {x(end_x)},{y(d2)}"
    ticks = "\n".join(
        f'<text x="{x(i)}" y="425" text-anchor="middle">{i}</text>'
        f'<text x="80" y="{y(i)+5}" text-anchor="end">{i}</text>'
        for i in range(1, total + 1)
    )
    sx, sy = solution
    body = f"""
<path d="M{x(0)},{y(total)-8} V{y(0)} H{x(total)+24}" fill="none" stroke="#334155"/>
<polygon points="{x(0)},{y(0)} {x(0)},{y(total)} {x(total)},{y(0)}"
 fill="#edf2f7" stroke="#94a3b8"/>
<polygon points="{points}" fill="#d5e9ff" stroke="#81a9d9"/>
<line x1="{x(0)}" y1="{y(total)}" x2="{x(total)}" y2="{y(0)}"
 stroke="#1b568f" stroke-width="2"/>
<line x1="{x(d1)}" y1="{y(end_y)}" x2="{x(end_x)}" y2="{y(d2)}"
 stroke="#1b568f" stroke-width="4"/>
<circle cx="{x(d1)}" cy="{y(d2)}" r="6" fill="#9d4320"/>
<circle cx="{x(sx)}" cy="{y(sy)}" r="6" fill="#153e72"/>
{ticks}
<text x="73" y="67">u₂</text><text x="430" y="425">u₁</text>
<path d="M435,112 H465" stroke="#1b568f" stroke-width="3"/>
<text x="478" y="117">Граница Парето</text>
<rect x="435" y="138" width="30" height="16" fill="#edf2f7" stroke="#94a3b8"/>
<text x="478" y="152">Допустимое множество</text>
<rect x="435" y="172" width="30" height="16" fill="#d5e9ff" stroke="#81a9d9"/>
<text x="478" y="184">Индивидуально допустимое</text>
<circle cx="450" cy="211" r="6" fill="#9d4320"/>
<text x="478" y="216">Точка разногласия {disagreement}</text>
<circle cx="450" cy="246" r="6" fill="#153e72"/>
<text x="478" y="251">Решение Нэша ({sx}, {sy})</text>
"""
    save_plot(path, "Переговорное множество", body)


def shapley_plot(allocation, path):
    bottom, top = 380, 74
    ceiling = ceil(max(allocation.values()))
    scale = (bottom - top) / ceiling
    grid = "".join(
        f'<path d="M75,{bottom-i*scale} H685" stroke="#dbe4ee"/>'
        f'<text x="64" y="{bottom-i*scale+5}" text-anchor="end">{i}</text>'
        for i in range(ceiling + 1)
    )
    bars = []
    for index, (player, value) in enumerate(allocation.items()):
        center = 155 + index * 148
        height = float(value) * scale
        y = bottom - height
        bars.append(
            f'<rect x="{center-43}" y="{y}" width="86" height="{height}" fill="#245d92"/>'
            f'<text x="{center}" y="{y-9}" text-anchor="middle">{value}</text>'
            f'<text x="{center}" y="{bottom+25}" text-anchor="middle">{player}</text>'
        )
    save_plot(path, "Распределение выигрыша по Шепли", grid + "".join(bars))


def task_1():
    values = dict(A=120, B=150, C=90, D=175)
    auction_names = ("Английский", "Голландский", "Закрытый первой цены", "Викри")
    winner, price = second_price(values)
    payments = ((winner, price), dutch_auction(values, 25),
                (winner, values[winner]), (winner, price))
    print(f"Оценки и заданные ставки (тыс. руб.): {values}")
    for kind, (buyer, payment) in zip(auction_names, payments):
        print(f"{kind}: победитель {buyer}, цена {payment} тыс. руб.")
    for bid in (150, 200):
        buyer, payment = second_price(values | {"B": bid})
        surplus = values["B"] - payment if buyer == "B" else 0
        print(f"Викри, ставка B = {bid}: победитель {buyer}, излишек B = {surplus}")
    print("\nОжидаемый доход, 4 независимые оценки U[0, 200]")
    print("Непрерывные торги и равновесные ставки")
    revenues = expected_revenues(4, 200)
    assert len(set(revenues)) == 1
    for kind, revenue in zip(auction_names, revenues):
        print(f"{kind}: {revenue} тыс. руб.")


def task_2():
    total = 8
    for d in ((1, 1), (2, 2), (3, 1)):
        u = nash_bargaining(total, d)
        gains = tuple(value - floor for value, floor in zip(u, d))
        assert sum(u) == total and min(gains) >= 0
        print(f"M={total}, d={d}, решение=({u[0]}, {u[1]})")
        print(f"  Сумма={sum(u)}, излишки=({gains[0]}, {gains[1]}), "
              f"произведение={gains[0] * gains[1]}")
    path = Path(__file__).with_name("bargaining.svg")
    bargaining_plot(total, (1, 1), nash_bargaining(total, (1, 1)), path)


def task_3():
    players = "ABCD"
    data = {"": 0, "A": 5, "B": 3, "C": 2, "D": 1, "AB": 10, "AC": 9,
            "AD": 8, "BC": 6, "BD": 5, "CD": 4, "ABC": 14, "ABD": 13,
            "ACD": 12, "BCD": 11, "ABCD": 20}
    values = {frozenset(coalition): value for coalition, value in data.items()}
    allocation = shapley_value(players, values)
    for player, value in allocation.items():
        print(f"φ({player}) = {value} = {float(value):.3f}")
    total = sum(allocation.values())
    assert total == data[players]
    print(f"Сумма = v(ABCD) = {total}")
    print("\nКоалиция: сумма долей, стоимость, запас")
    blocked = []
    for coalition, value in data.items():
        share = sum(allocation[player] for player in coalition)
        print(f"{coalition or '∅'}: {share}, {value}, {share - value}")
        if share < value:
            blocked.append(coalition)
    print(f"Нарушающие коалиции: {', '.join(blocked) if blocked else 'нет'}")
    print(f"Распределение в ядре: {'да' if not blocked else 'нет'}")
    shapley_plot(allocation, Path(__file__).with_name("shapley.svg"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Практическая работа № 14")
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
