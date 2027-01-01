"""Isolate the native file chooser from the application's event loop."""

import json
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog


def desktop() -> str:
    """Run the native Save dialog on the chooser process's main thread."""
    root = tk.Tk()
    root.withdraw()
    try:
        return (
            filedialog.asksaveasfilename(
                parent=root,
                title="Save world",
                defaultextension=".gleiswerk",
                filetypes=[("Gleiswerk world", "*.gleiswerk")],
            )
            or ""
        )
    finally:
        root.destroy()


def choose() -> Path | None:
    """Return a local selection or None if the operator cancels."""
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            "import json; from gleiswerk.dialog import desktop; print(json.dumps(desktop()))",
        ],
        capture_output=True,
        check=True,
        text=True,
    )
    selected = json.loads(result.stdout)
    return Path(selected) if selected else None
