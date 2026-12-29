"""Turns DyUI's internal events into protocol messages."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any, Iterator, Mapping, Optional

from ..chat import Turn
from .messages import VERSION, Renderer, wire_node

__all__ = ["ProtocolTurn", "drawable", "message_events", "using"]

# Each update of a reasoning block resends its text, so updates get rarer as it grows.
_THINK_EVERY = 160  # characters

_RENDERER: ContextVar[Optional[Renderer]] = ContextVar("dyui_renderer", default=None)


@contextmanager
def using(renderer: Renderer) -> Iterator[None]:
    """Limit the app's catalogs to what ``renderer`` draws, for the current task."""
    token = _RENDERER.set(renderer)
    try:
        yield
    finally:
        _RENDERER.reset(token)


def drawable(components: list[Any]) -> list[Any]:
    """The component classes the current renderer can draw (all of them outside the protocol)."""
    renderer = _RENDERER.get()
    if renderer is None or renderer.components is None:
        return components
    return [c for c in components if c.__dyui__.name in renderer.components]


def _step_node(step: Mapping[str, Any]) -> dict[str, Any]:
    props = {k: step[k] for k in ("title", "status", "type", "input", "output", "duration_ms") if step.get(k) is not None}
    return {"id": step["id"], "ui": "step", "props": props, "status": "done"}


def _reasoning_node(message_id: str, index: int, part: Mapping[str, Any], status: str) -> dict[str, Any]:
    props = {k: part[k] for k in ("text", "duration_ms") if part.get(k) is not None}
    return {"id": f"{message_id}-think-{index}", "ui": "reasoning", "props": props, "status": status, "origin": "model"}


def _part_event(message_id: str, index: int, part: Mapping[str, Any], native: frozenset[str]) -> Optional[dict[str, Any]]:
    kind = part.get("type")
    if kind == "text":
        return {"type": "text", "surface": message_id, "delta": part.get("text", "")} if part.get("text") else None
    if kind == "ui":
        node = wire_node(part["node"], native)
    elif kind == "step":
        node = _step_node(part["step"])
    elif kind == "reasoning":
        node = _reasoning_node(message_id, index, part, "done")
    else:
        return None  # files aren't part of the protocol
    return {"type": "ui", "surface": message_id, "node": node}


def message_events(message: Mapping[str, Any], renderer: Renderer, *, live: bool = False) -> Iterator[dict[str, Any]]:
    """A stored message as protocol messages (to resume a conversation)."""
    sid = message["id"]
    yield {"type": "open", "protocol": VERSION, "surface": sid, "role": message.get("role", "assistant")}
    for index, part in enumerate(message.get("parts") or []):
        event = _part_event(sid, index, part, renderer.native)
        if event:
            yield event
    status = message.get("status") or "done"
    if status == "streaming":
        if live:
            return
        status = "cancelled"
    yield {"type": "done", "surface": sid, "status": status}


class ProtocolTurn(Turn):
    """A turn whose queue carries protocol messages instead of DyUI's own SSE events."""

    def __init__(self, app: Any, thread: dict[str, Any], queue: Any, renderer: Renderer = Renderer()) -> None:
        super().__init__(app, thread, queue)
        self.renderer = renderer
        self._think: Optional[tuple[int, int]] = None  # (part index, characters sent)

    def send(self, message: dict[str, Any]) -> None:
        self.queue.put_nowait(message)

    def _reasoned(self, *, final: bool) -> None:
        """Send the open reasoning block (it grows; ``final`` closes it)."""
        if self.message is None:
            return
        parts = self.message["parts"]
        if self._think is None:
            self._think = (len(parts) - 1, 0)
        index, sent = self._think
        part = parts[index]
        if final or sent == 0 or len(part["text"]) - sent >= max(_THINK_EVERY, sent // 8):
            self._think = (index, len(part["text"]))
            self.send({"type": "ui", "surface": self.message["id"],
                       "node": _reasoning_node(self.message["id"], index, part, "done" if final else "streaming")})
        if final:
            self._think = None

    def emit(self, event: str, data: Any) -> None:
        if event == "reasoning":
            # a new thinking round starts a new part: close the previous one first
            if self._think is not None and self.message is not None and self._think[0] != len(self.message["parts"]) - 1:
                self._reasoned(final=True)
            self._reasoned(final=False)
            return
        if self._think is not None:
            self._reasoned(final=True)
        if event == "text":
            self.send({"type": "text", "surface": data["message_id"], "delta": data["delta"]})
        elif event == "ui":
            self.send({"type": "ui", "surface": data["message_id"], "node": wire_node(data["node"], self.renderer.native)})
        elif event == "step":
            self.send({"type": "ui", "surface": data["message_id"], "node": _step_node(data["step"])})
        elif event == "message_start":
            self.send({"type": "open", "protocol": VERSION, "surface": data["id"], "role": "assistant"})
        elif event == "message_end":
            self.send({"type": "done", "surface": data["id"], "status": data["status"]})
        elif event == "user_message":
            for message in message_events(data, self.renderer):
                self.send(message)
        elif event == "thread":
            self.send({"type": "thread", "protocol": VERSION, "thread": data["id"], "title": data.get("title") or ""})
        elif event == "title":
            self.send({"type": "thread", "protocol": VERSION, "thread": data["thread_id"], "title": data["title"]})
        elif event == "error":
            out = {"type": "error", "code": "agent_error", "message": data["message"]}
            if data.get("message_id"):
                out["surface"] = data["message_id"]
            self.send(out)
