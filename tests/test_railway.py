"""Exercise the railway directly without HTTP or a command station."""

import pytest

from gleiswerk.railway import EXAMPLE, Railway


def test_independent_detectors() -> None:
    railway = Railway(EXAMPLE)
    with pytest.raises(ValueError):
        railway.toggle(0)
    railway.start()
    assert railway.readings == [False] * 3
    with pytest.raises(ValueError):
        railway.start()
    for index in range(3):
        railway.toggle(index)
    assert railway.readings == [True] * 3
    railway.toggle(1)
    assert railway.readings == [True, False, True]
    railway.toggle(1)
    assert railway.readings == [True] * 3
    railway.stop()
    assert railway.readings == [None] * 3
    with pytest.raises(ValueError):
        railway.stop()


@pytest.mark.parametrize("occupied", ["", "A", "B", "C", "AB", "BC", "ABC", "AC"])
def test_assignment(occupied: str) -> None:
    railway = Railway(EXAMPLE)
    railway.start()
    for name in occupied:
        railway.toggle("ABC".index(name))
    train = "InterCity 101"
    if occupied in {"", "AC"}:
        assert not bool(railway.can_confirm)
        with pytest.raises(ValueError):
            railway.confirm(train, railway.readings, railway.revision)
        return
    assert bool(railway.can_confirm)
    railway.confirm(train, railway.readings, railway.revision)
    assigned = railway.assigned
    assert assigned == train
    assert not bool(railway.can_confirm)
    with pytest.raises(ValueError):
        railway.confirm(train, railway.readings, railway.revision)
    before = railway.readings.copy()
    railway.clear()
    assert railway.assigned is None and railway.readings == before
    assert bool(railway.can_confirm)


def test_reject_invalid_assignment() -> None:
    railway = Railway(EXAMPLE)
    assert not bool(railway.can_confirm)
    with pytest.raises(ValueError):
        railway.clear()
    railway.start()
    railway.toggle(0)
    railway.toggle(1)
    with pytest.raises(ValueError):
        railway.confirm("Other", railway.readings, railway.revision)
    with pytest.raises(ValueError):
        railway.confirm("InterCity 101", [True], railway.revision)
    review = railway.revision
    railway.toggle(0)
    railway.toggle(0)
    with pytest.raises(ValueError):
        railway.confirm("InterCity 101", railway.readings, review)
    assert railway.assigned is None


def test_follow_and_reverse() -> None:
    railway = Railway(EXAMPLE)
    railway.start()
    railway.toggle(0)
    railway.confirm("InterCity 101", railway.readings, railway.revision)
    assert railway.location == ("A",)
    for index, expected in zip(
        [1, 0, 2, 2, 0, 1], ["AB", "B", "BC", "B", "AB", "A"], strict=True
    ):
        railway.toggle(index)
        assert railway.location == tuple(expected)
        assert railway.assigned == "InterCity 101"


@pytest.mark.parametrize("initial", [(0, 1, 2), (1,)])
def test_suspend(initial: tuple[int, ...]) -> None:
    railway = Railway(EXAMPLE)
    railway.start()
    for index in initial:
        railway.toggle(index)
    railway.confirm("InterCity 101", railway.readings, railway.revision)
    railway.toggle(1)
    assert railway.warning and railway.assigned is None and not railway.location
    assert not bool(railway.can_confirm)
    railway.toggle(1)
    assert railway.warning and railway.assigned is None
    railway.confirm("InterCity 101", railway.readings, railway.revision)
    assert not railway.warning
    assert railway.location == tuple("ABC"[i] for i in initial)


def test_bounded_history() -> None:
    railway = Railway(EXAMPLE)
    railway.start()
    railway.clear_log()
    for _ in range(1001):
        railway.toggle(0)
    assert [entry.number for entry in railway.events] == list(range(2, 1002))
    assert all(
        entry.time.tzinfo and entry.category == "SENSOR" for entry in railway.events
    )
    assert not Railway(EXAMPLE).events


def test_recovery_history() -> None:
    railway = Railway(EXAMPLE)
    railway.start()
    for i in range(3):
        railway.toggle(i)
    railway.confirm("InterCity 101", railway.readings, railway.revision)
    railway.clear_log()
    railway.toggle(1)
    railway.toggle(1)
    railway.confirm("InterCity 101", railway.readings, railway.revision)
    railway.clear()
    assert [entry.category for entry in railway.events] == [
        "SENSOR",
        "WARNING",
        "TRACKING",
        "SENSOR",
        "OPERATOR",
        "TRACKING",
        "OPERATOR",
    ]
