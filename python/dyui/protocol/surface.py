"""``Surface``: one answer on the wire, for backends that don't use ``dyui.App``."""
from __future__ import annotations

import time
from typing import Any, Mapping, Optional

from pydantic import ValidationError

from ..chat import Action, find_node, is_forged, top_level_node, trusted_action_data
from ..data import DataSets
from ..genui import Catalog, catalog as builtin_catalog
from ..ui.base import REF_KEY, format_errors, new_id, validate_component
from ..ui.registry import builtin
from .messages import _ID, ProtocolError, Renderer, Request, parse_request
from .turn import ProtocolTurn

__all__ = ["Surface"]


class _Host:
    """The little of ``App`` a turn needs."""

    def __init__(self, catalog: Catalog, data: DataSets) -> None:
        self.untrusted_catalog = catalog
        self._data = data
        self.numbers = data.numbers

    def data_of(self, thread_id: str) -> DataSets:
        return self._data


class _Outbox(list):
    put_nowait = list.append


class Surface:
    """Builds the protocol messages of one answer.

    Use it when your backend already has its own routes, storage and model calls, and
    you only want DyUI's components on the wire. Every method returns the messages to
    send, in order. Nothing here does I/O.

    Args:
        id: The surface id (default: a fresh one).
        catalog: The components a *model* may use (default: every built-in). Pass the
            same catalog's ``prompt()`` to your model.
        renderer: What the app can draw (``Request.renderer``).
        data: The rows that model-written components may refer to
            (``dyui.DataSets("python")``, then ``.add("sales", rows)``). Pass the same
            object to your model's ``prompt(data=...)``.

    Example:
        >>> from dyui import ui
        >>> from dyui.protocol import Surface
        >>> s = Surface("s1")
        >>> [m["type"] for m in s.add(ui.Stat("Revenue", "$48k")) + s.done()]
        ['open', 'ui', 'done']
    """

    def __init__(self, id: Optional[str] = None, *, catalog: Optional[Catalog] = None,
                 renderer: Renderer = Renderer(), data: Optional[DataSets] = None) -> None:
        self.data = data if data is not None else DataSets("model")
        cat = catalog if catalog is not None else builtin_catalog()
        if renderer.components is not None:
            cat = cat.without(*(c for c in cat if c.__dyui__.builtin and c.__dyui__.name not in renderer.components))
        self.catalog = cat
        self._out = _Outbox()
        self._turn = ProtocolTurn(_Host(cat, self.data), {"id": ""}, self._out, renderer)
        if id is not None and not _ID.fullmatch(id):
            raise ValueError("a surface id may hold letters, digits and _ . : - (at most 128)")
        self._id = id or new_id("s")

    @property
    def id(self) -> str:
        """The surface id."""
        return self._id

    def _take(self) -> list[dict[str, Any]]:
        out = list(self._out)
        self._out.clear()
        return out

    def _open(self) -> dict[str, Any]:
        turn = self._turn
        if turn.message is None:
            turn.ensure_message()
            turn.message["id"] = self._id  # type: ignore[index]
            self._out[-1]["surface"] = self._id
        return turn.message  # type: ignore[return-value]

    def add(self, *items: Any) -> list[dict[str, Any]]:
        """Add text, components or ``dyui.Reasoning`` to the answer.

        Strings are read as model output: feed the chunks your model streams, and the
        fenced ``dyui`` blocks in them become components while they're being written.
        A component with the ``id`` of an earlier one replaces it.
        """
        self._open()
        for item in items:
            self._turn.add(item)
        return self._take()

    def patch(self, id: str, **props: Any) -> list[dict[str, Any]]:
        """Change some props of a built-in component already shown (``None`` clears one).

        Raises:
            ProtocolError: If there's no such component, or the new props don't fit it.
        """
        node = find_node(self._open()["parts"], id)
        cls = builtin(node["ui"]) if node else None
        if node is None or cls is None:
            raise ProtocolError(f"no component {id!r} on this surface", code="not_found", status=404)
        if "__component__" in node["props"]:
            raise ProtocolError("custom components can't be patched; add the component again with the same id")
        unknown = [k for k in props if k not in cls.model_fields or k == "children"]
        if unknown:
            raise ProtocolError(f"{node['ui']} has no prop {unknown[0]!r} to patch")
        if node["ui"] == "stat" and "delta" in props:
            props.setdefault("trend", None)  # a new delta means a newly inferred trend
        if node["props"].pop(REF_KEY, None) and "source" in node["props"]:
            props.setdefault("source", None)  # your values now, not the ones it describes
        current = {k: v for k, v in node["props"].items() if not k.startswith("__")}
        merged = {k: v for k, v in {**current, **props}.items() if v is not None}
        try:
            fresh = validate_component(cls, merged, {"catalog": self.catalog, "python": True}).to_node(id)["props"]
        except ValidationError as exc:
            raise ProtocolError(f"invalid props for {node['ui']}: {format_errors(exc)}") from None
        dropped = [k for k, v in props.items() if v is not None and k not in fresh]
        if dropped:
            raise ProtocolError(f"invalid value for {node['ui']}.{dropped[0]}")
        change = {k: fresh.get(k) for k in props}
        for key, value in change.items():
            if value is None:
                node["props"].pop(key, None)
            else:
                node["props"][key] = value
        self._turn.send({"type": "patch", "surface": self._id, "id": id, "props": change})
        return self._take()

    def remove(self, id: str) -> list[dict[str, Any]]:
        """Take a top-level component off the surface."""
        message = self._open()
        kept = [p for p in message["parts"] if not (p["type"] == "ui" and p["node"]["id"] == id)]
        if len(kept) == len(message["parts"]):
            raise ProtocolError(f"no component {id!r} on this surface", code="not_found", status=404)
        message["parts"][:] = kept
        self._turn.send({"type": "remove", "surface": self._id, "id": id})
        return self._take()

    def done(self, status: str = "done") -> list[dict[str, Any]]:
        """Say the answer is complete (``"done"``, ``"cancelled"`` or ``"error"``).

        The surface stays usable: you can still patch, remove or replace components.
        """
        if status not in ("done", "cancelled", "error"):
            raise ValueError(f"unknown status {status!r}")
        message = self._open()
        self._turn._flush_parser()
        self._turn._close_reasoning()
        message["status"] = status
        self._turn.emit("message_end", {"id": self._id, "status": status,
                                        "duration_ms": int((time.monotonic() - self._turn._started) * 1000)})
        return self._take()

    def delete(self) -> list[dict[str, Any]]:
        """Take the whole surface off the screen."""
        self._turn.message = None
        return [{"type": "delete", "surface": self._id}]

    def error(self, message: str, code: str = "agent_error") -> list[dict[str, Any]]:
        """Show an error on the surface. Don't put exception text in it: users see it."""
        return [{"type": "error", "surface": self._id, "code": code, "message": message}]

    def action(self, request: "Request | Mapping[str, Any]") -> tuple[Action, list[dict[str, Any]]]:
        """Check an ``action`` message against what this surface really shows.

        The action must be one the component declared, and its ``data`` comes from the
        server's copy, not from the browser. A component answers once.

        Returns:
            The action, and the messages that mark the component as answered.

        Raises:
            ProtocolError: For a forged, unknown or repeated action.
        """
        req = request if isinstance(request, Request) else parse_request(dict(request))
        parts = self._open()["parts"]
        node = find_node(parts, req.id) if req.type == "action" and req.surface == self._id else None
        data = trusted_action_data(node, req.action, req.data) if node else None
        if node is None or is_forged(data):
            raise ProtocolError("Unknown action.", code="unknown_action")
        if node["props"].get("__resolved__") is not None:
            raise ProtocolError("This has already been answered.", code="already_answered", status=409)
        top = top_level_node(parts, req.id) or node
        self._turn.resolve(req.id, {"label": req.label, "values": req.values})
        action = Action(name=req.action, data=data, values=req.values, label=req.label, message_id=self._id,
                        component_id=req.id, from_model="model" in (top.get("origin"), node.get("origin")))
        return action, self._take()

    # ------------------------------------------------------------ keeping it
    def dump(self) -> dict[str, Any]:
        """The surface as JSON, to store between requests. Keep it on the server: it holds
        the data your action checks rely on."""
        message = self._open()
        return {"id": self._id, "parts": message["parts"], "status": message["status"]}

    @classmethod
    def load(cls, state: Mapping[str, Any], *, catalog: Optional[Catalog] = None,
             renderer: Renderer = Renderer(), data: Optional[DataSets] = None) -> "Surface":
        """Bring back a surface saved with :meth:`dump`."""
        surface = cls(state["id"], catalog=catalog, renderer=renderer, data=data)
        message = surface._open()
        message["parts"], message["status"] = list(state["parts"]), state.get("status", "done")
        surface._out.clear()  # the app already has it
        return surface
