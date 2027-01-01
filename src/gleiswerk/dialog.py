"""Isolate the native file chooser from the application's event loop."""

import json
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog


def desktop(*, opening: bool = False) -> str:
    """Run the native file dialog on the chooser process's main thread."""
    root = tk.Tk()
    root.withdraw()
    try:
        if opening:
            return (
                filedialog.askopenfilename(
                    parent=root,
                    title="Open world",
                    filetypes=[("Gleiswerk world", "*.gleiswerk")],
                )
                or ""
            )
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


def choose(*, opening: bool = False) -> Path | None:
    """Return a local selection or None if the operator cancels."""
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            "import json, sys; from gleiswerk.dialog import desktop; "
            "print(json.dumps(desktop(opening=sys.argv[1] == 'open')))",
            "open" if opening else "save",
        ],
        capture_output=True,
        check=True,
        text=True,
    )
    selected = json.loads(result.stdout)
    return Path(selected) if selected else None
