from dijkstra import run_tasks

from .task_01.solution import TASK as TASK_01
from .task_02.solution import TASK as TASK_02
from .task_03.solution import TASK as TASK_03


TASKS = (TASK_01, TASK_02, TASK_03)


if __name__ == "__main__":
    run_tasks(TASKS)
