
def fcfs(processes):

    sorted_processes = sorted(
        processes,
        key=lambda p: (p.arrival_time, p.pid)
    )

    current_time = 0
    results = []

    for process in sorted_processes:

        if current_time < process.arrival_time:
            current_time = process.arrival_time

        start_time = current_time
        completion_time = start_time + process.burst_time

        results.append({
            "pid": process.pid,
            "start_time": start_time,
            "completion_time": completion_time
        })

        current_time = completion_time

    return results
