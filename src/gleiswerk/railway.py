"""Keep the active railway independent of any browser tab."""

from dataclasses import dataclass
from uuid import uuid4


@dataclass(frozen=True)
class Section:
    """Describe a track section in layout order."""

    name: str
    length_mm: int


@dataclass(frozen=True)
class Train:
    """Describe a complete coupled train."""

    name: str
    length_mm: int


@dataclass(frozen=True)
class World:
    """Keep the layout and its own roster together."""

    name: str
    sections: tuple[Section, ...]
    trains: tuple[Train, ...]


EXAMPLE = World(
    "A–B–C",
    (Section("A", 1500), Section("B", 900), Section("C", 1250)),
    (Train("InterCity 101", 1250),),
)


class Railway:
    """Hold the active world's in-memory operating state."""

    def __init__(self, world: World) -> None:
        """Open a world disconnected, with no known occupancy."""
        self.world = world
        self.warning: str | None = None
        self.assigned: str | None = None
        self.revision = uuid4().hex
        self.mode = "Disconnected"
        self.readings: list[bool | None] = [None] * len(world.sections)

    def start(self) -> None:
        """Start a new simulation with every detector free."""
        if self.mode != "Disconnected":
            raise ValueError("Stop the current operation first.")
        self.mode = "Simulation"
        self.readings = [False] * len(self.world.sections)

    def toggle(self, index: int) -> None:
        """Invert just one simulated detector by its position in track order."""
        self._require_simulation()
        if not 0 <= index < len(self.readings):
            raise ValueError("Unknown track section.")
        self._update(index, not self.readings[index])

    def _update(self, index: int, occupied: bool) -> None:
        self.readings[index] = occupied
        if self.assigned is not None and not self._one_group():
            reason = (
                "Occupied sections split"
                if any(self.readings)
                else "All detectors cleared"
            )
            self.warning = (
                f"Tracking suspended. {reason}. Check the train and confirm again."
            )
            self.assigned = None
        self.revision = uuid4().hex

    def stop(self) -> None:
        """Discard all simulated readings and disconnect."""
        self._require_simulation()
        self.mode = "Disconnected"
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
        positions = [i for i, reading in enumerate(self.readings) if reading]
        return bool(positions) and positions[-1] - positions[0] + 1 == len(positions)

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
        self.warning = None
        self.assigned = train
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
        self.assigned = None
        self.revision = uuid4().hex
