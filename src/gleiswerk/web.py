"""Serve the local railway application on a private loopback port."""

import argparse
import asyncio
import socket
import subprocess
import webbrowser
from contextlib import suppress
from dataclasses import replace
from pathlib import Path

import uvicorn
from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StrictBool, StrictInt
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.requests import HTTPConnection

from gleiswerk.dialog import choose
from gleiswerk.feedback import Address
from gleiswerk.files import read_world, write_world
from gleiswerk.railway import EXAMPLE, Railway, Section, Train, World


class _Measurement(BaseModel):
    name: str
    length_mm: StrictInt


class _Roster(BaseModel):
    trains: list[_Measurement]
    revision: str


class _Pair(BaseModel):
    module: StrictInt
    input: StrictInt


class _Section(_Measurement):
    s88: _Pair | None = None

    def section(self) -> Section:
        address = Address(self.s88.module, self.s88.input) if self.s88 else None
        return Section(self.name, self.length_mm, address)


class _Layout(BaseModel):
    name: str
    topology: str
    sections: list[_Section]
    cs3_ip: str | None = None
    revision: str | None = None


class _Review(BaseModel):
    train: str
    readings: list[StrictBool | None]
    revision: str


def _local_interface(connection: HTTPConnection) -> None:
    origin = connection.headers.get("origin")
    if origin is not None and origin != "http://" + connection.headers["host"]:
        raise HTTPException(403, "Use the local railway interface.")


def create_app(path: Path | None = None) -> FastAPI:
    """Create an independent operator session for one running application."""
    app = FastAPI(
        dependencies=[Depends(_local_interface)],
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "testserver"])
    session = _Session(path)
    app.add_exception_handler(ValueError, _conflict)
    app.get("/api/state")(session.snapshot)
    app.websocket("/api/updates")(session.updates)
    app.post("/api/example")(session.example)
    app.post("/api/simulation/start")(session.start)
    app.post("/api/simulation/stop")(session.stop)
    app.post("/api/toggle/{index}")(session.toggle)
    app.post("/api/confirm")(session.confirm)
    app.post("/api/clear")(session.clear)
    app.post("/api/events/clear")(session.clear_log)
    app.post("/api/layout")(session.layout)
    app.post("/api/roster")(session.roster)
    app.post("/api/save")(session.save)
    assets = Path(__file__).with_name("static")
    app.mount("/", StaticFiles(directory=assets, html=True))
    return app


async def _conflict(_request: object, error: Exception) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=409)


class _Session:
    def __init__(self, path: Path | None) -> None:
        self.path = path
        self.railway = Railway(read_world(path)) if path is not None else None
        self.saved = self.railway.world if self.railway else None
        self.files = asyncio.Lock()
        self.listeners: set[asyncio.Event] = set()

    def active(self) -> Railway:
        if self.railway is None:
            raise HTTPException(409, "Open a world first.")
        return self.railway

    async def snapshot(self) -> dict[str, object]:
        if self.railway is None:
            return {"world": None}
        return {
            "world": self.railway.world,
            "dirty": self.railway.world != self.saved,
            "filename": self.path.name if self.path else None,
            "missing": self.railway.missing_connections,
            "fits": [self.railway.fit(t.name) for t in self.railway.world.trains],
            "mode": self.railway.mode,
            "can_confirm": self.railway.can_confirm,
            "revision": self.railway.revision,
            "assigned": self.railway.assigned,
            "location": self.railway.location,
            "events": jsonable_encoder(list(self.railway.events)),
            "warning": self.railway.warning,
            "readings": self.railway.readings,
        }

    def publish(self) -> None:
        for event in self.listeners:
            event.set()

    async def updates(self, socket: WebSocket) -> None:
        await socket.accept()
        changed = asyncio.Event()
        self.listeners.add(changed)

        async def send() -> None:
            while True:
                changed.clear()
                await socket.send_json(jsonable_encoder(await self.snapshot()))
                await changed.wait()

        sender = asyncio.create_task(send())
        try:
            async for _ in socket.iter_text():
                changed.set()
        finally:
            self.listeners.remove(changed)
            sender.cancel()
            with suppress(asyncio.CancelledError, WebSocketDisconnect):
                await sender

    async def example(self) -> None:
        if self.railway is not None:
            raise HTTPException(409, "A world is already open.")
        self.railway = Railway(EXAMPLE)
        self.saved = EXAMPLE
        self.publish()

    async def save(self, as_copy: bool = False) -> bool:
        async with self.files:
            return await self._write(as_copy)

    async def _write(self, as_copy: bool) -> bool:
        railway = self.active()
        world = railway.world
        try:
            path = self.path
            if as_copy or path is None:
                path = await asyncio.to_thread(choose)
            if path is None:
                return False
            if world != railway.world:
                raise ValueError("The world changed. Review it before saving.")
            write_world(world, path)
        except (OSError, subprocess.CalledProcessError) as error:
            raise ValueError(f"Could not save world: {error}") from error
        self.path = path
        self.saved = world
        self.publish()
        return True

    async def roster(self, edit: _Roster) -> None:
        railway = self.active()
        trains = tuple(Train(t.name, t.length_mm) for t in edit.trains)
        railway.configure(replace(railway.world, trains=trains), edit.revision)
        self.publish()

    async def layout(self, edit: _Layout) -> None:
        world = World(
            edit.name,
            tuple(s.section() for s in edit.sections),
            self.railway.world.trains if self.railway else (),
            edit.topology,
            edit.cs3_ip,
        )
        if self.railway is None:
            self.railway = Railway(world)
        else:
            self.railway.configure(world, edit.revision)
        self.publish()

    async def start(self) -> None:
        self.active().start()
        self.publish()

    async def stop(self) -> None:
        self.active().stop()
        self.publish()

    async def confirm(self, review: _Review) -> None:
        self.active().confirm(review.train, review.readings, review.revision)
        self.publish()

    async def clear_log(self) -> None:
        self.active().clear_log()
        self.publish()

    async def clear(self) -> None:
        self.active().clear()
        self.publish()

    async def toggle(self, index: int) -> None:
        self.active().toggle(index)
        self.publish()


def main(argv: list[str] | None = None) -> None:
    """Open the browser on an available port and run until interrupted."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-browser", action="store_true", help="Only print the URL")
    parser.add_argument("world", type=Path, nargs="?")
    args = parser.parse_args(argv)
    try:
        app = create_app(args.world)
    except ValueError as error:
        parser.error(str(error))
    with socket.create_server(("127.0.0.1", 0)) as listener:
        url = f"http://127.0.0.1:{listener.getsockname()[1]}/"
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
        print(url, flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        server.run(sockets=[listener])
