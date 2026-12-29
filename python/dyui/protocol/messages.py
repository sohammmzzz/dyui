"""Protocol messages: building, checking and encoding them.

Everything that crosses the wire is a small JSON object with a ``type``. This module
has no server or transport in it, so it works in any Python backend.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Iterable, Iterator, Mapping, Optional

from .._jsonsafe import finite, too_deep
from ..ui.base import NATIVE_KEY

__all__ = [
    "VERSION", "ProtocolError", "Renderer", "Request", "parse_request", "wire_node", "encode_sse", "encode_jsonl",
]

VERSION = "1.0"
"""The protocol version this package speaks. Minor versions only add things."""

_ID = re.compile(r"[A-Za-z0-9_.:-]{1,128}")
_MAX_TEXT = 200_000
_MAX_NAMES = 500
_RESOLVED = "__resolved__"
_NAME = "__component__"


class ProtocolError(ValueError):
    """A request that breaks the protocol.

    Attributes:
        code: Machine-readable reason (``invalid_request``, ``unsupported_version``,
            ``not_found``, ``unknown_action``, ``already_answered``…).
        status: The HTTP status the endpoint answers with.
    """

    def __init__(self, message: str, *, code: str = "invalid_request", status: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status = status


@dataclass(frozen=True)
class Renderer:
    """What the app on the other end can draw.

    Attributes:
        components: The built-in components it draws (``None``: all of them).
        native: Your custom components it draws itself. Only classes with
            ``native = True`` are ever sent that way.
    """

    components: Optional[frozenset[str]] = None
    native: frozenset[str] = frozenset()


@dataclass
class Request:
    """A checked app → agent message.

    ``type`` is ``"message"``, ``"action"`` or ``"resume"``; the other fields are
    empty where they don't apply.
    """

    type: str
    thread: Optional[str] = None
    renderer: Renderer = field(default_factory=Renderer)
    text: str = ""
    context: dict[str, Any] = field(default_factory=dict)
    surface: str = ""
    id: str = ""
    action: str = ""
    label: str = ""
    data: dict[str, Any] = field(default_factory=dict)
    values: dict[str, Any] = field(default_factory=dict)


def _ident(body: Mapping[str, Any], key: str) -> str:
    value = body.get(key)
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ProtocolError(f'"{key}" must be an id')
    return value


def _node_id(body: Mapping[str, Any]) -> str:
    # component ids can be yours (``ui.Card(..., id="Q3 totals")``), so any short text goes
    value = body.get("id")
    if not isinstance(value, str) or not 0 < len(value) <= 200:
        raise ProtocolError('"id" must be a component id')
    return value


def _object(body: Mapping[str, Any], key: str) -> dict[str, Any]:
    value = body.get(key)
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ProtocolError(f'"{key}" must be an object')
    if too_deep(value):
        raise ProtocolError(f'"{key}" is nested too deeply')
    return value


def _names(body: Mapping[str, Any], key: str) -> Optional[frozenset[str]]:
    value = body.get(key)
    if value is None:
        return None
    if not isinstance(value, list) or len(value) > _MAX_NAMES or not all(isinstance(v, str) for v in value):
        raise ProtocolError(f'"renderer.{key}" must be a list of component names')
    return frozenset(value)


def parse_request(body: Any) -> Request:
    """Check one app → agent message.

    Args:
        body: The decoded JSON.

    Raises:
        ProtocolError: If it isn't a valid message, or speaks another major version.
    """
    if not isinstance(body, dict):
        raise ProtocolError("expected a JSON object")
    version = body.get("protocol")
    if not isinstance(version, str) or not re.fullmatch(r"\d{1,4}\.\d{1,4}", version):
        raise ProtocolError(f'"protocol" must be a version like "{VERSION}"')
    if version.split(".")[0] != VERSION.split(".")[0]:
        raise ProtocolError(f"protocol {version} isn't supported; this agent speaks {VERSION}", code="unsupported_version")
    kind = body.get("type")
    if kind not in ("message", "action", "resume"):
        raise ProtocolError('"type" must be "message", "action" or "resume"')
    caps = _object(body, "renderer")
    req = Request(
        type=kind,
        thread=_ident(body, "thread") if body.get("thread") is not None else None,
        renderer=Renderer(_names(caps, "components"), _names(caps, "native") or frozenset()),
    )
    if kind == "message":
        text = body.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ProtocolError('"text" must be a non-empty string')
        if len(text) > _MAX_TEXT:
            raise ProtocolError('"text" is too long', status=413)
        req.text, req.context = text, _object(body, "context")
    elif kind == "action":
        req.surface, req.id = _ident(body, "surface"), _node_id(body)
        name = body.get("action")
        if not isinstance(name, str) or not name:
            raise ProtocolError('"action" must be the action\'s name')
        req.action = name
        req.label = str(body.get("label") or name)[:200]
        req.data, req.values = _object(body, "data"), _object(body, "values")
    elif req.thread is None:
        raise ProtocolError('"thread" is required to resume')
    return req


# ------------------------------------------------------------------- nodes
def _is_node(value: Any) -> bool:
    return isinstance(value, Mapping) and isinstance(value.get("ui"), str) and "id" in value and "props" in value


def _wire_value(value: Any, native: frozenset[str], model: bool) -> Any:
    if _is_node(value):
        return wire_node(value, native, _model=model)
    if isinstance(value, Mapping):
        return {k: _wire_value(v, native, model) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_wire_value(v, native, model) for v in value]
    return value


def wire_node(node: Mapping[str, Any], native: frozenset[str] = frozenset(), *, _model: bool = False) -> dict[str, Any]:
    """Turn a rendered DyUI node into the form the protocol sends.

    - The answer to an interactive component moves from its private prop to ``resolved``.
    - ``html`` components stay behind: the protocol carries data, never markup to run.
    - A ``native = True`` component named in ``native`` keeps its own name and props
      (instead of the built-ins ``render()`` made), plus the ``actions`` it may send.
    """
    if node["ui"] == "html":
        error = "html components aren't sent to other apps"
        return {"id": node["id"], "ui": "invalid", "props": {"raw": "", "error": error}, "status": "error", "error": error}
    props = node.get("props") or {}
    model = _model or node.get("origin") == "model"
    if props.get(_NAME) in native and (NATIVE_KEY in props or node.get("status") == "streaming"):
        return _native_node(node, model)
    out: dict[str, Any] = {"id": node["id"], "ui": node["ui"],
                           "props": {k: _wire_value(v, native, model) for k, v in props.items() if not k.startswith("__")}}
    if node.get("children") is not None:
        out["children"] = [_wire_value(c, native, model) for c in node["children"]]
    for key in ("status", "error", "origin"):
        if node.get(key) is not None:
            out[key] = node[key]
    if props.get(_RESOLVED) is not None:
        out["resolved"] = props[_RESOLVED]
    return out


def _native_node(node: Mapping[str, Any], model: bool) -> dict[str, Any]:
    from ..chat import _walk, declared_action_entries

    # While it streams there are no props yet: the app gets the name, to show a placeholder.
    props = node["props"].get(NATIVE_KEY) or {}
    if model:  # render() would have dropped a model's unsafe URLs; the app's own code won't
        props = _drop_unsafe_urls(props)
    out: dict[str, Any] = {"id": node["id"], "ui": node["props"][_NAME], "native": True, "props": props, "actions": []}
    for part in _walk(dict(node)):
        for name, data in declared_action_entries(part):
            out["actions"].append({"id": part["id"], "action": name, "data": data or {}})
        resolved = (part.get("props") or {}).get(_RESOLVED)
        if resolved is not None and "resolved" not in out:
            out["resolved"] = resolved
    for key in ("status", "origin"):
        if node.get(key) is not None:
            out[key] = node[key]
    return out


def _drop_unsafe_urls(value: Any) -> Any:
    from ..genui.validate import _URL_KEYS
    from ..ui.types import is_safe_url

    if isinstance(value, Mapping):
        return {k: _drop_unsafe_urls(v) for k, v in value.items()
                if not (k in _URL_KEYS and isinstance(v, str) and not is_safe_url(v))}
    if isinstance(value, (list, tuple)):
        return [_drop_unsafe_urls(v) for v in value]
    return value


# ---------------------------------------------------------------- encoding
def _dumps(message: Mapping[str, Any]) -> str:
    return json.dumps(finite(dict(message)), separators=(",", ":"), ensure_ascii=False, default=str, allow_nan=False)


def encode_sse(messages: Iterable[Mapping[str, Any]]) -> Iterator[str]:
    """Encode messages as Server-Sent Events, one message per event.

    Send them with ``Content-Type: text/event-stream``.
    """
    for message in messages:
        yield f"data: {_dumps(message)}\n\n"


def encode_jsonl(messages: Iterable[Mapping[str, Any]]) -> Iterator[str]:
    """Encode messages as JSON Lines, one message per line."""
    for message in messages:
        yield _dumps(message) + "\n"
