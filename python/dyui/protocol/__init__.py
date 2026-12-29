"""The DyUI protocol: DyUI's components inside an app that already exists.

An agent sends small JSON messages; the app draws them with DyUI's renderer
(``dyui.js``) or with its own components, and sends back what the user did.

- Using ``dyui.App``? Mount :meth:`dyui.App.endpoint` in your server, or run the app
  with ``App(protocol=[...])``.
- Your own backend? Build the messages with :class:`Surface` and send them with
  :func:`encode_sse` (or over any connection you have).
- Not Python? The messages are plain JSON: see :func:`message_schema`.
"""
from __future__ import annotations

from .messages import VERSION, ProtocolError, Renderer, Request, encode_jsonl, encode_sse, parse_request, wire_node
from .schema import CATALOG_ID, manifest, message_schema
from .surface import Surface

__all__ = [
    "VERSION", "CATALOG_ID", "Surface", "Request", "Renderer", "ProtocolError", "parse_request",
    "encode_sse", "encode_jsonl", "wire_node", "message_schema", "manifest",
]
