from chapter_01_examples.tasks import TASKS as EXAMPLES
from chapter_02_independent.tasks import TASKS as INDEPENDENT
from chapter_03_advanced.tasks import TASKS as ADVANCED
from dijkstra import run_tasks


if __name__ == "__main__":
    run_tasks((*EXAMPLES, *INDEPENDENT, *ADVANCED))
