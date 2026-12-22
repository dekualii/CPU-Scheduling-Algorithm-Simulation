
from core.fcfs import fcfs
from core.sjf import sjf
from core.priority import priority_scheduling
from core.round_robin import round_robin
from core.metrics import calculate_metrics


def build_timeline(processes, intervals):

    timeline = []
    current_time = 0

    for item in intervals:

        if item["start_time"] > current_time:
            timeline.append({
                "type": "idle",
                "start_time": current_time,
                "completion_time": item["start_time"]
            })

        timeline.append({
            "type": "process",
            "pid": item["pid"],
            "start_time": item["start_time"],
            "completion_time": item["completion_time"]
        })

        current_time = item["completion_time"]

    return timeline


def run_simulation(processes, algorithm, quantum=None):

    if algorithm == "FCFS":
        intervals = fcfs(processes)

    elif algorithm == "SJF":
        intervals = sjf(processes)

    elif algorithm == "PRIORITY":
        intervals = priority_scheduling(processes)

    elif algorithm == "ROUND_ROBIN":
        intervals = round_robin(processes, quantum)

    else:
        raise ValueError("Invalid scheduling algorithm.")

    metrics = calculate_metrics(processes, intervals)
    timeline = build_timeline(processes, intervals)

    return {
        "algorithm": algorithm,
        "intervals": intervals,
        "timeline": timeline,
        "metrics": metrics
    }
