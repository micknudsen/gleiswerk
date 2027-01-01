"""Keep the active railway independent of any browser tab."""

from collections import deque
from dataclasses import dataclass
from datetime import datetime
from ipaddress import ip_address
from typing import Literal
from uuid import uuid4

from gleiswerk.feedback import Address


def _validate_measurement(name: str, length: int) -> None:
    if not name.strip():
        raise ValueError("Enter a nonempty name.")
    if type(length) is not int or length < 1:
        raise ValueError(f"{name} needs a positive whole length in millimetres.")


@dataclass(frozen=True)
class Section:
    """Describe a track section in layout order."""

    name: str
    length_mm: int
    s88: Address | None = None

    def __post_init__(self) -> None:
        """Validate the section name and measured length."""
        _validate_measurement(self.name, self.length_mm)


@dataclass(frozen=True)
class Train:
    """Describe a complete coupled train."""

    name: str
    length_mm: int

    def __post_init__(self) -> None:
        """Check the name and measured end-to-end train length."""
        _validate_measurement(self.name, self.length_mm)


@dataclass(frozen=True)
class World:
    """Keep the layout and its own roster together."""

    name: str
    sections: tuple[Section, ...]
    trains: tuple[Train, ...]
    topology: str = "open_line"
    cs3_ip: str | None = None

    def __post_init__(self) -> None:
        """Reject incomplete layouts and ambiguous section names."""
        if not self.name.strip() or not self.sections:
            raise ValueError("Enter a world name and at least one section.")
        if self.topology not in {"open_line", "closed_loop"}:
            raise ValueError("Choose an open line or closed loop.")
        if len({s.name.strip().casefold() for s in self.sections}) != len(
            self.sections
        ):
            raise ValueError("Section names must be unique.")
        if len({t.name.strip().casefold() for t in self.trains}) != len(self.trains):
            raise ValueError("Train names must be unique.")
        if self.cs3_ip is not None:
            ip_address(self.cs3_ip)
        wired = [s.s88 for s in self.sections if s.s88 is not None]
        if len(set(wired)) != len(wired):
            raise ValueError("Each S88 address must identify only one section.")


EXAMPLE = World(
    "A–B–C",
    (Section("A", 1500), Section("B", 900), Section("C", 1250)),
    (Train("InterCity 101", 1250),),
)


type Category = Literal[
    "CONNECTION", "SENSOR", "OPERATOR", "TRACKING", "WARNING", "ERROR"
]


@dataclass(frozen=True)
class Event:
    """Describe one observation or action in the active world."""

    number: int
    time: datetime
    category: Category
    message: str


class Railway:
    """Hold the active world's in-memory operating state."""

    def __init__(self, world: World) -> None:
        """Open a world disconnected, with no known occupancy."""
        self._use(world)
        self.events: deque[Event] = deque(maxlen=1000)
        self.warning: str | None = None
        self.assigned: str | None = None
        self.revision = uuid4().hex
        self.mode = "Disconnected"
        self.readings: list[bool | None] = [None] * len(world.sections)

    def _use(self, world: World) -> None:
        self.world = world
        self.lookup = {s.s88: s for s in world.sections if s.s88 is not None}

    @property
    def missing_connections(self) -> list[str]:
        """List every missing live setting without opening a connection."""
        missing = [] if self.world.cs3_ip else ["CS3+ IP address"]
        return missing + [s.name for s in self.world.sections if s.s88 is None]

    def _record(self, category: Category, message: str) -> None:
        number = self.events[-1].number + 1 if self.events else 1
        self.events.append(
            Event(number, datetime.now().astimezone(), category, message)
        )

    def clear_log(self) -> None:
        """Discard the active world's event history without changing operation."""
        self.events.clear()

    def fit(self, train: str) -> tuple[int, ...]:
        """Return signed spare millimetres in layout order for a registered train."""
        for member in self.world.trains:
            if member.name == train:
                return tuple(
                    s.length_mm - member.length_mm for s in self.world.sections
                )
        raise ValueError("Unknown train.")

    def configure(self, world: World, revision: str | None) -> None:
        """Apply a validated edit only to the reviewed disconnected world."""
        if self.mode != "Disconnected" or self.revision != revision:
            raise ValueError("Edit the current world only while disconnected.")
        self._use(world)
        self.readings = [None] * len(world.sections)
        self.revision = uuid4().hex

    def start(self) -> None:
        """Start a new simulation with every detector free."""
        if self.mode != "Disconnected":
            raise ValueError("Stop the current operation first.")
        self.mode = "Simulation"
        self._record("CONNECTION", "Simulation started")
        self.readings = [False] * len(self.world.sections)

    def toggle(self, index: int) -> None:
        """Invert just one simulated detector by its position in track order."""
        self._require_simulation()
        if not 0 <= index < len(self.readings):
            raise ValueError("Unknown track section.")
        self._update(index, not self.readings[index])

    def _update(self, index: int, occupied: bool) -> None:
        self.readings[index] = occupied
        state = "occupied" if occupied else "free"
        self._record("SENSOR", f"{self.world.sections[index].name} {state}")
        if self.assigned is not None and not self._one_group():
            reason = (
                f"Occupied sections split. {self._describe(self.readings)}"
                if any(self.readings)
                else "All detectors cleared"
            )
            self.warning = (
                f"Tracking suspended. {reason}. Check the train and confirm again."
            )
            self._record("WARNING", reason)
            self._record("TRACKING", f"Suspended tracking of {self.assigned}")
            self.assigned = None
        elif self.assigned is not None:
            self._record("TRACKING", f"{self.assigned} in {' + '.join(self.location)}")
        self.revision = uuid4().hex

    def stop(self) -> None:
        """Discard all simulated readings and disconnect."""
        self._require_simulation()
        self.mode = "Disconnected"
        self._record("CONNECTION", "Simulation stopped")
        self.warning = None
        self.readings = [None] * len(self.world.sections)
        self.assigned = None
        self.revision = uuid4().hex

    def _require_simulation(self) -> None:
        if self.mode != "Simulation":
            raise ValueError("Start simulation first.")

    @property
    def can_confirm(self) -> bool:
        """Require complete feedback and one nonempty consecutive group."""
        return self.assigned is None and self._one_group()

    @property
    def location(self) -> tuple[str, ...]:
        """Return every section still occupied by the confirmed train."""
        if self.assigned is None:
            return ()
        return tuple(
            section.name
            for section, occupied in zip(
                self.world.sections, self.readings, strict=True
            )
            if occupied
        )

    def _one_group(self) -> bool:
        if None in self.readings:
            return False
        previous = self.readings[-1] if self.world.topology == "closed_loop" else False
        groups = 0
        for reading in self.readings:
            if reading and not previous:
                groups += 1
            previous = reading
        # A completely occupied loop has no free-to-occupied transition.
        return any(self.readings) and groups <= 1

    def confirm(self, train: str, readings: list[bool | None], revision: str) -> None:
        """Assign a registered train to exactly the reviewed occupied group.

        Raises:
            ValueError: The review is stale or the assignment is unavailable.
        """
        if revision != self.revision or readings != self.readings:
            raise ValueError(
                f"Reviewed occupancy: {self._describe(readings)}. "
                f"Current occupancy: {self._describe(self.readings)}. Review again."
            )
        if not self.can_confirm or train not in {t.name for t in self.world.trains}:
            raise ValueError("Select a registered train and one occupied group.")
        self._record("OPERATOR", f"Confirmed {train}")
        action = "Resumed" if self.warning else "Started"
        self.warning = None
        self.assigned = train
        self._record(
            "TRACKING", f"{action} tracking {train} in {' + '.join(self.location)}"
        )
        self.revision = uuid4().hex

    def _describe(self, readings: list[bool | None]) -> str:
        labels = {None: "unknown", True: "occupied", False: "free"}
        return ", ".join(
            f"{section.name} {labels[value]}"
            for section, value in zip(self.world.sections, readings, strict=False)
        )

    def clear(self) -> None:
        """Remove the assignment while retaining detector readings."""
        if self.assigned is None:
            raise ValueError("No train is assigned.")
        self._record("OPERATOR", f"Cleared assignment of {self.assigned}")
        self.assigned = None
        self.revision = uuid4().hex
