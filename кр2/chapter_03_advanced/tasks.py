from dijkstra import run_tasks

from .task_01.solution import TASK as TASK_01
from .task_02.solution import TASK as TASK_02


TASKS = (TASK_01, TASK_02)


if __name__ == "__main__":
    run_tasks(TASKS)
