
from core.process import Process
from core.fcfs import fcfs


def test_fcfs_reference_workload():

    processes = [
        Process("P1", 0, 5, 2),
        Process("P2", 1, 3, 1),
        Process("P3", 2, 1, 3)
    ]

    results = fcfs(processes)

    assert results == [
        {
            "pid": "P1",
            "start_time": 0,
            "completion_time": 5
        },
        {
            "pid": "P2",
            "start_time": 5,
            "completion_time": 8
        },
        {
            "pid": "P3",
            "start_time": 8,
            "completion_time": 9
        }
    ]


def test_fcfs_idle_time():

    processes = [
        Process("P1", 3, 2),
        Process("P2", 8, 1)
    ]

    results = fcfs(processes)

    assert results[0]["start_time"] == 3
    assert results[0]["completion_time"] == 5

    assert results[1]["start_time"] == 8
    assert results[1]["completion_time"] == 9
