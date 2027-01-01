"""Serve the local railway application on a private loopback port."""

import argparse
import socket
import webbrowser
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from gleiswerk.railway import EXAMPLE, Railway


def create_app() -> FastAPI:
    """Create an independent operator session for one running application."""
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "testserver"])
    railway: Railway | None = None

    @app.get("/api/state")
    async def state() -> dict[str, object]:
        if railway is None:
            return {"world": None}
        return {
            "world": railway.world,
            "mode": railway.mode,
            "readings": railway.readings,
        }

    @app.post("/api/example")
    async def example() -> dict[str, object]:
        nonlocal railway
        if railway is not None:
            raise HTTPException(409, "A world is already open.")
        railway = Railway(EXAMPLE)
        return await state()

    assets = Path(__file__).with_name("static")
    app.mount("/", StaticFiles(directory=assets, html=True))
    return app


def main(argv: list[str] | None = None) -> None:
    """Open the browser on an available port and run until interrupted."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-browser", action="store_true", help="Only print the URL")
    args = parser.parse_args(argv)
    with socket.create_server(("127.0.0.1", 0)) as listener:
        url = f"http://127.0.0.1:{listener.getsockname()[1]}/"
        server = uvicorn.Server(uvicorn.Config(create_app(), log_level="warning"))
        print(url, flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        server.run(sockets=[listener])
