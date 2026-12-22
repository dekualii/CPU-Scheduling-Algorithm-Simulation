
from core.process import Process
from core.sjf import sjf


def test_sjf_reference_workload():

    processes = [
        Process("P1", 0, 5, 2),
        Process("P2", 1, 3, 1),
        Process("P3", 2, 1, 3)
    ]

    results = sjf(processes)

    assert results == [
        {
            "pid": "P1",
            "start_time": 0,
            "completion_time": 5
        },
        {
            "pid": "P3",
            "start_time": 5,
            "completion_time": 6
        },
        {
            "pid": "P2",
            "start_time": 6,
            "completion_time": 9
        }
    ]


def test_sjf_idle_time():

    processes = [
        Process("P1", 3, 4),
        Process("P2", 3, 1)
    ]

    results = sjf(processes)

    assert results[0]["pid"] == "P2"
    assert results[1]["pid"] == "P1"


def test_sjf_does_not_run_future_process_early():

    processes = [
        Process("P1", 0, 5),
        Process("P2", 10, 1)
    ]

    results = sjf(processes)

    assert results[0]["start_time"] == 0
    assert results[1]["start_time"] == 10
