
from dataclasses import dataclass


@dataclass(frozen=True)
class Process:

    pid: str
    arrival_time: int
    burst_time: int
    priority: int = 1
    deadline: int = None

    def __post_init__(self):

        if not isinstance(self.pid, str) or not self.pid.strip():
            raise ValueError("Process ID must be a non-empty string.")

        if type(self.arrival_time) is not int or self.arrival_time < 0:
            raise ValueError("Arrival time must be a non-negative integer.")

        if type(self.burst_time) is not int or self.burst_time <= 0:
            raise ValueError("Burst time must be a positive integer.")

        if type(self.priority) is not int or self.priority < 1:
            raise ValueError("Priority must be a positive integer.")

        if self.deadline is not None:
            if type(self.deadline) is not int or self.deadline < 0:
                raise ValueError("Deadline must be a non-negative integer.")
