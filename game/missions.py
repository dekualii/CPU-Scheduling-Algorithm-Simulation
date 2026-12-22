from core.process import Process


MISSIONS = [
    {
        "id": "first_operations",
        "name": "First Operations",
        "description": "Learn the basics of CPU scheduling.",
        "algorithm": "FCFS",
        "processes": [
            Process("P1", 0, 5, 2),
            Process("P2", 1, 3, 1),
            Process("P3", 2, 2, 3),
            Process("P4", 3, 4, 2)
        ],
        "star2": 5,
        "star3": 3
    },
    {
        "id": "short_task_rush",
        "name": "Short Task Rush",
        "description": "Reduce waiting time using short jobs.",
        "algorithm": "SJF",
        "processes": [
            Process("P1", 0, 8, 2),
            Process("P2", 1, 3, 1),
            Process("P3", 2, 2, 3),
            Process("P4", 3, 4, 2)
        ],
        "star2": 8,
        "star3": 5
    },
    {
        "id": "fair_processing",
        "name": "Fair Processing",
        "description": "Share CPU time fairly between processes.",
        "algorithm": "ROUND_ROBIN",
        "quantum": 2,
        "processes": [
            Process("P1", 0, 6, 2),
            Process("P2", 0, 4, 1),
            Process("P3", 1, 5, 3),
            Process("P4", 2, 3, 2)
        ],
        "star2": 8,
        "star3": 5
    },
    {
        "id": "priority_alert",
        "name": "Priority Alert",
        "description": "Give important processes priority.",
        "algorithm": "PRIORITY",
        "processes": [
            Process("P1", 0, 6, 3),
            Process("P2", 1, 3, 1),
            Process("P3", 2, 4, 2),
            Process("P4", 3, 2, 1)
        ],
        "star2": 7,
        "star3": 4
    },
    {
        "id": "factory_overload",
        "name": "Factory Overload",
        "description": "Handle a large and mixed workload.",
        "algorithm": "FCFS",
        "processes": [
            Process("P1", 0, 7, 3),
            Process("P2", 1, 2, 1),
            Process("P3", 2, 5, 2),
            Process("P4", 3, 3, 1),
            Process("P5", 4, 4, 2),
            Process("P6", 5, 2, 3)
        ],
        "star2": 12,
        "star3": 8
    },
    {
        "id": "final_deadline",
        "name": "The Final Deadline",
        "description": "Complete the final workload efficiently.",
        "algorithm": "SJF",
        "processes": [
            Process("P1", 0, 9, 3, 15),
            Process("P2", 1, 2, 1, 6),
            Process("P3", 2, 4, 2, 12),
            Process("P4", 3, 3, 1, 10),
            Process("P5", 4, 2, 2, 12)
        ],
        "star2": 10,
        "star3": 7
    }
]


def evaluate_mission(mission, metrics):

    waiting = metrics["average_waiting_time"]

    if waiting <= mission["star3"]:
        return 3

    if waiting <= mission["star2"]:
        return 2

    return 1