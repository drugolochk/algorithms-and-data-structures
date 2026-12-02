"""Запуск всех самостоятельных заданий или выбранной практики."""

import argparse
import importlib


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("practice", nargs="?", type=int, choices=range(6, 11))
    args = parser.parse_args()
    practices = [args.practice] if args.practice else range(6, 11)
    for number in practices:
        module = importlib.import_module(f"practice{number:02}")
        for task in range(1, 4):
            print(f"\nПрактика {number}, задание {task}")
            getattr(module, f"task{task}")()


if __name__ == "__main__":
    main()
