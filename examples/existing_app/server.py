"""An app that already exists: its own routes, sign-in, pages and styles.

The agent is one `mount` line. Run it from this folder:

    uvicorn server:server --port 8010
"""
import secrets
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from agent import app as agent
from data import INVOICES

HERE = Path(__file__).parent
SESSIONS: dict[str, str] = {}

server = FastAPI(title="Paperlane")


def current_user(request: Request) -> str | None:
    return SESSIONS.get(request.cookies.get("paperlane_session", ""))


@server.get("/")
def home(request: Request):
    if current_user(request) is None:  # a real app would show its sign-in page
        session = secrets.token_urlsafe(24)
        SESSIONS[session] = "asha"
        response = RedirectResponse("/")
        response.set_cookie("paperlane_session", session, httponly=True, samesite="lax")
        return response
    return FileResponse(HERE / "static" / "index.html")


@server.get("/api/invoices")
def invoices(request: Request):
    if current_user(request) is None:
        raise HTTPException(401)
    return INVOICES


server.mount("/agent", agent.endpoint(user=current_user))  # ← the agent, using this app's own sign-in
server.mount("/static", StaticFiles(directory=HERE / "static"))
