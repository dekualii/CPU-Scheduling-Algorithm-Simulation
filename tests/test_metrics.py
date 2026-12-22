
from core.process import Process
from core.fcfs import fcfs
from core.metrics import calculate_metrics


def test_fcfs_metrics():

    processes = [
        Process("P1", 0, 5, 2),
        Process("P2", 1, 3, 1),
        Process("P3", 2, 1, 3)
    ]

    intervals = fcfs(processes)
    metrics = calculate_metrics(processes, intervals)

    assert metrics["average_waiting_time"] == 10 / 3
    assert metrics["average_turnaround_time"] == 19 / 3
    assert metrics["average_response_time"] == 10 / 3
    assert metrics["busy_time"] == 9
    assert metrics["idle_time"] == 0
    assert metrics["cpu_utilization"] == 100


def test_metrics_with_idle_time():

    processes = [
        Process("P1", 3, 2)
    ]

    intervals = fcfs(processes)
    metrics = calculate_metrics(processes, intervals)

    assert metrics["busy_time"] == 2
    assert metrics["idle_time"] == 3
    assert metrics["elapsed_time"] == 5
    assert metrics["cpu_utilization"] == 40
