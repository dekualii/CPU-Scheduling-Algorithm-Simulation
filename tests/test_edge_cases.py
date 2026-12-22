
import pytest

from core.process import Process
from core.fcfs import fcfs
from core.sjf import sjf
from core.priority import priority_scheduling
from core.round_robin import round_robin


def test_same_arrival_time():

    processes = [
        Process("P1", 0, 4),
        Process("P2", 0, 2),
        Process("P3", 0, 3)
    ]

    assert [x["pid"] for x in fcfs(processes)] == [
        "P1", "P2", "P3"
    ]


def test_sjf_shortest_job_first():

    processes = [
        Process("P1", 0, 8),
        Process("P2", 0, 2),
        Process("P3", 0, 4)
    ]

    results = sjf(processes)

    assert [x["pid"] for x in results] == [
        "P2", "P3", "P1"
    ]


def test_priority_order():

    processes = [
        Process("P1", 0, 3, 3),
        Process("P2", 0, 2, 1),
        Process("P3", 0, 1, 2)
    ]

    results = priority_scheduling(processes)

    assert [x["pid"] for x in results] == [
        "P2", "P3", "P1"
    ]


def test_round_robin_single_process():

    processes = [Process("P1", 0, 5)]

    results = round_robin(processes, 2)

    assert len(results) == 3
    assert results[-1]["completion_time"] == 5


def test_round_robin_boundary_arrival():

    processes = [
        Process("P1", 0, 4),
        Process("P2", 2, 1)
    ]

    results = round_robin(processes, 2)

    assert [x["pid"] for x in results] == [
        "P1", "P2", "P1"
    ]


def test_original_processes_unchanged():

    processes = [
        Process("P1", 0, 5),
        Process("P2", 1, 3)
    ]

    fcfs(processes)
    sjf(processes)
    priority_scheduling(processes)
    round_robin(processes, 2)

    assert processes[0].burst_time == 5
    assert processes[1].burst_time == 3


def test_invalid_quantum_type():

    processes = [Process("P1", 0, 5)]

    with pytest.raises(ValueError):
        round_robin(processes, 1.5)


def test_empty_process_list():

    assert fcfs([]) == []
    assert sjf([]) == []
    assert priority_scheduling([]) == []
    assert round_robin([], 2) == []
