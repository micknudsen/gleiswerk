"""Exercise the direct-chain interpretation of Märklin S88 Event frames."""

import pytest

from gleiswerk.feedback import Address, Reading, decode, parse_addresses, query


@pytest.mark.parametrize(
    ("text", "expected_query", "report", "occupied"),
    [
        ("1:1", "0022471104 00000001 00000000", "0023030008 00000001 01010000", True),
        ("1:16", "0022471104 00000010 00000000", "0023030008 00000010 010000ac", False),
        ("2:1", "0022471104 00000011 00000000", "0423030008 00000011 00010005", True),
    ],
)
def test_direct_chain(
    text: str, expected_query: str, report: str, occupied: bool
) -> None:
    (address,) = parse_addresses([text])
    assert str(address) == text
    assert query(address) == bytes.fromhex(expected_query)
    for _ in range(2):
        assert decode(bytes.fromhex(report)) == Reading(address, occupied)


@pytest.mark.parametrize(
    "text", ["", "1", ":1", "1:", "1:2:3", "x:1", "1:0", "1:17", "0:1", "-1:1"]
)
def test_invalid_reference(text: str) -> None:
    with pytest.raises(ValueError):
        parse_addresses([text])


def test_invalid_addresses() -> None:
    with pytest.raises(ValueError):
        parse_addresses(["2:1", "02:1"])
    with pytest.raises(ValueError):
        parse_addresses([])
    with pytest.raises(ValueError):
        Address(True, 1)
    with pytest.raises(ValueError):
        Address(1, False)
    with pytest.raises(ValueError):
        query(Address(4096, 16))
    assert decode(bytes.fromhex("0023030008 0000ffff 01000000")) == Reading(
        Address(4096, 15), False
    )


@pytest.mark.parametrize(
    "frame",
    [
        "",
        "0023030008 00000001 010100",
        "0023030008 00000001 0101000000",
        "2023030008 00000001 01010000",
        "0123030008 00000001 01010000",
        "0022030008 00000001 01010000",
        "0021030008 00000001 01010000",
        "0023030006 00000001 01010000",
        "0023030008 00010001 01010000",
        "0023030008 00000000 01010000",
        "0023030008 00000001 02010000",
        "0023030008 00000001 00ff0000",
    ],
)
def test_ignore_unusable_frames(frame: str) -> None:
    assert decode(bytes.fromhex(frame)) is None
