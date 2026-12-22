
def calculate_metrics(processes, intervals):

    process_results = []

    total_waiting = 0
    total_turnaround = 0
    total_response = 0
    busy_time = sum(
        item["completion_time"] - item["start_time"]
        for item in intervals
    )

    for process in processes:

        process_intervals = [
            item for item in intervals
            if item["pid"] == process.pid
        ]

        first_start = min(
            item["start_time"] for item in process_intervals
        )

        completion = max(
            item["completion_time"] for item in process_intervals
        )

        turnaround = completion - process.arrival_time
        waiting = turnaround - process.burst_time
        response = first_start - process.arrival_time

        process_results.append({
            "pid": process.pid,
            "completion_time": completion,
            "turnaround_time": turnaround,
            "waiting_time": waiting,
            "response_time": response
        })

        total_waiting += waiting
        total_turnaround += turnaround
        total_response += response

    count = len(processes)
    elapsed_time = max(
        (item["completion_time"] for item in intervals),
        default=0
    )

    idle_time = elapsed_time - busy_time

    return {
        "process_results": process_results,
        "average_waiting_time": total_waiting / count if count else 0,
        "average_turnaround_time": total_turnaround / count if count else 0,
        "average_response_time": total_response / count if count else 0,
        "busy_time": busy_time,
        "idle_time": idle_time,
        "elapsed_time": elapsed_time,
        "cpu_utilization": (
            busy_time / elapsed_time * 100 if elapsed_time else 0
        ),
        "throughput": count / elapsed_time if elapsed_time else 0
    }
