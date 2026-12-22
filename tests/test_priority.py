
from core.process import Process
from core.priority import priority_scheduling


def test_priority_reference_workload():

    processes = [
        Process("P1", 0, 5, 2),
        Process("P2", 1, 3, 1),
        Process("P3", 2, 1, 3)
    ]

    results = priority_scheduling(processes)

    assert results == [
        {"pid": "P1", "start_time": 0, "completion_time": 5},
        {"pid": "P2", "start_time": 5, "completion_time": 8},
        {"pid": "P3", "start_time": 8, "completion_time": 9}
    ]
