"""Verify an installed Conda package from outside the source checkout."""

import hashlib
import json
import sys
import tomllib
from importlib.util import find_spec
from pathlib import Path

import gleiswerk


def main() -> None:
    """Check the interpreter, package digest, version and import location."""
    checkout = Path(__file__).resolve().parents[1]
    metadata = tomllib.loads((checkout / "pyproject.toml").read_text(encoding="utf-8"))
    module = Path(gleiswerk.__file__).resolve()
    prefix = Path(sys.prefix).resolve()
    print(sys.version, gleiswerk.__version__, module)
    assert sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 15)
    assert module.is_relative_to(prefix) and not module.is_relative_to(checkout)
    assert not Path.cwd().resolve().is_relative_to(checkout)

    assert find_spec("playwright") is None
    assert find_spec("pytest_playwright") is None
    (record,) = (prefix / "conda-meta").glob("gleiswerk-*.json")
    package = json.loads(record.read_text(encoding="utf-8"))
    assert package["version"] == gleiswerk.__version__ == metadata["project"]["version"]
    (artifact,) = Path(sys.argv[1]).glob("gleiswerk-*.conda")
    assert package["subdir"] == artifact.parent.name
    assert package["fn"] == artifact.name
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    assert package["sha256"] == digest
    print(artifact.name, digest)


if __name__ == "__main__":
    main()
