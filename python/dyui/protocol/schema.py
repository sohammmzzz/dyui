"""The protocol as data: a JSON Schema for its messages, and an agent's manifest."""
from __future__ import annotations

from typing import Any

from ..genui import Catalog
from ..ui.registry import LLM_BUILTINS
from .messages import VERSION

__all__ = ["CATALOG_ID", "message_schema", "manifest"]

CATALOG_ID = "dyui/1"
"""Names the built-in components. It changes only if one of them changes incompatibly."""

_ID = {"type": "string", "pattern": r"^[A-Za-z0-9_.:-]{1,128}$"}
_NODE_ID = {"type": "string", "minLength": 1, "maxLength": 200}
_TEXT = {"type": "string"}
_ANY_OBJECT = {"type": "object"}
_VERSION = {"type": "string", "pattern": r"^1\.[0-9]+$"}


def _message(kind: str, doc: str, props: dict[str, Any], optional: tuple[str, ...] = ()) -> dict[str, Any]:
    return {
        "type": "object",
        "description": doc,
        "properties": {"type": {"const": kind}, **props},
        "required": ["type", *(k for k in props if k not in optional)],
    }


def message_schema() -> dict[str, Any]:
    """The JSON Schema (draft 2020-12) of every protocol message.

    Validate against ``#/$defs/AgentMessage`` (agent → app) or ``#/$defs/AppMessage``
    (app → agent). Unknown fields are allowed on purpose: minor versions add them.
    """
    node = {"$ref": "#/$defs/Node"}
    status = {"enum": ["done", "cancelled", "error"]}
    renderer = {"$ref": "#/$defs/Renderer"}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": f"DyUI protocol {VERSION}",
        "$defs": {
            "AgentMessage": {"oneOf": [{"$ref": f"#/$defs/{n}"} for n in
                                       ("Thread", "Open", "Text", "Ui", "Patch", "Remove", "Done", "Delete", "Error")]},
            "AppMessage": {"oneOf": [{"$ref": f"#/$defs/{n}"} for n in ("Message", "Action", "Resume")]},
            "Thread": _message("thread", "Names the conversation. Send its id back with the next message.",
                               {"protocol": _VERSION, "thread": _ID, "title": _TEXT}, ("title",)),
            "Open": _message("open", "Starts a surface: one answer (or, when resuming, one user message).",
                             {"protocol": _VERSION, "surface": _ID, "role": {"enum": ["assistant", "user"]}}, ("role",)),
            "Text": _message("text", "Appends Markdown to the surface.", {"surface": _ID, "delta": _TEXT}),
            "Ui": _message("ui", "Adds a component, or replaces the one with the same id.", {"surface": _ID, "node": node}),
            "Patch": _message("patch", "Changes some props of a component; null clears one.",
                              {"surface": _ID, "id": _NODE_ID, "props": _ANY_OBJECT}),
            "Remove": _message("remove", "Takes a component off the surface.", {"surface": _ID, "id": _NODE_ID}),
            "Done": _message("done", "The answer is complete.", {"surface": _ID, "status": status}),
            "Delete": _message("delete", "Takes the whole surface off the screen.", {"surface": _ID}),
            "Error": _message("error", "Something went wrong. `message` is written for users.",
                              {"code": _TEXT, "message": _TEXT, "surface": _ID}, ("surface",)),
            "Message": _message("message", "The user said something.",
                                {"protocol": _VERSION, "text": {"type": "string", "minLength": 1}, "thread": _ID,
                                 "context": _ANY_OBJECT, "renderer": renderer}, ("thread", "context", "renderer")),
            "Action": _message("action", "The user used a component.",
                               {"protocol": _VERSION, "surface": _ID, "id": _NODE_ID, "action": {"type": "string", "minLength": 1},
                                "thread": _ID, "label": _TEXT, "data": _ANY_OBJECT, "values": _ANY_OBJECT,
                                "renderer": renderer}, ("thread", "label", "data", "values", "renderer")),
            "Resume": _message("resume", "Send this conversation again, from the start.",
                               {"protocol": _VERSION, "thread": _ID, "renderer": renderer}, ("renderer",)),
            "Renderer": {
                "type": "object",
                "description": "What the app can draw. Leave it out for every built-in component.",
                "properties": {
                    "components": {"type": "array", "items": _TEXT, "description": "The built-in components it draws."},
                    "native": {"type": "array", "items": _TEXT, "description": "Custom components it draws itself."},
                },
            },
            "Node": {
                "type": "object",
                "description": "One component. Nodes also nest inside props (the children of tabs and accordion items).",
                "properties": {
                    "id": _NODE_ID,
                    "ui": {**_TEXT, "description": "The component's name in the catalog."},
                    "props": _ANY_OBJECT,
                    "children": {"type": "array", "items": node},
                    "status": {"enum": ["streaming", "done", "error"], "description": "streaming: props may be incomplete."},
                    "error": _TEXT,
                    "origin": {"const": "model", "description": "Set when the model wrote it, so its data is model-chosen."},
                    "resolved": {"type": "object", "description": "Set once the user has answered it.",
                                 "properties": {"label": _TEXT, "values": _ANY_OBJECT}},
                    "native": {"const": True, "description": "A custom component the app draws itself."},
                    "actions": {"type": "array", "description": "What a native component may send back.",
                                "items": {"type": "object", "properties": {"id": _NODE_ID, "action": _TEXT, "data": _ANY_OBJECT},
                                          "required": ["id", "action", "data"]}},
                },
                "required": ["id", "ui", "props"],
            },
        },
    }


def _component(cls: Any) -> dict[str, Any]:
    info = cls.__dyui__
    schema = cls.json_schema(strict=False)
    schema.pop("description", None)
    out = {"description": info.description, "group": info.group, "props": schema}
    if info.native:
        out["native"] = True
    return out


def manifest(title: str = "", description: str = "", catalog: Catalog | None = None) -> dict[str, Any]:
    """What an agent tells an app about itself (``GET`` on its endpoint)."""
    cat = catalog if catalog is not None else Catalog(LLM_BUILTINS)
    return {
        "protocol": VERSION,
        "title": title,
        "description": description,
        "catalog": {"id": CATALOG_ID, "components": {c.__dyui__.name: _component(c) for c in cat}},
    }
