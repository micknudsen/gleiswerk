"""Translate one direct S88 chain to and from read-only CAN feedback."""

import re
from collections.abc import Iterable
from dataclasses import dataclass

FRAME_SIZE = 13


@dataclass(frozen=True)
class Address:
    """Identify an S88 input by its physical position in the chain."""

    module: int
    input: int

    def __post_init__(self) -> None:
        """Reject invalid wiring positions, including Boolean values."""
        if type(self.module) is not int or self.module < 1:
            raise ValueError("S88 module must be a positive integer")
        if type(self.input) is not int or not 1 <= self.input <= 16:
            raise ValueError("S88 input must be an integer from 1 to 16")

    def __str__(self) -> str:
        """Return the operator's wiring reference."""
        return f"{self.module}:{self.input}"


def parse_addresses(references: Iterable[str]) -> tuple[Address, ...]:
    """Parse a nonempty wiring list in the operator's order.

    Raises:
        ValueError: A pair is missing, invalid or repeated.
    """
    addresses: dict[Address, None] = {}
    for reference in references:
        match = re.fullmatch(r"([0-9]+):([0-9]+)", reference)
        if not match:
            raise ValueError(f"Expected module:input, got {reference!r}")
        address = Address(int(match[1]), int(match[2]))
        if address in addresses:
            raise ValueError(f"Repeated S88 address {address}")
        addresses[address] = None
    if not addresses:
        raise ValueError("Specify at least one S88 address")
    return tuple(addresses)


@dataclass(frozen=True)
class Reading:
    """Represent a confirmed binary detector state."""

    address: Address
    occupied: bool


def query(address: Address) -> bytes:
    """Request a current state without changing the feedback configuration.

    Raises:
        ValueError: The one-based contact exceeds the wire field.
    """
    contact = (address.module - 1) * 16 + address.input
    if contact > 0xFFFF:
        raise ValueError(f"S88 address {address} exceeds the 16-bit contact range")
    return bytes.fromhex("00 22 47 11 04 00 00") + contact.to_bytes(2, "big") + bytes(4)


def decode(frame: bytes) -> Reading | None:
    """Read an S88 Event response or ignore an unrelated or invalid frame.

    Current-state replies and changes carry the same absolute new state.
    Repeated reports therefore describe the same reading.
    """
    if len(frame) != FRAME_SIZE:
        return None
    # Ignore the four priority bits and the sender hash.
    if frame[0] & 0xE1 or frame[1] != 0x23 or frame[4:7] != b"\x08\x00\x00":
        return None
    contact = int.from_bytes(frame[7:9], "big")
    if not contact or frame[9] > 1 or frame[10] > 1:
        return None
    module, index = divmod(contact - 1, 16)
    return Reading(Address(module + 1, index + 1), bool(frame[10]))
