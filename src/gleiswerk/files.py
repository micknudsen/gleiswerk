"""Read and write portable version 1 world configurations."""

import json
from dataclasses import asdict
from ipaddress import ip_address
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    ValidationInfo,
    field_validator,
)

from gleiswerk.feedback import Address
from gleiswerk.railway import Section, Train, World


class _Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class _Pair(_Record):
    module: Annotated[int, Field(gt=0)]
    input: Annotated[int, Field(ge=1, le=16)]


class _Named(_Record):
    name: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str, info: ValidationInfo) -> str:
        key = value.strip().casefold()
        if not key:
            raise ValueError("A name is required")
        assert info.context is not None
        seen = info.context.setdefault(cls, set())
        if key in seen:
            raise ValueError(f"Duplicate name {value}")
        seen.add(key)
        return value


class _Train(_Named):
    length_mm: Annotated[int, Field(gt=0)]


class _Section(_Train):
    s88: _Pair | None = None

    @field_validator("s88")
    @classmethod
    def validate_pair(cls, value: _Pair | None, info: ValidationInfo) -> _Pair:
        if value is None:
            raise ValueError("Omit unwired S88 pairs")
        address = Address(value.module, value.input)
        assert info.context is not None
        seen = info.context.setdefault(Address, set())
        if address in seen:
            raise ValueError(f"Duplicate S88 address {address}")
        seen.add(address)
        return value


class _Layout(_Record):
    topology: Literal["open_line", "closed_loop"]
    sections: Annotated[list[_Section], Field(min_length=1)]


class _Document(_Named):
    format_version: Annotated[int, Field(ge=1, le=1)]
    cs3_ip: str | None = None
    layout: _Layout
    trains: list[_Train]

    @field_validator("cs3_ip")
    @classmethod
    def validate_ip(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Omit an unconfigured station address")
        ip_address(value)
        return value

    def world(self) -> World:
        return World(
            self.name,
            tuple(
                Section(
                    s.name,
                    s.length_mm,
                    Address(s.s88.module, s.s88.input) if s.s88 else None,
                )
                for s in self.layout.sections
            ),
            tuple(Train(t.name, t.length_mm) for t in self.trains),
            self.layout.topology,
            self.cs3_ip,
        )


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Repeated JSON property")
    return data


def read_world(path: Path) -> World:
    """Load a complete UTF-8 configuration without changing a running railway.

    Raises:
        ValueError: The file is unreadable, malformed or invalid.
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
        return _Document.model_validate(data, context={}).world()
    except ValidationError as error:
        problems = [
            ".".join(map(str, item["loc"])) + ": " + item["msg"]
            for item in error.errors()
        ]
        raise ValueError(f"{path}: " + "; ".join(problems)) from error
    except (OSError, ValueError, RecursionError) as error:
        raise ValueError(f"{path}: {error}") from error


def dumps_world(world: World) -> str:
    """Serialize only the portable configuration as indented version 1 JSON."""
    sections = [
        {key: value for key, value in asdict(section).items() if value is not None}
        for section in world.sections
    ]
    data: dict[str, object] = {
        "format_version": 1,
        "name": world.name,
        "layout": {"topology": world.topology, "sections": sections},
        "trains": [asdict(train) for train in world.trains],
    }
    if world.cs3_ip is not None:
        data["cs3_ip"] = world.cs3_ip
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def write_world(world: World, path: Path) -> None:
    """Replace the destination only after a complete configuration write.

    Raises:
        ValueError: The destination lacks the world extension.
        OSError: The file could not be written or replaced.
    """
    if path.suffix.lower() != ".gleiswerk":
        raise ValueError("Choose a filename ending in .gleiswerk")
    data = dumps_world(world)
    with NamedTemporaryFile(
        dir=path.parent, mode="w", encoding="utf-8", delete=False
    ) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(data)
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
