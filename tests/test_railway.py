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
