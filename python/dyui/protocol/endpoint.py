"""The HTTP endpoint an existing app talks to (``App.endpoint()``).

``GET /`` is the agent's manifest, ``POST /`` takes one app → agent message and streams
the answer as Server-Sent Events, ``GET /dyui.js`` is the renderer.
"""
from __future__ import annotations

import inspect
from typing import TYPE_CHECKING, Any, Awaitable, Callable, Optional, Sequence

from starlette.applications import Starlette
from starlette.requests import Request as HTTPRequest
from starlette.responses import FileResponse, JSONResponse, Response
from starlette.routing import Route

from .messages import ProtocolError, Request, encode_sse, parse_request
from .schema import manifest
from .turn import ProtocolTurn, message_events, using

if TYPE_CHECKING:  # pragma: no cover
    from ..app import App

__all__ = ["create_endpoint"]

UserFn = Callable[[HTTPRequest], Any]

# Host apps' user ids get this prefix. DyUI's own page takes its user id from a cookie the
# browser controls, which can't hold a ":", so nobody can name themselves into these.
_USER_PREFIX = "app:"


def _error(exc: ProtocolError) -> JSONResponse:
    return JSONResponse({"error": exc.message, "code": exc.code}, status_code=exc.status)


def create_endpoint(app: "App", *, user: Optional[UserFn] = None, origins: Sequence[str] = ()) -> Any:
    """Build the ASGI app (see :meth:`dyui.App.endpoint`)."""
    from ..app import _ORIGIN
    from ..server import MAX_JSON_BYTES, STATIC_DIR, _authed, _BodyLimitMiddleware, _IdentityMiddleware, _sse, _uid

    if isinstance(origins, str):
        raise TypeError("origins must be a list of origins")
    allowed = frozenset(str(o).rstrip("/").lower() for o in origins)
    for origin in allowed:
        if "*" in origin or not _ORIGIN.fullmatch(origin):
            raise ValueError(f"origins: {origin!r} is not an origin like 'https://app.example.com'")

    async def who(request: HTTPRequest) -> str:
        if user is None:
            if not _authed(app, request):
                raise ProtocolError("Sign in first.", code="unauthorized", status=401)
            return _uid(request)
        found = user(request)
        if inspect.isawaitable(found):
            found = await found
        if found is True:  # e.g. "is signed in": everyone would share one user's conversations
            raise TypeError("endpoint(user=...) must return the user's id, not True")
        if found is None or found is False or str(found) == "":
            raise ProtocolError("Sign in first.", code="unauthorized", status=401)
        return _USER_PREFIX + str(found)

    async def owned(uid: str, thread_id: Optional[str]) -> Any:
        thread = await app.store.get_thread(thread_id) if thread_id else None
        if thread is None or thread.get("user_id") != uid:
            raise ProtocolError("Conversation not found.", code="not_found", status=404)
        return thread

    async def describe(request: HTTPRequest) -> Response:
        try:
            await who(request)
        except ProtocolError as exc:
            return _error(exc)
        return JSONResponse(manifest(app.title, app.description or "", app.catalog))

    async def receive_message(request: HTTPRequest) -> Response:
        try:
            uid = await who(request)
            try:
                body = await request.json()
            except (ValueError, RecursionError):
                raise ProtocolError("Invalid JSON.") from None
            req = parse_request(body)
            return stream(req, await plan(req, uid))
        except ProtocolError as exc:
            return _error(exc)

    async def plan(req: Request, uid: str) -> Callable[[ProtocolTurn], Awaitable[Any]]:
        """Check the request (so problems get a real 4xx) and return what to run."""
        if req.type == "message":
            if req.thread:
                await owned(uid, req.thread)

            async def message(turn: ProtocolTurn) -> None:
                turn.context = req.context
                await app.handle_chat(turn, uid, {"thread_id": req.thread, "message": {"text": req.text}})

            return message

        await owned(uid, req.thread)
        if req.type == "action":
            action = {"thread_id": req.thread, "message_id": req.surface, "component_id": req.id,
                      "action": req.action, "label": req.label, "data": req.data, "values": req.values}
            status, problem, _ = await app.check_action(uid, action)
            if status:
                code = {404: "not_found", 409: "already_answered"}.get(status, "unknown_action")
                raise ProtocolError(problem, code=code, status=status)
            claim = app.claim_action(action)  # no await since the check: a double click can't pass both
            if claim is None:
                raise ProtocolError("This has already been answered.", code="already_answered", status=409)

            async def act(turn: ProtocolTurn) -> None:
                await app.handle_action(turn, uid, action, claim=claim)

            return act

        async def resume(turn: ProtocolTurn) -> None:
            thread = await owned(uid, req.thread)
            turn.emit("thread", thread)
            for stored in await app.store.get_messages(thread["id"]):
                for event in message_events(stored, req.renderer, live=stored["id"] in app._live_messages):
                    turn.send(event)

        return resume

    def stream(req: Request, run: Callable[[ProtocolTurn], Awaitable[Any]]) -> Response:
        async def limited(turn: Any) -> None:
            with using(req.renderer):
                await run(turn)

        return _sse(app, limited, frame=lambda message: "".join(encode_sse([message])), last=None,
                    new_turn=lambda a, thread, queue: ProtocolTurn(a, thread, queue, req.renderer))

    async def renderer_js(request: HTTPRequest) -> Response:
        path = STATIC_DIR / "embed" / "dyui.js"
        if not path.is_file():
            return JSONResponse({"error": "The renderer isn't in this install. In a source checkout, run "
                                          "`cd web && npm install && npm run build:py`."}, status_code=404)
        return FileResponse(path, media_type="text/javascript", headers={"Cache-Control": "no-cache"})

    routes = [Route("/", describe, methods=["GET"]), Route("/", receive_message, methods=["POST"]),
              Route("/dyui.js", renderer_js, methods=["GET"])]
    inner: Any = _BodyLimitMiddleware(Starlette(routes=routes), lambda path: MAX_JSON_BYTES)
    if user is None:
        inner = _IdentityMiddleware(inner)
    return _Guard(inner, allowed)


class _Guard:
    """Pure-ASGI middleware: who may call the endpoint from a browser.

    The endpoint's own origin and the listed ones; everyone else's pages are refused,
    whether they'd bring the user's cookies or not. Servers (which send neither
    ``Origin`` nor ``Sec-Fetch-Site``) pass: ``user=`` is what identifies them.
    """

    def __init__(self, app: Any, origins: frozenset[str]) -> None:
        self.app = app
        self.origins = origins

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        from ..server import _allowed_hosts, _csrf_problem, _host_name, _send_json

        if scope["type"] == "lifespan":  # served on its own, not mounted
            while (await receive())["type"] != "lifespan.shutdown":
                await send({"type": "lifespan.startup.complete"})
            await send({"type": "lifespan.shutdown.complete"})
            return
        if scope["type"] != "http":
            return
        hosts = _allowed_hosts()
        if hosts and _host_name(scope) not in hosts:
            await _send_json(send, 421, {"error": "This host name is not allowed.", "code": "forbidden"})
            return
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers", [])}
        origin = headers.get("origin", "").lower()
        listed = origin in self.origins
        cors: list[tuple[bytes, bytes]] = [(b"vary", b"Origin")] if self.origins else []
        if listed:
            cors += [(b"access-control-allow-origin", headers["origin"].encode("latin-1")),
                     (b"access-control-allow-credentials", b"true")]
        method = scope.get("method")
        if method == "OPTIONS":
            if listed:
                cors += [(b"access-control-allow-methods", b"GET, POST"), (b"access-control-max-age", b"600"),
                         (b"access-control-allow-headers",
                          headers.get("access-control-request-headers", "content-type").encode("latin-1"))]
            await send({"type": "http.response.start", "status": 204 if listed else 403, "headers": cors})
            await send({"type": "http.response.body", "body": b""})
            return
        if method == "POST":
            if listed:  # the origin is fine; what's left to check is the content type
                checked = {**scope, "headers": [(k, v) for k, v in scope["headers"] if k not in (b"origin", b"sec-fetch-site")]}
            else:
                checked = scope
            problem = _csrf_problem(checked, scope.get("path", ""))
            if problem:
                await _send_json(send, problem[0], {"error": problem[1], "code": "forbidden" if problem[0] == 403 else "invalid_request"})
                return
        if scope.get("path", "").endswith("/dyui.js") and not listed:
            cors += [(b"access-control-allow-origin", b"*")]  # a public script, the same for everyone

        async def send_wrapper(message: Any) -> None:
            if message["type"] == "http.response.start":
                present = {k.lower() for k, _ in message.get("headers", [])}
                extra = [(k, v) for k, v in ((b"x-content-type-options", b"nosniff"), (b"cache-control", b"no-store"))
                         if k not in present]
                message = {**message, "headers": [*message.get("headers", []), *cors, *extra]}
            await send(message)

        await self.app(scope, receive, send_wrapper)
