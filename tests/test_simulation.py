
from core.process import Process
from core.simulation import run_simulation


def test_all_algorithms():

    processes = [
        Process("P1", 0, 5, 2),
        Process("P2", 1, 3, 1),
        Process("P3", 2, 1, 3)
    ]

    algorithms = ["FCFS", "SJF", "PRIORITY", "ROUND_ROBIN"]

    for algorithm in algorithms:

        result = run_simulation(
            processes,
            algorithm,
            quantum=2
        )

        assert result["algorithm"] == algorithm
        assert len(result["intervals"]) > 0
        assert len(result["timeline"]) > 0
        assert result["metrics"]["busy_time"] == 9


def test_invalid_algorithm():

    processes = [Process("P1", 0, 5)]

    try:
        run_simulation(processes, "INVALID")
        assert False
    except ValueError:
        pass


def test_timeline_idle_period():

    processes = [
        Process("P1", 3, 2)
    ]

    result = run_simulation(processes, "FCFS")

    assert result["timeline"] == [
        {
            "type": "idle",
            "start_time": 0,
            "completion_time": 3
        },
        {
            "type": "process",
            "pid": "P1",
            "start_time": 3,
            "completion_time": 5
        }
    ]
