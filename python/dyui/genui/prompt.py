"""Prompt text generation for a :class:`~dyui.genui.catalog.Catalog` (SPEC §3.6)."""
from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any, Optional

from ..ui.base import Component
from ..ui.schema import model_schema
from ..ui.signature import prompt_fields, ts_type
from .refs import REFERENCE_MODELS, has_number

if TYPE_CHECKING:  # pragma: no cover
    from ..data import DataSets
    from .catalog import Catalog

__all__ = ["build_prompt", "data_prompt", "reference_schema", "usage_hint", "example_lines"]

_EXAMPLE_PREFERENCE = ("stat", "table", "chart", "card", "callout", "quick_replies")

_FENCE_INTRO = """\
## UI components
You can show UI components inside your reply. To do so, write a fenced code block
tagged `dyui` containing one JSON object per line: {"ui": "<name>", ...props}.
Components support your written answer; they do not replace it. Always write prose
outside the block as well: a sentence that introduces what you are showing, and a
short takeaway or explanation after it. Never reply with components alone. Use plain
text only when a component isn't clearly better."""

_TOOLS_INTRO = """\
## UI components
You can show UI components inside your reply by calling the render_<name> tools;
each call renders one component at that point in your reply. Components support
your written answer; they do not replace it. Always write normal text as well: a
sentence that introduces what you are showing, and after the tool calls a short
takeaway or explanation. Never reply with components alone. Use plain text only
when a component isn't clearly better."""


def _has_children(cls: type[Component]) -> bool:
    fields = cls.model_fields
    if "children" in fields:
        return True
    for name in ("tabs", "items"):
        f = fields.get(name)
        if f is not None and "children" in str(f.annotation):
            return True
    return False


def _has_actions(cls: type[Component]) -> bool:
    return getattr(cls.declared_actions, "__func__", None) is not getattr(Component.declared_actions, "__func__", None)


def usage_hint(cls: type[Component]) -> str:
    """Short usage hint appended to a component's tool description."""
    info = cls.__dyui__
    parts = []
    if _has_children(cls):
        parts.append(
            'Children are component objects written as JSON strings, e.g. '
            '"{\\"ui\\":\\"stat\\",\\"label\\":\\"Users\\",\\"value\\":1200}".'
        )
    if info.name == "quick_replies":
        parts.append("Tapping an option sends it to you as the user's next message.")
    elif _has_actions(cls):
        parts.append('The user\'s response comes back to you as a message like "[action:<name>] {...}".')
    if not parts:
        parts.append("Renders inline where you call it.")
    if info.hint:
        parts.append(info.hint)
    return " ".join(parts)


def _line(name: str, example: dict[str, Any]) -> str:
    return json.dumps({"ui": name, **example}, ensure_ascii=False, separators=(",", ":"))


def example_lines(catalog: "Catalog", limit: int = 2, *, typed_numbers: bool = True) -> list[str]:
    """Pick up to ``limit`` validated example lines (customs first, then a built-in).

    Without ``typed_numbers``, an example that types a number isn't shown: the model would
    copy the habit.
    """
    candidates: list[tuple[str, dict[str, Any]]] = []
    for cls in catalog:
        info = cls.__dyui__
        if not info.builtin and info.examples and (typed_numbers or info.numbers == "model" or not has_number(info.examples[0])):
            candidates.append((info.name, info.examples[0]))
            break
    for pref in _EXAMPLE_PREFERENCE if typed_numbers else ():
        cls = catalog.get(pref)
        if cls is not None and cls.__dyui__.examples:
            candidates.append((pref, cls.__dyui__.examples[0]))
            break
    if not candidates and typed_numbers:
        for cls in catalog:
            if cls.__dyui__.examples:
                candidates.append((cls.__dyui__.name, cls.__dyui__.examples[0]))
                break
    lines: list[str] = []
    for name, example in candidates:
        node = catalog.validate({"ui": name, **example}, id="c_example")
        if node.get("status") != "error":
            lines.append(_line(name, example))
        if len(lines) >= limit:
            break
    return lines


# ------------------------------------------------------------------ data references
def _by_reference(cls: type[Component], data: Optional["DataSets"]) -> bool:
    """Whether the model must be taught this component as a reference."""
    return data is not None and data.strict and cls.__dyui__.builtin and cls.__dyui__.name in REFERENCE_MODELS


def _has_dates(data: Optional["DataSets"]) -> bool:
    return data is None or not len(data) or any(c.type == "date" for d in data.values() for c in d.columns)


def _reference_signature(cls: type[Component], data: "DataSets") -> str:
    """The prompt line of a component whose numbers come from data."""
    model = REFERENCE_MODELS[cls.__dyui__.name]
    params = []
    fields = dict(prompt_fields(model))
    for name, field in sorted(fields.items(), key=lambda f: _ORDER.index(f[0])):
        if name == "per" and not _has_dates(data):
            continue
        opt = "" if field.is_required() or name in _EXPECTED.get(cls.__dyui__.name, ()) else "?"
        params.append(f"{name}{opt}: {ts_type(field.annotation, field.metadata, drop_null=True)}")
    return f"{cls.__dyui__.name}({', '.join(params)}) — {cls.__dyui__.description}"


# Optional for the parser, which explains what's missing, but not worth telling the model.
_EXPECTED = {"chart": ("x", "y"), "stat": ("value",), "progress": ("value",)}
_ORDER = ("kind", "label", "items", "data", "columns", "x", "y", "value", "max", "by", "op", "per", "where", "vs", "sort",
          "limit", "title", "caption", "stacked", "help")


def reference_schema(cls: type[Component], data: Optional["DataSets"]) -> Optional[dict[str, Any]]:
    """The strict tool schema of a component whose numbers come from data (``None`` if they don't).

    Where the provider constrains its output, the model can then only name data and columns
    that exist.
    """
    if not _by_reference(cls, data):
        return None
    assert data is not None
    name = cls.__dyui__.name
    if name == "stats":
        item = _with_choices(model_schema(REFERENCE_MODELS["stat"]), data)
        return {"type": "object", "properties": {"items": {"type": "array", "items": item}}, "required": ["items"],
                "additionalProperties": False}
    return _with_choices(model_schema(REFERENCE_MODELS[name]), data)


_COLUMN_PROPS = ("x", "y", "by", "columns", "value", "max")


def _with_choices(schema: dict[str, Any], data: "DataSets") -> dict[str, Any]:
    ids = list(data)
    columns = list(dict.fromkeys(c.name for d in data.values() for c in d.columns))
    props = dict(schema["properties"])
    if not _has_dates(data):
        props.pop("per", None)
    if ids:
        props["data"] = {"type": "string", "enum": ids, "description": "The id of the data."}
    if 0 < len(columns) <= 200:
        one = {"type": "string", "enum": columns}
        for key in _COLUMN_PROPS:
            if key not in props:
                continue
            many = key in ("y", "columns") or (key == "by" and "columns" in props)
            kinds = [one, {"type": "array", "items": one}] if many else [one]
            props[key] = {"anyOf": [*kinds, {"type": "null"}], "description": "A column."}
    if "where" in props:
        props["where"] = {"type": ["string", "null"], "description":
                          'Optional filter as a JSON object string, e.g. "{\\"region\\":\\"EU\\"}".'}
    if "vs" in props:
        props["vs"] = {"type": ["string", "null"], "description":
                       'Optional. What to compare with, as a JSON object string, e.g. "{\\"month\\":\\"Mar\\"}".'}
    return {**schema, "properties": props, "required": list(props)}


def _typed_customs(catalog: "Catalog") -> list[str]:
    """Custom components that hold numbers, which the model may not type."""
    out = []
    for cls in catalog:
        info = cls.__dyui__
        if not info.builtin and info.numbers != "model" and "data" not in cls.model_fields and any(
                "number" in ts_type(f.annotation, f.metadata) for _, f in prompt_fields(cls)):
            out.append(info.name)
    return out


def _data_example(catalog: "Catalog", data: "DataSets") -> Optional[str]:
    """A reference to the data at hand, checked before it's shown."""
    for d in data.values():
        numbers = [c for c in d.columns if c.type == "number"]
        names = [c for c in d.columns if c.type in ("text", "date")]
        if not numbers or not len(d):
            continue
        tries: list[dict[str, Any]] = []
        if names:
            tries.append({"ui": "chart", "kind": "bar", "title": f"{numbers[0].name} by {names[0].name}".replace("_", " "),
                          "data": d.id, "x": names[0].name, "y": numbers[0].name, "op": "sum"})
        tries.append({"ui": "stat", "label": f"Total {numbers[0].name}".replace("_", " "), "data": d.id, "value": numbers[0].name, "op": "sum"})
        for example in tries:
            if catalog.get(example["ui"]) is not None and catalog.validate(example, id="c_example", data=data).get("status") != "error":
                return json.dumps(example, ensure_ascii=False, separators=(",", ":"))
    return None


def data_prompt(data: Optional["DataSets"], catalog: "Catalog") -> str:
    """The "Data" section: what the model can refer to, and how."""
    if data is None or not (data.strict or len(data)):
        return ""
    names = [c.__dyui__.name for c in catalog if _by_reference(c, data)]
    listing = "\n\n".join(d.summary() for d in data.values())
    if not data.strict:  # the model types the numbers itself: give it the rows to copy
        full = "\n\n".join("\n".join([d.summary().split("\n", 1)[0], *d.csv(_COPY_ROWS)])
                           + (f"\n(first {_COPY_ROWS} of {len(d)} rows)" if len(d) > _COPY_ROWS else "")
                           if d.sample else d.summary() for d in data.values())
        return f"## Data\nUse only these values, exactly as written.\n\n{full}"
    if not names and not _typed_customs(catalog):
        return f"## Data\n\n{listing}" if listing else ""
    out = ["## Data",
           "You never write a number in a component. You write where it is: the id of the data and the names of its "
           "columns. The app reads the rows, does the maths and fills in the values. Numbers you type in "
           f"{_join(names or _typed_customs(catalog))} are rejected."]
    if names:
        out.append('- "op" combines rows: sum, avg, min, max, median, count (rows) or distinct (different values). A chart needs '
                   'it when several rows share the same x. Never add things up yourself.')
        if "chart" in names:
            out.append('- chart: "x" is the column for the labels, "y" the column (or list of columns) with the values, "by" an '
                       'optional column that splits them into one series each.')
        if "table" in names:
            out.append('- table: "columns" to show; with "op", rows are grouped by the columns that aren\'t numbers, or by "by".')
        if "stat" in names or "stats" in names:
            out.append('- stat: "value" is a column, never a number. "vs" shows the change against another filter, e.g. {"month":"Mar"}.')
        out.append('- "where" filters: {"column":"value"}, {"column":["a","b"]} or {"column":{">=":100}}. Use values from the data.')
        out.append('- "sort": a column, with - in front for largest first, e.g. "-' + _some_number(data) + '". "limit" keeps the first ones.')
        if _has_dates(data):
            out.append('- "per" groups a date column: day, week, month, quarter or year.')
        out.append("- There are no formulas: only columns listed below can be shown.")
    customs = _typed_customs(catalog)
    if customs:
        out.append(f'- {_join(customs)}: write "data" and a "where" that matches one row instead of its numbers; columns with the '
                   "same names as its props are filled in.")
    out.append("- In your sentences, only state numbers you can read below. Otherwise say what the component shows, without figures.")
    example = _data_example(catalog, data)
    if example:
        out += ["Example:", example]
    out += ["", listing or "No data is loaded yet. A tool's answer names the id and the columns of the data it loaded."]
    return "\n".join(out)


_COPY_ROWS = 200


def _some_number(data: "DataSets") -> str:
    return next((c.name for d in data.values() for c in d.columns if c.type == "number"), "revenue")


def _join(names: list[str]) -> str:
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}" if names else "components"


def build_prompt(catalog: "Catalog", mode: str = "fence", data: Optional["DataSets"] = None) -> str:
    """Build the full prompt section for ``catalog`` in ``mode`` (``fence``/``tools``).

    With ``data`` whose numbers must come from Python, number components are described as
    references (:func:`data_prompt` explains them).
    """
    if mode not in ("fence", "tools"):
        raise ValueError(f"unknown prompt mode {mode!r}; expected 'fence' or 'tools'")
    classes = list(catalog)
    if not classes:
        return ""
    any_layout = any(_has_children(c) for c in classes)
    any_action = any(_has_actions(c) for c in classes)
    out = [_FENCE_INTRO if mode == "fence" else _TOOLS_INTRO]
    if any_layout:
        if mode == "fence":
            out.append('Layout components take "children": [ ...component objects... ].')
        else:
            out.append('Layout components take "children": component objects written as JSON strings.')
    if any_action:
        out.append(
            'Interactive components ("action" props) send the user\'s choice back to you as a message '
            'like [action:<name>] {...}.'
        )
    out.append("")
    out.append("Components:")
    if mode == "fence":
        out.extend(_reference_signature(c, data) if data is not None and _by_reference(c, data) else c.signature()
                   for c in classes)
    else:
        for c in classes:
            info = c.__dyui__
            out.append(f"{catalog.tool_name(info.name)} — {info.description}" if info.description else catalog.tool_name(info.name))
    if mode == "fence":
        lines = example_lines(catalog, typed_numbers=data is None or not data.strict)
        if lines:
            out.append("")
            out.append("Example:")
            out.append("<a sentence introducing what you are showing>")
            out.append("```dyui")
            out.extend(lines)
            out.append("```")
            out.append("<one or two sentences on what it means>")
    return "\n".join(out)
