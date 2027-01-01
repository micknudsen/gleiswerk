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
