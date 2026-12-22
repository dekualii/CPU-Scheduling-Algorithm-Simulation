
import pytest

from core.process import Process
from core.round_robin import round_robin


def test_round_robin_reference_workload():

    processes = [
        Process("P1", 0, 5, 2),
        Process("P2", 1, 3, 1),
        Process("P3", 2, 1, 3)
    ]

    results = round_robin(processes, 2)

    assert results == [
        {"pid": "P1", "start_time": 0, "completion_time": 2},
        {"pid": "P2", "start_time": 2, "completion_time": 4},
        {"pid": "P3", "start_time": 4, "completion_time": 5},
        {"pid": "P1", "start_time": 5, "completion_time": 7},
        {"pid": "P2", "start_time": 7, "completion_time": 8},
        {"pid": "P1", "start_time": 8, "completion_time": 9}
    ]


def test_round_robin_invalid_quantum():

    processes = [Process("P1", 0, 5)]

    with pytest.raises(ValueError):
        round_robin(processes, 0)


def test_round_robin_idle_time():

    processes = [
        Process("P1", 3, 2),
        Process("P2", 8, 1)
    ]

    results = round_robin(processes, 2)

    assert results[0]["start_time"] == 3
    assert results[1]["start_time"] == 8
