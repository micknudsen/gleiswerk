"""Serve the local railway application on a private loopback port."""

import argparse
import asyncio
import socket
import subprocess
import webbrowser
from contextlib import suppress
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Literal
from uuid import uuid4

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

    def world(self, trains: tuple[Train, ...] = ()) -> World:
        return World(
            self.name,
            tuple(s.section() for s in self.sections),
            trains,
            self.topology,
            self.cs3_ip,
        )


@dataclass(frozen=True)
class _Candidate:
    world: World | None
    path: Path | None = None
    new: bool = False


@dataclass(frozen=True)
class _Pending:
    ticket: str
    reviewed: World
    candidate: _Candidate


type _Action = Literal["close", "open", "new", "example"]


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
    app.post("/api/switch/{action}")(session.switch)
    app.post("/api/decision/{ticket}/{choice}")(session.decide)
    assets = Path(__file__).with_name("static")
    app.mount("/", StaticFiles(directory=assets, html=True))
    return app


async def _conflict(_request: object, error: Exception) -> JSONResponse:
    return JSONResponse({"detail": str(error)}, status_code=409)


class _Session:
    def __init__(self, path: Path | None) -> None:
        self.pending: _Pending | None = None
        self.identity = uuid4().hex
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
            "identity": self.identity,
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
        self._replace(_Candidate(EXAMPLE))

    def _replace(self, candidate: _Candidate) -> None:
        self.railway = Railway(candidate.world) if candidate.world else None
        self.path = candidate.path
        self.saved = None if candidate.new else candidate.world
        self.identity = uuid4().hex
        self.pending = None
        self.publish()

    async def _candidate(
        self, action: _Action, edit: _Layout | None
    ) -> _Candidate | None:
        if action == "close":
            return _Candidate(None)
        if action == "example":
            return _Candidate(EXAMPLE)
        if action == "new":
            if edit is None:
                raise ValueError("Enter the new layout first.")
            return _Candidate(edit.world(), new=True)
        try:
            path = await asyncio.to_thread(choose, opening=True)
        except (OSError, subprocess.CalledProcessError) as error:
            raise ValueError(f"Could not open chooser: {error}") from error
        if path is None:
            return None
        return _Candidate(read_world(path), path)

    async def switch(
        self, action: _Action, edit: _Layout | None = None
    ) -> bool | dict[str, str]:
        async with self.files:
            candidate = await self._candidate(action, edit)
            if candidate is None:
                return False
            if self.railway and self.railway.world != self.saved:
                self.pending = _Pending(uuid4().hex, self.railway.world, candidate)
                return {"decision": self.pending.ticket}
            self._replace(candidate)
            return True

    async def decide(
        self, ticket: str, choice: Literal["cancel", "discard", "save"]
    ) -> bool:
        async with self.files:
            pending = self.pending
            if (
                pending is None
                or ticket != pending.ticket
                or self.active().world is not pending.reviewed
            ):
                raise ValueError("The active world changed. Try again.")
            self.pending = None
            if choice == "cancel":
                return False
            candidate = pending.candidate
            if choice == "save":
                if not await self._write(False):
                    return False
                # Opening the same file after saving must include the new edits.
                assert self.path is not None
                if candidate.path and candidate.path.resolve() == self.path.resolve():
                    candidate = _Candidate(self.saved, candidate.path)
            self._replace(candidate)
            return True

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
        self.pending = None
        self.publish()
        return True

    async def roster(self, edit: _Roster) -> None:
        railway = self.active()
        trains = tuple(Train(t.name, t.length_mm) for t in edit.trains)
        railway.configure(replace(railway.world, trains=trains), edit.revision)
        self.publish()

    async def layout(self, edit: _Layout) -> None:
        if self.railway is None:
            if edit.revision is not None:
                raise ValueError("The edited world has closed.")
            self._replace(_Candidate(edit.world(), new=True))
        else:
            world = edit.world(self.railway.world.trains)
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
