
import pytest

from core.process import Process


def test_create_process():

    p1 = Process("P1", 0, 5, 2, 10)

    assert p1.pid == "P1"
    assert p1.arrival_time == 0
    assert p1.burst_time == 5
    assert p1.priority == 2
    assert p1.deadline == 10


def test_default_values():

    p1 = Process("P1", 0, 5)

    assert p1.priority == 1
    assert p1.deadline is None


def test_invalid_arrival_time():

    with pytest.raises(ValueError):
        Process("P1", -1, 5)


def test_invalid_burst_time():

    with pytest.raises(ValueError):
        Process("P1", 0, 0)


def test_invalid_priority():

    with pytest.raises(ValueError):
        Process("P1", 0, 5, 0)


def test_invalid_deadline():

    with pytest.raises(ValueError):
        Process("P1", 0, 5, 1, -2)


def test_empty_pid():

    with pytest.raises(ValueError):
        Process("", 0, 5)
