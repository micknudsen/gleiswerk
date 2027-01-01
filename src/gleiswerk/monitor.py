"""Show timestamped S88 state changes in the terminal."""

import argparse
import asyncio
from datetime import datetime
from ipaddress import ip_address

from gleiswerk.session import Connection, Detector, FeedbackSession


def _display(event: Connection | Detector) -> None:
    if isinstance(event, Detector):
        state = {True: "occupied", False: "free", None: "unknown"}[event.occupied]
        message = f"{event.address} {state}"
    else:
        message = str(event)
    print(datetime.now().astimezone().isoformat(), message, flush=True)


def main(argv: list[str] | None = None) -> int:
    """Monitor one CS3+ until interrupted or the connection ends."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("station", type=ip_address, metavar="IP")
    parser.add_argument("inputs", nargs="+", metavar="MODULE:INPUT")
    args = parser.parse_args(argv)
    try:
        session = FeedbackSession(args.inputs)
    except ValueError as error:
        parser.error(str(error))
    try:
        asyncio.run(session.listen(str(args.station), _display))
    except OSError, EOFError:
        _display(Connection.LOST)
        return 1
    except KeyboardInterrupt:
        pass
    return 0
