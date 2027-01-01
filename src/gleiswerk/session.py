"""Listen for direct S88 feedback without operating the railway."""

import asyncio
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

from gleiswerk.feedback import FRAME_SIZE, Address, decode, parse_addresses, query


class Connection(StrEnum):
    """Describe feedback availability independently of the terminal."""

    CONNECTED = "Connected"
    LOST = "Connection lost"


@dataclass(frozen=True)
class Detector:
    """Associate one monitored input with its latest state or an unknown."""

    address: Address
    occupied: bool | None


type Listener = Callable[[Connection | Detector], None]


class FeedbackSession:
    """Hold the readings and read-only requests for one station."""

    def __init__(self, references: list[str]) -> None:
        """Validate every input and prepare all queries before connecting."""
        addresses = parse_addresses(references)
        self.states: dict[Address, bool | None] = dict.fromkeys(addresses)
        self._requests = tuple(query(address) for address in addresses)

    async def listen(self, host: str, emit: Listener) -> None:
        """Read a single connection, reporting only changes to monitored inputs."""
        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, 15731), 10
        )
        try:
            emit(Connection.CONNECTED)
            for address in self.states:
                self.states[address] = None
                emit(Detector(address, None))
            # open_connection has already registered the stream reader.
            writer.writelines(self._requests)
            await writer.drain()
            while True:
                reading = decode(await reader.readexactly(FRAME_SIZE))
                if reading is None or reading.address not in self.states:
                    continue
                if self.states[reading.address] != reading.occupied:
                    self.states[reading.address] = reading.occupied
                    emit(Detector(reading.address, reading.occupied))
        finally:
            writer.close()
            await writer.wait_closed()
