
from collections import deque


def round_robin(processes, quantum):

    if type(quantum) is not int or quantum <= 0:
        raise ValueError("Quantum must be a positive integer.")

    remaining = {p.pid: p.burst_time for p in processes}
    arrival_order = sorted(
        processes,
        key=lambda p: (p.arrival_time, p.pid)
    )

    ready_queue = deque()
    results = []
    current_time = 0
    index = 0

    while ready_queue or index < len(arrival_order):

        if not ready_queue:
            current_time = max(
                current_time,
                arrival_order[index].arrival_time
            )

            while (
                index < len(arrival_order)
                and arrival_order[index].arrival_time <= current_time
            ):
                ready_queue.append(arrival_order[index])
                index += 1

        process = ready_queue.popleft()

        start_time = current_time
        execution_time = min(quantum, remaining[process.pid])
        current_time += execution_time

        remaining[process.pid] -= execution_time

        results.append({
            "pid": process.pid,
            "start_time": start_time,
            "completion_time": current_time
        })

        # Add newly arrived processes before re-queuing
        # the process whose time quantum has expired.
        while (
            index < len(arrival_order)
            and arrival_order[index].arrival_time <= current_time
        ):
            ready_queue.append(arrival_order[index])
            index += 1

        if remaining[process.pid] > 0:
            ready_queue.append(process)

    return results
