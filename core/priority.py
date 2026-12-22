
def priority_scheduling(processes):

    remaining = list(processes)
    current_time = 0
    results = []

    while remaining:

        available = [
            p for p in remaining
            if p.arrival_time <= current_time
        ]

        if not available:
            current_time = min(p.arrival_time for p in remaining)
            continue

        selected = min(
            available,
            key=lambda p: (p.priority, p.arrival_time, p.pid)
        )

        start_time = current_time
        completion_time = start_time + selected.burst_time

        results.append({
            "pid": selected.pid,
            "start_time": start_time,
            "completion_time": completion_time
        })

        current_time = completion_time
        remaining.remove(selected)

    return results
