"""Keep the active railway independent of any browser tab."""

from dataclasses import dataclass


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
        self.readings[index] = not self.readings[index]

    def stop(self) -> None:
        """Discard all simulated readings and disconnect."""
        self._require_simulation()
        self.mode = "Disconnected"
        self.readings = [None] * len(self.world.sections)

    def _require_simulation(self) -> None:
        if self.mode != "Simulation":
            raise ValueError("Start simulation first.")
