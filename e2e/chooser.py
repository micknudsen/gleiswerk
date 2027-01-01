"""Start the installed entry point with scripted desktop selections."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

from gleiswerk.web import main

if __name__ == "__main__":
    choices = (Path(value) if value else None for value in json.loads(sys.argv[1]))
    with patch("gleiswerk.web.choose", side_effect=choices):
        main(sys.argv[2:])
