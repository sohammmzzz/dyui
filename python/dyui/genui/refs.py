"""Data references: the model names the data, Python supplies the numbers.

A reference is a component whose numbers are replaced by the id of some data and the
names of its columns::

    {"ui": "chart", "kind": "bar", "data": "sales", "x": "month", "y": "revenue", "op": "sum"}

:func:`ground` checks one against the conversation's :class:`~dyui.data.DataSets`, reads
the rows, does the maths and returns ordinary props. The rule everywhere: when something
doesn't fit, raise :class:`RefError` and draw nothing. Never guess a value, and never fall
back to a number the model typed.
"""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal, localcontext
from typing import Annotated, Any, Callable, Iterator, Mapping, Optional, Sequence, Union

from pydantic import BeforeValidator, ValidationError, model_validator

from ..data import Data, DataSets, RefError, _line, plain_number, timestamp, to_number
from ..ui.base import Component, Model, format_errors
from ..ui.data import ChartKind
from ..ui.types import TS, ChildList, JsonObject, lax_enum

__all__ = ["RefError", "Grounded", "ground", "preview", "holds_back", "has_number", "REFERENCE_MODELS", "OPS"]

log = logging.getLogger("dyui")

MAX_SERIES = 8        # the palette has 8 colours; more would repeat them
MAX_BARS = 200
MAX_POINTS = 2_000
MAX_TABLE_ROWS = 200
MAX_JSON_ROWS = 50
MAX_FILTER_VALUES = 500
_MISSING = "(missing)"
_JS_SAFE = 2**53 - 1

OPS = ("sum", "avg", "min", "max", "median", "count", "distinct")
_OP_NAMES = {"sum": "sum", "avg": "average", "min": "lowest", "max": "highest", "median": "median",
             "count": "count", "distinct": "different values"}


# ------------------------------------------------------------------ what the model writes
def _blank(value: Any) -> Any:
    return None if isinstance(value, str) and value.strip().lower() in ("", "none", "null") else value


_OP_ALIASES = {"mean": "avg", "average": "avg", "total": "sum", "minimum": "min", "maximum": "max",
               "count_distinct": "distinct", "unique": "distinct", "nunique": "distinct"}
Op = Annotated[
    Optional[lax_enum(*OPS, aliases=_OP_ALIASES)],
    BeforeValidator(_blank)]
Per = Annotated[Optional[lax_enum("day", "week", "month", "quarter", "year")], BeforeValidator(_blank)]
Text = Annotated[Optional[str], BeforeValidator(lambda v: _blank(v[0] if isinstance(v, list) and len(v) == 1 else v))]
Names = Annotated[Optional[Union[str, list[str]]], BeforeValidator(_blank)]
Limit = Annotated[Optional[int], BeforeValidator(_blank)]
Where = Annotated[JsonObject, TS("object")]

# Other names a model may use for a key. Two different values for one key are an error.
_ALIASES = {
    "where": ("filter", "filters", "filter_by"), "op": ("agg", "aggregate", "aggregation", "operation", "func"),
    "by": ("group_by", "groupBy", "color_by", "split_by"), "sort": ("sort_by", "order_by", "orderBy"),
    "data": ("dataset",), "kind": ("type", "chart", "chart_type"), "x": ("x_axis", "xAxis"), "y": ("y_axis", "yAxis"),
    "value": ("column", "field"), "caption": ("title",), "label": ("title",),
}
# Keys that hold typed values or looks. They can't change which numbers are drawn, so they are left
# out. Anything else beside "data" is refused, and so is one of these when it seems to mean more:
# see _check_keys. Written folded: no spaces, dashes, underscores or capitals.
_TYPED = frozenset(("series", "labels", "values", "rows", "headers", "xaxis", "yaxis", "column", "field"))
_LOOKS = frozenset("""
    ui id type unit units delta trend source currency format precision decimals title subtitle label name caption description
    note text help footer icon emoji color colors colorscheme palette theme style class classname width height size orientation
    horizontal position align legend legendposition tooltip grid smooth curve animate animated animation interactive responsive
    sortable badge variant level stacked options config settings fontsize opacity
    xlabel ylabel xtitle ytitle xaxislabel yaxislabel xaxistitle yaxistitle axislabels datalabels
    showlegend showvalues showlabels showgrid showtooltip showdatalabels
""".split())
# The ones that may hold settings of their own, like {"grid": {"color": "gray"}}.
_NESTING = frozenset("""
    options config settings style theme legend tooltip grid format animation animate color colors colorscheme palette
    xaxis yaxis axislabels datalabels title subtitle footer icon badge
""".split())
_DIRECTIONS = {"desc": True, "descending": True, "asc": False, "ascending": False}


class _Reference(Model):
    """Fields every reference shares."""

    data: str
    where: Where = None
    op: Op = None

    @model_validator(mode="before")
    @classmethod
    def _lenient(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        data = _settle(data, cls)
        if "sort" in cls.model_fields:
            _settle_order(data)
        if data.get("top") is not None and "limit" in cls.model_fields:
            if data.get("limit") not in (None, data["top"]):
                raise ValueError('"top" and "limit" disagree; use one')
            data["limit"] = data.pop("top")
            if "sort" in cls.model_fields:  # the top ones are the largest
                sort = data.get("sort")
                data["sort"] = f"-{sort}" if isinstance(sort, str) and sort and not _has_direction(sort) else sort or "desc"
        unknown = next((k for k, v in data.items() if k not in cls.model_fields and _fold(str(k)) not in _TYPED | _LOOKS
                        and not str(k).startswith("__") and not _empty(v)), None)
        if unknown is not None:  # it may have been meant to change the numbers, so don't draw without it
            raise ValueError(f'"{_line(unknown)}" isn\'t something {cls.__name__[:-3].lower()} understands here; '
                             'to pick rows use "where", and register calculated values as columns')
        return data


def _empty(value: Any) -> bool:
    return value is None or (not isinstance(value, (bool, int, float)) and value in ("", [], {}))  # false and 0 say something


def _has_direction(sort: str) -> bool:
    words = sort.lower().split()
    return sort.strip()[:1] in "+-" or words[-1:] != [] and words[-1] in _DIRECTIONS


def _settle_order(data: dict[str, Any]) -> None:
    """``"order": "desc"``, ``"ascending": false`` and the like, folded into ``sort``."""
    found: set[bool] = set()
    for key in list(data):
        name, value = _fold(str(key)), data[key]
        word = value.strip().lower() if isinstance(value, str) else value
        if name in ("order", "direction", "sortorder", "sortdirection", "sortdir"):
            if word in _DIRECTIONS if isinstance(word, str) else False:
                found.add(_DIRECTIONS[word])
                del data[key]
            elif name == "order" and isinstance(value, str) and value and not data.get("sort"):
                data["sort"] = data.pop(key)
        elif name in _DIRECTIONS and word in (True, False, "true", "false"):
            found.add(_DIRECTIONS[name] is (word in (True, "true")))
            del data[key]
    if not found:
        return
    sort = data.get("sort")
    if len(found) > 1 or (isinstance(sort, str) and sort and _has_direction(sort) and _direction(sort)[1] not in found):
        raise ValueError("the sort goes two ways; use one direction")
    down = found.pop()
    if _empty(sort):
        data["sort"] = "desc" if down else "asc"
    elif isinstance(sort, str) and not _has_direction(sort):
        data["sort"] = ("-" if down else "+") + sort


def _settle(data: dict[str, Any], cls: type[Model]) -> dict[str, Any]:
    """``data`` with the aliases of ``cls``'s fields renamed."""
    data = {k: v for k, v in data.items()}
    for name, others in _ALIASES.items():
        if name not in cls.model_fields:
            continue
        for other in others:
            if other in cls.model_fields:
                continue
            value = data.get(other)
            if value in (None, "", {}, []) or (name in ("kind", "x", "y", "value", "label", "caption") and not _is_name(value)):
                continue
            if data.get(name) in (None, "", {}, []):
                data[name] = data.pop(other)
            elif name in ("where", "op", "by", "sort", "data") and _plain_op(data[name]) != _plain_op(value):
                raise ValueError(f'"{name}" and "{other}" disagree; use one')
            else:
                data.pop(other)
    return data


def _plain_op(value: Any) -> Any:
    return _OP_ALIASES.get(value.strip().lower(), value.strip().lower()) if isinstance(value, str) else value


def _is_name(value: Any) -> bool:
    return isinstance(value, str) or (isinstance(value, list) and bool(value) and all(isinstance(v, str) for v in value))


class ChartRef(_Reference):
    kind: ChartKind
    x: Text = None
    y: Names = None
    by: Text = None
    per: Per = None
    sort: Text = None
    limit: Limit = None
    title: Text = None
    stacked: Optional[bool] = None


class TableRef(_Reference):
    columns: Names = None
    by: Names = None
    per: Per = None
    sort: Text = None
    limit: Limit = None
    caption: Text = None


class StatRef(_Reference):
    __ts__ = "stat"

    label: str
    value: Text = None
    vs: Where = None
    help: Text = None


class StatsRef(Model):
    items: Annotated[list[dict[str, Any]], TS("stat[]")]


class KeyValueRef(_Reference):
    columns: Names = None


class ProgressRef(_Reference):
    value: Text = None
    max: Text = None
    label: Text = None


class JsonRef(_Reference):
    limit: Limit = None
    title: Text = None


REFERENCE_MODELS: dict[str, type[Model]] = {
    "chart": ChartRef, "table": TableRef, "stat": StatRef, "stats": StatsRef,
    "keyvalue": KeyValueRef, "progress": ProgressRef, "json": JsonRef,
}


# ------------------------------------------------------------------ numbers the model typed
# A digit that isn't part of a name: "42", "$9", "about 40%", "2026-01-03"; not "Q1" or "GPT-5".
_FREE_NUMBER = re.compile(r"""
      (?<![A-Za-z0-9])(?<![A-Za-z][-_.])\d                                       # on its own
    | \d{3}                                                                     # too long to be part of a name
    | \d\s*%
    | \b(?:no\.|(?:rs|inr|usd|eur|gbp|aud|cad|nzd|jpy|cny|chf|sgd|aed|hkd|sar|qar|myr|rm|idr|thb|php|krw|twd|pkr|bdt|lkr|npr
              |sek|nok|dkk|kr|pln|czk|huf|ron|try|ils|zar|ngn|kes|egp|brl|mxn)\.?)\s*\d  # after a currency
    | \b(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundreds?|thousands?|millions?|billions?|trillions?|lakhs?|crores?)\b
""", re.X | re.I)


_SMALL = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_SMALL_ONLY = re.compile(rf"\W*(?:(?:about|around|roughly|nearly|almost|over|under|a|an)\W+)*(?:{'|'.join(_SMALL)}|dozen)\W*", re.I)
_NUMBER_WORD = re.compile(rf"\b(?:{'|'.join(w for w in _SMALL if w != 'one')}|one(?![\s-]+(?:of|way|time|by|another)\b)"
                          r"|dozens?|half|double[ds]?|triple[ds]?|twice)\b", re.I)


def _in_text(text: str) -> bool:
    return bool(_FREE_NUMBER.search(text)) or _SMALL_ONLY.fullmatch(text) is not None or any(c.isnumeric() and not c.isdecimal() for c in text)  # "½", "④", "万"


def has_number(value: Any) -> bool:
    """Whether typed props hold a number, as a number or inside text."""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, bool) or item is None:
            continue
        if isinstance(item, (int, float)):
            return True
        if isinstance(item, str):
            if _in_text(item):
                return True
        elif isinstance(item, Mapping):
            stack.extend(item.values())
            stack.extend(str(k) for k in item)
        elif isinstance(item, (list, tuple)):
            stack.extend(item)
    return False


#: Where each built-in holds numbers. Titles, labels and captions are text and aren't checked.
_VALUE_PROPS: dict[str, tuple[str, ...]] = {
    "chart": ("series", "data", "values", "labels"), "table": ("rows", "data", "columns", "headers"),
    "stat": ("value", "delta", "unit", "help"), "stats": ("items",), "keyvalue": ("items", "data"),
    "progress": ("value", "max"), "json": ("data",),
}


def _typed_value(value: Any, datasets: DataSets) -> bool:
    """Whether the model typed a number where a value goes: any digit or English number word,
    unless that exact text is in the data (a quarter called ``Q1``) or names one of its columns."""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, Mapping):
            stack.extend(item.values())
            stack.extend(str(k) for k in item)
        elif isinstance(item, (list, tuple)):
            stack.extend(item)
        elif isinstance(item, str):
            if (any(c.isnumeric() for c in item) or _NUMBER_WORD.search(item) or has_number(item)) and not any(
                    _match(item, [c.name]) is not None or (c.type == "text" and d.values_like(i, item))
                    for d in datasets.values() for i, c in enumerate(d.columns)):
                return True
        elif has_number(item):
            return True
    return False


def _typed_number(name: str, payload: Mapping[str, Any], datasets: DataSets) -> bool:
    if name in ("chart", "progress"):
        return True  # nothing but numbers to show
    if name == "stats":
        items = payload.get("items")
        return any(_typed_number("stat", i, datasets) for i in items if isinstance(i, Mapping)) if isinstance(items, list) else True
    if name == "keyvalue" and isinstance(payload.get("items"), list):
        return _typed_value([i.get("value") if isinstance(i, Mapping) else i for i in payload["items"]], datasets)
    return _typed_value([payload.get(p) for p in _VALUE_PROPS[name]], datasets)


# ------------------------------------------------------------------ finding data and columns
def _fold(name: str) -> str:
    return re.sub(r"[\s_\-]+", "", name).casefold()


def _match(name: str, options: Sequence[str]) -> Optional[int]:
    """Index of ``name`` in ``options``: exact, else the only one that differs in case or spacing."""
    if name in options:
        return options.index(name)
    close = [i for i, o in enumerate(options) if _fold(o) == _fold(name)]
    return close[0] if len(close) == 1 else None


def _listed(names: Sequence[Any], limit: int = 12) -> str:
    names = [_line(n, 40) for n in names]
    return ", ".join(names[:limit]) + (f" and {len(names) - limit} more" if len(names) > limit else "")


def _find(datasets: DataSets, id: str) -> Data:
    ids = list(datasets)
    i = _match(id, ids)
    if i is None:
        if not ids:
            raise RefError(f"there is no data {id!r}: this conversation has none loaded", "data")
        raise RefError(f"there is no data {id!r}; the data here is {_listed(ids)}", "data")
    return datasets[ids[i]]


def _column(data: Data, name: str, path: str) -> int:
    names = [c.name for c in data.columns]
    i = _match(name, names)
    if i is None and name.casefold().startswith(data.id.casefold() + "."):  # "sales.month"
        i = _match(name[len(data.id) + 1:], names)
    if i is None:
        raise RefError(f"{data.id} has no column {name!r}; its columns are {_listed(names, 30)}", path)
    return i


def _names(value: Union[str, list[str], None]) -> list[str]:
    if value is None:
        return []
    return [value] if isinstance(value, str) else [v for v in value if v]


def _columns(data: Data, value: Union[str, list[str], None], path: str) -> list[int]:
    """The columns a prop names: one name, a list, or several in one string."""
    names = _names(value)
    if len(names) == 1 and "," in names[0] and _match(names[0], [c.name for c in data.columns]) is None:
        names = [n.strip() for n in names[0].split(",") if n.strip()]
    return list(dict.fromkeys(_column(data, n, path) for n in names))


# ------------------------------------------------------------------ dates
def _day(cell: str) -> Optional[date]:
    try:
        return date.fromisoformat(cell[:10])
    except ValueError:
        return None


_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _period(cell: Any, per: str) -> tuple[Any, str]:
    """``(sortable key, label)`` of the day, week, month… a date falls in."""
    if cell is None:
        return None, _MISSING
    year, month = int(cell[:4]), int(cell[5:7])
    if per == "year":
        return (year,), str(year)
    if per == "quarter":
        q = (month + 2) // 3
        return (year, q), f"Q{q} {year}"
    if per == "month":
        return (year, month), f"{_MONTHS[month - 1]} {year}"
    day = _day(cell)
    if day is None:
        raise RefError(f"some dates have no day, so they can't be grouped per {per}", "per")
    if per == "week":
        day -= timedelta(days=day.weekday())
        return (day.isoformat(),), f"Week of {day.isoformat()}"
    return (day.isoformat(),), day.isoformat()


# ------------------------------------------------------------------ rows
_COMPARE: dict[str, Callable[[Any, Any], bool]] = {
    "=": lambda a, b: a == b, "==": lambda a, b: a == b, "!=": lambda a, b: a != b,
    ">": lambda a, b: a > b, ">=": lambda a, b: a >= b, "<": lambda a, b: a < b, "<=": lambda a, b: a <= b,
}


def _values_hint(data: Data, column: int) -> str:
    if not data.sample:  # the model isn't shown values of this data
        return ""
    seen = list(dict.fromkeys(c for c in data.cells(column) if c is not None))
    return f"; its values are {_listed(seen)}" if seen else ""


def _equals(data: Data, column: int, wanted: Any) -> set[int]:
    """Rows whose cell equals ``wanted``. A value that no row has is an error, not zero rows:
    a misspelled filter would otherwise draw a believable, wrong 0."""
    name, rows = data.columns[column], data.rows_by_value(column)
    hits: list[int] = []
    if wanted is None:
        hits = rows.get(None, [])
    elif name.type == "number":
        number = to_number(wanted)
        hits = rows.get(number, []) if number is not None else []
    elif name.type == "boolean":
        want = {"true": "True", "yes": "True", "false": "False", "no": "False"}.get(str(wanted).strip().lower())
        hits = rows.get(want, []) if want is not None else []
    elif not isinstance(wanted, (list, Mapping)):
        text = str(wanted).strip()
        hits = rows.get(str(wanted), []) or rows.get(text, [])
        if not hits and name.type == "date" and re.fullmatch(r"\d{4}(-\d{2}){0,2}", text):  # "2026-03" means all of March
            hits = [i for c, found in rows.items() if c is not None and c.startswith(text) for i in found]
        if not hits:
            close = data.values_like(column, text)
            hits = rows[close[0]] if len(close) == 1 else []
    if not hits:
        raise RefError(f"no row of {data.id} has {name.name} = {_line(repr(wanted))}{_values_hint(data, column)}", f"where.{name.name}")
    return set(hits)


def _in_range(data: Data, column: int, op: str, bound: Any) -> set[int]:
    info = data.columns[column]
    compare = _COMPARE[op]
    path = f"where.{info.name}"
    if info.type == "number":
        number = to_number(bound)
        if number is None:
            raise RefError(f"{info.name} is a number, so it can't be compared with {_line(repr(bound))}", path)
        return {i for i, c in enumerate(data.numbers(column)) if c is not None and compare(c, number)}
    if info.type == "date":
        text = timestamp(str(bound).strip())
        if not re.fullmatch(r"\d{4}(-\d{2}(-\d{2}([T ].+)?)?)?", text):
            raise RefError(f"{info.name} holds dates; compare it with one like 2026-03-31", path)
        # Cut the cell to the bound's precision, so that <= "2026-03" includes all of March.
        return {i for i, c in enumerate(data.cells(column)) if c is not None and compare(timestamp(c)[: len(text)], text)}
    raise RefError(f"{info.name} is {info.type}, so {op} doesn't apply; use a value or a list of values", path)


def _filter(data: Data, where: Optional[Mapping[str, Any]]) -> tuple[list[int], list[str]]:
    """Row numbers that pass ``where``, and the filter in words."""
    rows: Optional[set[int]] = None
    words: list[str] = []
    for name, condition in (where or {}).items():
        if isinstance(condition, list) and len(condition) > MAX_FILTER_VALUES:
            raise RefError(f"a filter takes at most {MAX_FILTER_VALUES} values", "where")
        column = _column(data, str(name), "where")
        label = data.columns[column].name
        if isinstance(condition, Mapping):
            hits = set(range(len(data)))
            if not condition:
                raise RefError(f"the filter on {label} is empty", f"where.{label}")
            for op, bound in condition.items():
                if op in ("=", "=="):
                    hits &= _equals(data, column, bound)
                elif op == "!=":
                    hits -= _equals(data, column, bound)
                elif op in _COMPARE:
                    hits &= _in_range(data, column, op, bound)
                elif op == "in" and isinstance(bound, list) and 0 < len(bound) <= MAX_FILTER_VALUES:
                    hits &= set().union(*(_equals(data, column, b) for b in bound))
                else:
                    raise RefError(f"{_line(repr(op))} isn't a filter; use =, !=, >, >=, <, <= or a list of values", f"where.{label}")
                words.append(f"{label} {'=' if op in ('==', 'in') else op} {_listed(bound if isinstance(bound, list) else [bound])}")
        else:
            options = condition if isinstance(condition, list) else [condition]
            if not options:
                raise RefError(f"the filter on {label} is empty", f"where.{label}")
            hits = set().union(*(_equals(data, column, o) for o in options))
            words.append(f"{label} = {_listed(['missing' if o is None else o for o in options])}")
        rows = hits if rows is None else rows & hits
    found = sorted(rows) if rows is not None else list(range(len(data)))
    if not found:
        raise RefError(f"no row of {data.id} matches {' and '.join(words)}" if words else f"{data.id} has no rows", "where" if words else "data")
    return found, words


# ------------------------------------------------------------------ maths
def _check_op(data: Data, column: int, op: Optional[str], path: str, *, dates: bool = False) -> None:
    info = data.columns[column]
    if op in ("count", "distinct") or info.type == "number" or (dates and op in ("min", "max") and info.type == "date"):
        return
    if all(c is None for c in data.cells(column)):
        raise RefError(f"every value of {info.name} is missing", path)
    bad = next((c for c in data.cells(column) if c is not None and to_number(c) is None), None)
    example = f" (for example {str(bad)[:40]!r})" if bad is not None and data.sample else ""
    raise RefError(f"{info.name} isn't a number column{example}, so " + (f"{op} doesn't work on it" if op else "it can't be drawn"), path)


def _compute(data: Data, column: int, op: str, rows: Sequence[int]) -> Any:
    """``op`` over some rows of a column; ``None`` if every value is missing."""
    cells = data.cells(column)
    if op == "count":
        return sum(1 for r in rows if cells[r] is not None)
    if op == "distinct":
        values = data.numbers(column) if data.columns[column].type == "number" else [None if c is None else str(c) for c in cells]
        return len({values[r] for r in rows if values[r] is not None})
    if data.columns[column].type == "date":
        dates = [cells[r] for r in rows if cells[r] is not None]
        return (min(dates) if op == "min" else max(dates)) if dates else None
    numbers = data.numbers(column)
    values = [v for v in (numbers[r] for r in rows) if v is not None]
    if not values:
        return None
    with localcontext() as ctx:
        ctx.prec = 60  # exact for anything a spreadsheet holds: 0.1 + 0.2 is 0.3
        if op == "sum":
            return sum(values, Decimal(0))
        if op == "avg":
            return sum(values, Decimal(0)) / len(values)
        if op == "median":
            values.sort()
            mid = len(values) // 2
            return values[mid] if len(values) % 2 else (values[mid - 1] + values[mid]) / 2
    return min(values) if op == "min" else max(values)


def _num(value: Any) -> Any:
    """A computed value as JSON."""
    return plain_number(value) if isinstance(value, (Decimal, int)) and not isinstance(value, bool) else value


def _cell(value: Any) -> Any:
    """A table cell as JSON. Integers a browser can't hold exactly go as text."""
    if isinstance(value, Decimal):
        value = plain_number(value)
    if isinstance(value, int) and not isinstance(value, bool) and abs(value) > _JS_SAFE:
        return str(value)
    return value


_CODE_NAME = re.compile(r"(?:^|[\s_-])(?:year|yr|id|zip|code|pin|no|number)$", re.I)


def _written(value: Any, unit: Optional[str], *, name: str = "") -> tuple[str, Optional[str]]:
    """One headline value as text, and its unit when that goes after the number."""
    if not isinstance(value, (Decimal, int)):
        return str(value), unit
    number = Decimal(value)
    if number == number.to_integral_value():
        text = f"{int(number)}" if _CODE_NAME.search(name) else f"{int(number):,}"  # a year isn't 2,026
    elif abs(number) >= 1:
        text = f"{number:,.2f}"
    else:
        text = f"{float(number):.4g}"
    if unit and re.fullmatch(r"[$€£¥₹]", unit):
        return ("-" + unit + text[1:]) if text.startswith("-") else unit + text, None
    return text, unit


def _display(name: str, names: Sequence[str]) -> str:
    """A column name for people: ``days_late`` → ``days late``, unless that makes two alike."""
    nice = name.replace("_", " ").strip() or name
    return name if sum(1 for n in names if n.replace("_", " ").strip() == nice) > 1 else nice


def _heading(name: str, names: Sequence[str], op: Optional[str]) -> str:
    """The name over computed values; a count of ``revenue`` isn't revenue."""
    shown = _display(name, names)
    return f"{shown} ({_OP_NAMES[op]})" if op in ("count", "distinct") else shown


# ------------------------------------------------------------------ building props
@dataclass
class Grounded:
    """Props with real values, and the reference they came from.

    Attributes:
        props: What the component is validated and drawn with.
        ref: The reference as the model should see it later (``None`` if it wasn't one).
    """

    props: dict[str, Any]
    ref: Optional[dict[str, Any]] = None


@dataclass
class _Note:
    """The source line: what was read and computed, in words."""

    data: Data
    what: str = ""
    extra: list[str] = field(default_factory=list)

    def text(self) -> Optional[str]:
        if not self.data.source:
            return None
        return " · ".join(p for p in (self.data.source, self.what, *self.extra) if p)


def _skipped(data: Data, columns: Sequence[int], rows: Sequence[int]) -> list[str]:
    n = sum(1 for c in columns for r in rows if data.cells(c)[r] is None)
    return [f"{n} missing {'value' if n == 1 else 'values'}"] if n else []


def _labels(data: Data, column: int, rows: Sequence[int], per: Optional[str]) -> tuple[list[Any], dict[Any, str]]:
    """A group key for each of ``rows``, and the label of each key."""
    info = data.columns[column]
    if per:
        if info.type != "date":
            raise RefError(f"{info.name} isn't a date column, so it can't be grouped per {per}", "per")
        pairs = [_period(data.cells(column)[r], per) for r in rows]
        return [k for k, _ in pairs], dict(pairs)
    cells = data.cells(column)
    if info.type == "number":
        numbers = data.numbers(column)
        return [numbers[r] for r in rows], {numbers[r]: _MISSING if cells[r] is None else str(_cell(cells[r])) for r in reversed(rows)}
    keys = [None if cells[r] is None else _word(cells[r]) for r in rows]
    return keys, {k: _MISSING if k is None else k for k in keys}


def _word(cell: Any) -> str:
    return _MISSING if cell is None else ("Yes" if cell else "No") if isinstance(cell, bool) else str(cell)


def _ordered(data: Data, column: int, keys: Sequence[Any], per: Optional[str]) -> list[Any]:
    """Distinct keys: numbers and dates ascending, text as it first appears, missing last."""
    distinct = list(dict.fromkeys(keys))
    missing = [k for k in distinct if k is None]
    rest = [k for k in distinct if k is not None]
    if per or data.columns[column].type in ("number", "date"):
        rest.sort()
    return rest + missing


def _limit(limit: Optional[int]) -> Optional[int]:
    if limit is not None and limit < 1:
        raise RefError("limit must be at least 1", "limit")
    return limit


def _direction(sort: str) -> tuple[str, bool]:
    """``"-revenue"`` or ``"revenue desc"`` → ``("revenue", True)``."""
    text = sort.strip()
    lowered = text.lower()
    for word, down in ((" desc", True), (" descending", True), (" asc", False), (" ascending", False)):
        if lowered.endswith(word):
            return text[: -len(word)].strip().lstrip("-+"), down
    return text.lstrip("-+").strip(), text.startswith("-")


def _chart(ref: ChartRef, data: Data) -> dict[str, Any]:
    rows, filters = _filter(data, ref.where)
    names = [c.name for c in data.columns]
    if not ref.x:
        raise RefError('"x" is missing: the column for the labels', "x")
    x = _column(data, ref.x, "x")
    op = ref.op
    ys = _names(ref.y)
    if op in ("count", "distinct") and [y.lower() for y in ys] in (["count"], [op], ["*"]) and _match(ys[0], names) is None:
        ys = []
    if not ys and op != "count":
        raise RefError('"y" is missing: the column with the values', "y")
    columns = _columns(data, ys, "y")
    by = _column(data, ref.by, "by") if ref.by else None
    if by == x:
        by = None
    if by is not None and len(columns) > 1:
        raise RefError('use either several "y" columns or "by", not both', "by")
    note = _Note(data, extra=filters)
    if ref.kind == "scatter":
        return _scatter(ref, data, rows, x, columns, by, note)
    pie = ref.kind in ("pie", "donut")
    if pie and (by is not None or len(columns) > 1):
        raise RefError("a pie shows one set of values; use a bar chart to compare several", "by" if by is not None else "y")
    if pie and op in ("avg", "min", "max", "median", "distinct"):
        raise RefError(f"a pie shows parts of a whole, so {op} doesn't fit; use sum or count, or a bar chart", "op")
    for c in columns:
        _check_op(data, c, op, "y")

    keys, labels = _labels(data, x, rows, ref.per)
    if op is None:
        by = _tell_apart(data, rows, keys, x, by, columns, pie, labels)
    split_keys, split_labels = _labels(data, by, rows, None) if by is not None else ([None] * len(rows), {None: ""})
    groups: dict[tuple[Any, Any], list[int]] = {}
    for r, k, s in zip(rows, keys, split_keys):
        groups.setdefault((k, s), []).append(r)
    order = _ordered(data, x, keys, ref.per)
    splits = _ordered(data, by, split_keys, None) if by is not None else [None]
    if max(len(splits), len(columns)) > MAX_SERIES:
        what, path = (data.columns[by].name, "by") if by is not None else ("y", "y")
        raise RefError(f"{what} gives {max(len(splits), len(columns))} series and a chart holds {MAX_SERIES}; filter it with where", path)

    def value(column: Optional[int], key: Any, split: Any) -> Any:
        members = groups.get((key, split))
        if members is None:
            return None
        if column is None:
            return len(members)
        return data.numbers(column)[members[0]] if op is None else _compute(data, column, op, members)

    lines: list[tuple[str, list[Any]]] = []
    for column in columns or [None]:
        for split in splits:
            title = split_labels[split] if by is not None else _heading(names[column], names, op) if column is not None else "count"
            lines.append((title, [value(column, k, split) for k in order]))
    if all(v is None for _, values in lines for v in values):
        raise RefError(f"every value of {_listed([names[c] for c in columns])} is missing here", "y")

    index, ends = list(range(len(order))), "first"
    if ref.sort:
        index, ends = _sorted_points(ref.sort, data, x, columns, lines, index)
    limit, total = _limit(ref.limit), len(order)
    rest: list[int] = []
    if limit is not None and limit < total:
        index, rest = index[:limit], index[limit:]
        note.extra.append(f"{ends} {limit} of {total} shown")
    cap = MAX_BARS if ref.kind == "bar" or pie else MAX_POINTS
    if len(index) > cap:
        raise RefError(f"{names[x]} has {len(index):,} values and this chart holds {cap}; add a limit, a filter"
                       + (", or group the dates with per" if data.columns[x].type == "date" else ""), "x")
    shown = [labels[order[i]] for i in index]
    series = [{"name": name, "data": [_num(values[i]) for i in index]} for name, values in lines]
    if pie:
        slices = series[0]["data"]
        if any(v is not None and v < 0 for v in slices):
            raise RefError("a pie can't show negative values; use a bar chart", "kind")
        other = [lines[0][1][i] for i in rest if lines[0][1][i] is not None]
        if other:  # without it, every share would be a share of the wrong total
            if min(other) < 0:
                raise RefError("a pie can't show negative values; use a bar chart", "kind")
            shown.append("Other")
            slices.append(_num(sum(other, Decimal(0))))
            note.extra[-1] += ", the rest as Other"
        if not any(slices):
            raise RefError("every value is zero or missing, so a pie has nothing to show", "y")
    note.what = _described(data, columns, op, [names[x] if not ref.per else f"{ref.per}"] + ([names[by]] if by is not None else []))
    note.extra.extend(_skipped(data, columns, rows) if columns else [])
    units = [data.columns[c].unit if op not in ("count", "distinct") else None for c in columns]
    alike = len(set(units)) <= 1
    if not alike:  # one axis, several units: say each one's next to its name
        for s, unit in zip(series, units):
            s["name"] += f" ({unit})" if unit else ""
    props: dict[str, Any] = {"kind": ref.kind, "labels": shown, "series": series, "title": ref.title,
                             "unit": units[0] if units and alike else None, "source": note.text()}
    if ref.stacked and alike and op in (None, "sum", "count"):
        props["stacked"] = True
    return props


def _tell_apart(data: Data, rows: Sequence[int], keys: Sequence[Any], x: int, by: Optional[int], columns: Sequence[int],
                pie: bool, labels: Mapping[Any, str]) -> Optional[int]:
    """Without an operation every point must be one row. Returns the column to split by, if any."""
    def unique(column: Optional[int]) -> bool:
        second = data.cells(column) if column is not None else None
        pairs = {(k, second[r] if second is not None else None) for r, k in zip(rows, keys)}
        return len(pairs) == len(rows)

    if unique(by):
        return by
    if by is None and len(columns) == 1 and not pie:
        options = [i for i, c in enumerate(data.columns) if i not in (x, *columns) and c.type in ("text", "boolean")
                   and len(set(data.cells(i)[r] for r in rows)) <= MAX_SERIES and unique(i)]
        if len(options) == 1:  # every row still shows, each under its own name
            return options[0]
    counts: dict[Any, int] = {}
    for k in keys:
        counts[k] = counts.get(k, 0) + 1
    example = next(k for k, n in counts.items() if n > 1)
    same = f" = {_line(labels[example], 40)}" if data.sample else " in common"
    raise RefError(f'{counts[example]} rows have {data.columns[x].name}{same}; say how to combine them '
                   f'with "op" ({", ".join(OPS[:6])}), or split them with "by"', "op")


def _sorted_points(sort: str, data: Data, x: int, columns: Sequence[int], lines: Sequence[tuple[str, list[Any]]],
                   index: list[int]) -> tuple[list[int], str]:
    """The points in order, and what the ones at the front are: ``highest``, ``first``…"""
    name, down = _direction(sort)
    names = [c.name for c in data.columns]
    if name.lower() in ("desc", "descending"):
        name, down = "y", True
    elif name.lower() in ("asc", "ascending"):
        name, down = "y", False
    target = _match(name, names)
    if target == x or (target is None and name.lower() == "x"):
        return (index[::-1], "last") if down else (index, "first")
    if target in columns or (target is None and name.lower() in ("y", "value", "values", "count")):
        picked = [lines[list(columns).index(target)]] if target in columns and len(columns) > 1 else lines
        totals = [[values[i] for _, values in picked if values[i] is not None] for i in index]
        known = [i for i, t in zip(index, totals) if t]
        size = {i: sum((Decimal(v) for v in t), Decimal(0)) for i, t in zip(index, totals) if t}
        known.sort(key=lambda i: size[i], reverse=down)
        return known + [i for i in index if i not in size], "highest" if down else "lowest"
    raise RefError(f"can't sort by {_line(name)!r}; sort by x or y, with - in front for largest first", "sort")


def _scatter(ref: ChartRef, data: Data, rows: list[int], x: int, columns: list[int], by: Optional[int], note: _Note) -> dict[str, Any]:
    if len(columns) != 1:
        raise RefError("a scatter chart needs one y column", "y")
    y = columns[0]
    for c, path in ((x, "x"), (y, "y")):
        if data.columns[c].type != "number":
            raise RefError(f"{data.columns[c].name} isn't a number column, so it can't be an axis of a scatter chart", path)
    if ref.limit is not None or ref.sort:
        raise RefError("a scatter chart shows every row; filter it with where instead of sort or limit", "limit")
    points = [r for r in rows if data.numbers(x)[r] is not None and data.numbers(y)[r] is not None]
    if not points:
        raise RefError("no row has both values", "y")
    if len(points) > MAX_POINTS:
        raise RefError(f"{len(points):,} points are too many for one chart (at most {MAX_POINTS:,}); filter with where", "data")
    names = [c.name for c in data.columns]
    keys, labels = _labels(data, by, points, None) if by is not None else ([None] * len(points), {None: _display(names[y], names)})
    order = _ordered(data, by, keys, None) if by is not None else [None]
    if len(order) > MAX_SERIES:
        raise RefError(f"{names[by]} gives {len(order)} series and a chart holds {MAX_SERIES}; filter it with where", "by")  # type: ignore[index]
    note.what = f"{names[y]} against {names[x]}"
    if len(points) < len(rows):
        note.extra.append(f"{len(rows) - len(points)} rows without both values left out")
    return {
        "kind": "scatter", "title": ref.title, "unit": data.columns[y].unit, "source": note.text(),
        "series": [{"name": labels[k], "data": [[_num(data.numbers(x)[r]), _num(data.numbers(y)[r])]
                                                for r, key in zip(points, keys) if key == k]} for k in order],
    }


def _described(data: Data, columns: Sequence[int], op: Optional[str], groups: Sequence[str]) -> str:
    what = _listed([data.columns[c].name for c in columns]) if columns else "rows"
    if op:
        what = f"{_OP_NAMES[op]} of {what}" if op != "distinct" else f"different values of {what}"
    return f"{what} by {' and '.join(groups)}" if groups else what


def _table(ref: TableRef, data: Data) -> dict[str, Any]:
    rows, filters = _filter(data, ref.where)
    names = [c.name for c in data.columns]
    wanted = [n for n in _names(ref.columns) if not (n == "*" or (ref.op == "count" and n.lower() == "count" and _match(n, names) is None))]
    picked = _columns(data, wanted, "columns")
    by = _columns(data, ref.by, "by")
    note = _Note(data, extra=filters)
    header: list[str]
    body: list[list[Any]]
    sort_columns: list[Optional[int]]
    order_by: list[list[Any]]  # what each row is sorted on: a month by its date, not its name
    if ref.op is None:
        if by or ref.per:
            raise RefError('grouping needs "op": how to combine the rows of each group', "op")
        picked = picked or list(range(len(names)))
        header = [_display(names[c], names) for c in picked]
        body = [[data.numbers(c)[r] if isinstance(data.cells(c)[r], (int, Decimal)) and data.columns[c].type == "number"
                 else data.cells(c)[r] for c in picked] for r in rows]
        sort_columns = list(picked)
        order_by = body
        note.what = "" if len(picked) == len(names) else _listed([names[c] for c in picked], 6)
    else:
        if not by:  # columns that aren't numbers are what to group by
            by = [c for c in picked if data.columns[c].type != "number"]
            codes = [c for c in picked if c not in by and _CODE_NAME.search(names[c])]
            if len(by) + len(codes) < len(picked):  # a year or an id next to a value is a group too
                by = [c for c in picked if c in by or c in codes]
        values = [c for c in picked if c not in by]
        if not values and ref.op != "count":
            raise RefError(f'"columns" needs a column to {ref.op}', "columns")
        for c in values:
            _check_op(data, c, ref.op, "columns", dates=True)
        group_keys = []
        group_labels = []
        for c in by:
            keys, labels = _labels(data, c, rows, ref.per if data.columns[c].type == "date" else None)
            group_keys.append(keys)
            group_labels.append(labels)
        if ref.per and not any(data.columns[c].type == "date" for c in by):
            raise RefError(f"there is no date column to group per {ref.per}", "per")
        groups: dict[tuple[Any, ...], list[int]] = {}
        for n, r in enumerate(rows):
            groups.setdefault(tuple(k[n] for k in group_keys), []).append(r)
        orders = [{k: i for i, k in enumerate(_ordered(data, c, keys, ref.per if data.columns[c].type == "date" else None))} for c, keys in zip(by, group_keys)]
        ordered = sorted(groups, key=lambda key: tuple(o[k] for o, k in zip(orders, key)))
        header = [_display(names[c], names) for c in by] + ([_heading(names[c], names, ref.op) for c in values] or ["count"])
        body = [[labels[k] for labels, k in zip(group_labels, key)]
                + ([_compute(data, c, ref.op, groups[key]) for c in values] or [len(groups[key])]) for key in ordered]
        sort_columns = [*by, *(values or [None])]
        order_by = [[*(None if k is None else o[k] for o, k in zip(orders, key)), *row[len(by):]] for key, row in zip(ordered, body)]
        note.what = _described(data, values, ref.op, [names[c] if data.columns[c].type != "date" or not ref.per else ref.per for c in by])
        note.extra.extend(_skipped(data, values, rows))
    ends, by_what = "first", ""
    if ref.sort:
        body, ends, by_what = _sorted_rows(ref.sort, data, sort_columns, body, order_by)
    total, limit = len(body), _limit(ref.limit)
    shown = min(total, limit or MAX_TABLE_ROWS, MAX_TABLE_ROWS)
    if shown < total:
        note.extra.append(f"{ends} {shown} of {total:,} rows{by_what} shown")
    units = [data.columns[c].unit if c is not None and ref.op not in ("count", "distinct") else None for c in sort_columns]
    header = [f"{h} ({u})" if u else h for h, u in zip(header, units)]
    return {"columns": header, "rows": [[_cell(v) for v in row] for row in body[:shown]], "caption": ref.caption, "source": note.text()}


def _sorted_rows(sort: str, data: Data, columns: Sequence[Optional[int]], body: list[list[Any]], order_by: list[list[Any]]) -> tuple[list[list[Any]], str, str]:
    name, down = _direction(sort)
    names = [data.columns[c].name if c is not None else "count" for c in columns]
    at = _match(name, names)
    if at is None and name.lower() in ("desc", "descending", "asc", "ascending"):  # of the last column with values
        down = name.lower().startswith("desc")
        numbers = [i for i, c in enumerate(columns) if c is None or data.columns[c].type == "number"]
        numbers = [i for i in numbers if not _CODE_NAME.search(names[i])] or numbers
        if len(numbers) > 1:
            raise RefError(f'say which column to sort by, like "sort": "-{_line(names[numbers[0]])}"', "sort")
        at = numbers[0] if numbers else None
    if at is None:
        raise RefError(f"can't sort by {_line(name)!r}; the table has {_listed(names)}", "sort")

    def key(value: Any) -> Any:
        number = to_number(value)
        return (0, number, "") if number is not None else (1, Decimal(0), str(value).casefold())

    rows = list(range(len(body)))
    known = [r for r in rows if order_by[r][at] is not None]
    known.sort(key=lambda r: key(order_by[r][at]), reverse=down)
    column = columns[at]
    kind = "number" if column is None or at >= len(body[0]) else data.columns[column].type
    ends = {"number": ("lowest", "highest"), "date": ("earliest", "latest")}.get(kind, ("first", "last"))[down]
    return [body[r] for r in known + [r for r in rows if order_by[r][at] is None]], ends, f" by {names[at]}"


def _headline(data: Data, name: Optional[str], op: Optional[str], where: Optional[Mapping[str, Any]], path: str) -> tuple[Any, Optional[int], list[int], list[str]]:
    """One value: ``(value, column, rows, filters)``."""
    rows, filters = _filter(data, where)
    if not name and op != "count":
        raise RefError(f'"{path}" is missing: the column to read', path)
    column = None
    if name and not (op == "count" and name.lower() in ("count", "*") and _match(name, [c.name for c in data.columns]) is None):
        column = _column(data, name, path)
    if op is None:
        assert column is not None
        if len(rows) != 1:
            raise RefError(f'{len(rows):,} rows match; say how to combine them with "op", or pick one row with "where"', "op")
        number = data.numbers(column)[rows[0]] if data.columns[column].type == "number" else None
        value = number if number is not None else data.cells(column)[rows[0]]
        value = _word(value) if isinstance(value, bool) else value
    elif column is None:
        value = len(rows)
    else:
        _check_op(data, column, op, path, dates=True)
        value = _compute(data, column, op, rows)
    if value is None:
        raise RefError(f"{data.columns[column].name if column is not None else 'the value'} is missing here", path)
    return value, column, rows, filters


def _stat(ref: StatRef, data: Data) -> dict[str, Any]:
    value, column, rows, filters = _headline(data, ref.value, ref.op, ref.where, "value")
    unit = data.columns[column].unit if column is not None and ref.op not in ("count", "distinct") else None
    text, after = _written(value, unit, name=data.columns[column].name if column is not None and not ref.op else "")
    note = _Note(data, _described(data, [column] if column is not None else [], ref.op, []), filters)
    if column is not None and ref.op:
        note.extra.extend(_skipped(data, [column], rows))
    props: dict[str, Any] = {"label": ref.label, "value": text, "unit": after, "help": ref.help, "source": note.text()}
    if ref.help and (has_number(ref.help) or any(c.isnumeric() for c in ref.help) or _NUMBER_WORD.search(ref.help)):
        del props["help"]  # a figure the model typed
    if ref.vs:
        before, _, _, _ = _headline(data, ref.value, ref.op, {**(ref.where or {}), **ref.vs}, "value")
        if not isinstance(value, (Decimal, int)) or not isinstance(before, (Decimal, int)):
            raise RefError("only numbers can be compared with vs", "vs")
        change = Decimal(value) - Decimal(before)
        if unit == "%":
            delta = f"{change:+,.1f} pt"
        elif before:
            delta = f"{change / abs(Decimal(before)) * 100:+,.1f}%"
        else:
            delta = "+" * (change > 0) + _written(change, unit)[0]
        props["delta"] = delta
        props["trend"] = "up" if change > 0 else "down" if change < 0 else "flat"
        props["help"] = "vs " + _listed([v for v in ref.vs.values() if not isinstance(v, (Mapping, list))] or list(ref.vs))
    return props


def _keyvalue(ref: KeyValueRef, data: Data) -> dict[str, Any]:
    rows, filters = _filter(data, ref.where)
    names = [c.name for c in data.columns]
    picked = _columns(data, ref.columns, "columns") or list(range(len(names)))
    if ref.op is None and len(rows) != 1:
        raise RefError(f'{len(rows):,} rows match and keyvalue shows one; pick it with "where", or use a table', "where")
    items = []
    for c in picked:
        unit = data.columns[c].unit if ref.op not in ("count", "distinct") else None
        if ref.op is None:
            value = data.cells(c)[rows[0]]
            if unit and to_number(value) is not None:
                value = to_number(value)
        else:
            _check_op(data, c, ref.op, "columns", dates=True)
            value = _compute(data, c, ref.op, rows)
        if unit and isinstance(value, (Decimal, int)) and not isinstance(value, bool):
            text, after = _written(value, unit)
            value = text + (after if after == "%" else f" {after}" if after else "")
        items.append({"key": _heading(names[c], names, ref.op), "value": _cell(value)})
    note = _Note(data, f"{_OP_NAMES[ref.op]} of each" if ref.op else "", filters)
    return {"items": items, "source": note.text()}


_PERCENT_NAME = re.compile(r"percent|pct|%", re.I)


def _progress(ref: ProgressRef, data: Data) -> dict[str, Any]:
    value, column, rows, filters = _headline(data, ref.value, ref.op, ref.where, "value")
    if not isinstance(value, (Decimal, int)):
        raise RefError("progress needs a number", "value")
    what = [column] if column is not None else []
    props: dict[str, Any] = {"value": _num(value), "label": ref.label}
    if ref.max and to_number(ref.max) != 100:
        if to_number(ref.max) is not None:
            raise RefError('"max" must be a column, not a number you type', "max")
        top, top_column, _, _ = _headline(data, ref.max, ref.op, ref.where, "max")
        if not isinstance(top, (Decimal, int)) or top <= 0:
            raise RefError("the goal must be a number above zero", "max")
        props["max"] = _num(top)
        what += [top_column] if top_column is not None else []
    elif column is None or ref.op in ("sum", "count", "distinct") or not (data.columns[column].unit == "%" or _PERCENT_NAME.search(data.columns[column].name)) or not 0 <= value <= 100:
        raise RefError('"max" is missing: the column with the goal. Only a percentage can do without', "max")
    elif value and all(abs(n) <= 1 for n in data.numbers(column) if n is not None):
        raise RefError(f"{data.columns[column].name} holds fractions, and a progress bar counts to 100; register them times 100", "value")
    props["source"] = _Note(data, _described(data, what, ref.op, []), filters).text()
    return props


def _json(ref: JsonRef, data: Data) -> dict[str, Any]:
    rows, filters = _filter(data, ref.where)
    if ref.op:
        raise RefError("json shows rows as they are; use a table to combine them", "op")
    shown = rows[: min(_limit(ref.limit) or MAX_JSON_ROWS, MAX_JSON_ROWS)]
    note = _Note(data, "", filters)
    if len(shown) < len(rows):
        note.extra.append(f"{len(shown)} of {len(rows):,} rows shown")
    records = [{c.name: _cell(data.cells(i)[r]) for i, c in enumerate(data.columns)} for r in shown]
    title = " · ".join(p for p in (ref.title or "", note.text() or "") if p)
    return {"data": records, "title": title or None}


_BUILDERS: dict[str, Callable[[Any, Data], dict[str, Any]]] = {
    "chart": _chart, "table": _table, "stat": _stat, "keyvalue": _keyvalue, "progress": _progress, "json": _json,
}


# ------------------------------------------------------------------ entry points
def _is_reference(name: str, payload: Mapping[str, Any], datasets: DataSets) -> bool:
    data = payload.get("data") or payload.get("dataset")
    if isinstance(data, str) and data.strip():
        # with the switch off, any other text is the model's own value, as it always was
        return datasets.strict or _match(data.strip(), list(datasets)) is not None
    if name == "stats":
        items = payload.get("items")
        return isinstance(items, list) and any(isinstance(i, Mapping) and _is_reference("stat", i, datasets) for i in items)
    if data or len(datasets) != 1:
        return False
    # the id left out while only one dataset exists: nothing else it could mean
    if name == "chart":
        return isinstance(payload.get("x"), str) and "series" not in payload
    names = [c.name for c in next(iter(datasets.values())).columns]
    if name in ("stat", "progress"):
        value = payload.get("value")
        return isinstance(value, str) and (datasets.strict or _asks(payload)) and _match(value, names) is not None
    if name == "table" and not payload.get("rows"):
        return _is_name(payload.get("columns")) and any(_match(n, names) is not None for n in _names(payload["columns"]))
    return False


_ASKING = ("where", "op", "by", "per", "vs")


def _asks(payload: Mapping[str, Any]) -> bool:
    """Whether typed props also say how to work something out, so they were meant as a reference."""
    return any(not _empty(payload.get(k)) for name in _ASKING for k in (name, *_ALIASES.get(name, ())))


def _check_keys(model: type[Model], payload: Mapping[str, Any], ref: Any, data: Data) -> None:
    """Refuse a key that would be left out although it seems to say which numbers to show."""
    names = [c.name for c in data.columns]
    used = {_match(_direction(n)[0], names) for prop in ("x", "y", "by", "columns", "value", "max", "sort")
            for n in _names(getattr(ref, prop, None))}
    shows_all = model is JsonRef or (model in (TableRef, KeyValueRef) and not ref.columns)
    settled = {other: getattr(ref, name) for name, others in _ALIASES.items() if name in model.model_fields for other in others}
    for key, value in payload.items():
        key = str(key)
        if key in model.model_fields or key == "ui" or key.startswith("__") or _empty(value):
            continue
        if key in settled and (_plain_op(settled[key]) == _plain_op(value) or not (_fold(key) in _TYPED | _LOOKS)):
            continue  # it was read under its other name
        if _is_own_id(data, key, value, names):
            continue
        column = _match(key, names)
        if column is not None and not _only_looks(data, column, value):
            raise RefError(f'to pick rows by {names[column]}, put it in "where"', f"where.{names[column]}")
        if _fold(key) in _TYPED and not shows_all:
            other = next((n for n in _leaves(value) if _match(n, names) not in (None, *used)), None)
            if other is not None:
                raise RefError(f'"{_line(key)}" names {_line(other, 40)}, which the rest doesn\'t use; say it once', key)
        if _fold(key) in _TYPED or any(isinstance(v, Mapping) for v in (value if isinstance(value, list) else [value])):
            stray = next((n for n in _leaves(value) if _only_elsewhere(data, n, used, names)), None)
            if stray is not None:
                raise RefError(f'"{_line(key)}" says {_line(stray, 40)}; to pick rows, use "where"', key)
        if not _usable(_fold(key), value, names, used):
            raise RefError(f'what "{_line(key)}" holds isn\'t read here; write "where", "op" and column names beside "data"', key)


_MEANING = frozenset(re.sub(r"_", "", k).casefold() for name in ("where", "op", "by", "per", "sort", "vs") for k in (name, *_ALIASES.get(name, ()))) | {"limit", "top", "order"}


def _usable(key: str, value: Any, names: Sequence[str], used: set[Optional[int]]) -> bool:
    """Whether ``value`` is something a left-out key could hold: a plain value or list, typed series
    or rows, or settings. An object of any other shape may be a filter, so it isn't left out."""
    items = value if isinstance(value, list) else [value]
    if not any(isinstance(i, (Mapping, list)) for i in items):
        return True
    if key == "series" and isinstance(value, list):  # [{"name": "EU", "data": [1, 2]}]
        return all(isinstance(i, Mapping) and {_fold(str(k)) for k in i} <= _LOOKS | {"data", "values"}
                   and has_number(i.get("data", i.get("values"))) for i in items)
    if key in ("rows", "values") and isinstance(value, list):  # [["Jan", 1]] or [{"month": "Jan", "revenue": 1}]
        def row(item: Any) -> bool:
            if isinstance(item, list):
                return not any(isinstance(c, (Mapping, list)) for c in item)
            return isinstance(item, Mapping) and has_number(list(item.values())) and not any(
                isinstance(c, (Mapping, list)) for c in item.values()) and {_match(str(k), names) for k in item} >= used - {None} and not (
                {_match(str(k), names) for k in item} - used - {None})
        return all(row(i) for i in items)
    return key in _NESTING and not any(_fold(k) in _MEANING or _match(k, names) is not None for k in _inner_keys(value))


def _only_elsewhere(data: Data, text: str, used: set[Optional[int]], names: Sequence[str]) -> bool:
    """Whether ``text`` is a value of a column the reference doesn't use, and of none that it does."""
    if _match(text, names) is not None:
        return False
    found = {i for i, c in enumerate(data.columns) if c.type in ("text", "date") and data.values_like(i, text)}
    return bool(found) and not found & used


def _is_own_id(data: Data, key: str, value: Any, names: Sequence[str]) -> bool:
    """Whether ``id`` names the component, as in ``"id": "sales-chart"``, and not a row."""
    if key != "id" or _match(key, names) is None:
        return key == "id"
    try:
        return not _equals(data, _match(key, names), value)  # type: ignore[arg-type]
    except RefError:
        return True


def _only_looks(data: Data, column: int, value: Any) -> bool:
    """``"units": "USD"`` beside a number column called ``units``, or ``"legend": true``: not a filter."""
    kind = data.columns[column].type
    if isinstance(value, bool):
        return kind != "boolean"
    return kind == "number" and isinstance(value, str) and not has_number(value)


def _leaves(value: Any, depth: int = 4) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, (list, Mapping)) and depth:
        for item in value.values() if isinstance(value, Mapping) else value:
            yield from _leaves(item, depth - 1)


def _inner_keys(value: Any, depth: int = 4) -> Iterator[str]:
    if isinstance(value, Mapping):
        yield from (str(k) for k, v in value.items() if not _empty(v))
    if isinstance(value, (list, Mapping)) and depth:
        for item in value.values() if isinstance(value, Mapping) else value:
            yield from _inner_keys(item, depth - 1)


def _resolve(name: str, payload: Mapping[str, Any], datasets: DataSets, left_out: Mapping[str, Any] = {}) -> Grounded:
    if name == "stats":
        return _resolve_stats(payload, datasets, left_out)
    given = dict(payload)
    if not isinstance(given.get("data") or given.get("dataset"), str) and len(datasets) == 1:
        given["data"] = next(iter(datasets))
    model = REFERENCE_MODELS[name]
    try:
        ref = model.model_validate(given)
    except ValidationError as exc:
        errors = exc.errors(include_url=False)
        raise RefError(_first_error(exc),
                       ".".join(str(p) for p in errors[0].get("loc", ())) if errors else "") from None
    data = _find(datasets, ref.data.strip())  # type: ignore[attr-defined]
    _check_keys(model, {**left_out, **given}, ref, data)
    props = {k: v for k, v in _BUILDERS[name](ref, data).items() if v is not None}
    shown = ref.model_dump(mode="json", exclude_none=True)
    shown["data"] = data.id
    return Grounded(props, {"ui": name, **shown})


def _resolve_stats(payload: Mapping[str, Any], datasets: DataSets, left_out: Mapping[str, Any]) -> Grounded:
    items = payload.get("items")
    if not isinstance(items, list) or not items:
        raise RefError('"items" must be a list of stats', "items")
    try:
        shared = _settle({k: v for k, v in payload.items() if k not in ("ui", "id", "items", "title", "label", "caption", "help", "unit", "delta", "trend")}, _Reference)
    except ValueError as exc:
        raise RefError(str(exc), "where") from None
    props, refs, sources = [], [], []
    for i, item in enumerate(items):
        if not isinstance(item, Mapping):
            raise RefError("every item must be an object", f"items.{i}")
        try:
            item = _with_shared(shared, item)
            one = ground_builtin("stat", item, datasets, {k: v for k, v in left_out.items() if k not in item})
        except RefError as exc:
            raise RefError(f"stat {i + 1}: {exc}", f"items.{i}.{exc.path}".rstrip(".")) from None
        source = one.props.pop("source", None)
        if source and source not in sources:
            sources.append(source)
        props.append(one.props)
        refs.append({k: v for k, v in (one.ref or {"ui": "stat", **one.props}).items() if k != "ui"})
    return Grounded({"items": props, "source": _joined(sources)}, {"ui": "stats", "items": refs})


def _with_shared(shared: Mapping[str, Any], item: Mapping[str, Any]) -> dict[str, Any]:
    """One stat with what the row says for all of them. Filters add up; the stat's own wins on a column."""
    try:
        own = _settle(dict(item), StatRef)
        both = [StatRef.model_validate({"data": "-", "label": "-", "where": w}).where or {} for w in (shared.get("where"), own.get("where"))]
    except ValueError as exc:
        raise RefError(_first_error(exc), "where") from None
    merged = {**shared, **{k: v for k, v in own.items() if v is not None}}
    if both[0] or both[1]:
        merged["where"] = {**both[0], **both[1]}
    return merged


def _first_error(exc: ValueError) -> str:
    return format_errors(exc).replace("Value error, ", "") if isinstance(exc, ValidationError) else str(exc)


def _joined(sources: Sequence[str]) -> Optional[str]:
    """Several source lines as one: a name they all start with is said once."""
    heads = {s.split(" · ", 1)[0] for s in sources}
    if len(heads) == 1:
        rest = [s.split(" · ", 1)[1] for s in sources if " · " in s]
        return " · ".join([heads.pop(), *(["; ".join(rest)] if rest else [])])
    return "; ".join(sources) or None


def ground_builtin(name: str, payload: Mapping[str, Any], datasets: DataSets, left_out: Mapping[str, Any] = {}) -> Grounded:
    """Ground one of DyUI's own number components."""
    if _is_reference(name, payload, datasets) and (datasets.strict or len(datasets)):
        return _resolve(name, payload, datasets, left_out)
    if datasets.strict and _typed_number(name, payload, datasets):
        raise RefError(_refusal(datasets), _VALUE_PROPS[name][0])
    if datasets.strict and any(_asks(p) for p in (payload, *(payload.get("items") or [] if name == "stats" else [])) if isinstance(p, Mapping)):
        raise RefError(f'"data" is missing: which rows to read (data here: {_listed(list(datasets)) or "none"})', "data")
    return Grounded(dict(payload))


def _refusal(datasets: DataSets) -> str:
    if len(datasets):
        return f'numbers must come from the data, not from the model; write "data" and column names (data here: {_listed(list(datasets))})'
    return "numbers must come from the data, not from the model, and this conversation has no data loaded"


def _holds_children(field: Any) -> bool:
    """A prop that holds components. Each of those is checked on its own."""
    return any(isinstance(m, ChildList) for m in field.metadata)


def _ground_custom(cls: type[Component], payload: Mapping[str, Any], datasets: DataSets, left_out: Mapping[str, Any]) -> Grounded:
    """A custom component: ``data`` and ``where`` pick one row, whose columns fill the props they name."""
    info = cls.__dyui__
    fields = cls.model_fields
    if info.numbers == "model":
        return Grounded(dict(payload))
    if not info.custom and info.render_as in REFERENCE_MODELS:  # class SalesChart(ui.Chart)
        out = ground_builtin(info.render_as, payload, datasets, left_out)
        return Grounded(out.props, {**out.ref, "ui": info.name} if out.ref else None)
    children = {n for name, f in fields.items() if _holds_children(f) for n in (name, f.alias)}
    known = isinstance(payload.get("data"), str) and "data" not in fields and "where" not in fields
    if known and (datasets.strict or _match(payload["data"].strip(), list(datasets)) is not None):
        data = _find(datasets, payload["data"].strip())
        where = JsonRef.model_validate({"data": data.id, "where": payload.get("where") or payload.get("filter")}).where
        rows, _ = _filter(data, where)
        if len(rows) != 1:
            raise RefError(f'{len(rows):,} rows match and {info.name} shows one; pick it with "where"', "where")
        rest = {k: v for k, v in payload.items() if k not in ("data", "where", "filter")}
        names = [c.name for c in data.columns]
        filled = {}
        for prop in fields:
            column = _match(prop, names)
            if column is not None:
                filled[prop] = _cell(data.cells(column)[rows[0]])
        if not filled:
            raise RefError(f"no column of {data.id} is called like a prop of {info.name} ({_listed(list(fields))})", "data")
        for key, value in {**left_out, **rest}.items():
            if _match(str(key), names) is not None and key not in fields and not _is_own_id(data, key, value, names):
                raise RefError(f'to pick the row, put {_line(key)} in "where"', str(key))
        typed = {k: v for k, v in rest.items() if k in fields and k not in filled}
        if datasets.strict:
            for key, value in typed.items():
                if key not in children and has_number(value):
                    raise RefError(_refusal(datasets), key)
        ref = {"ui": info.name, "data": data.id, **({"where": where} if where else {}), **typed}
        return Grounded({**typed, **filled}, ref)
    if datasets.strict:
        for key, value in payload.items():
            if key not in children and has_number(value):
                raise RefError(_refusal(datasets), key)
    return Grounded(dict(payload))


def ground(cls: type[Component], payload: Mapping[str, Any], datasets: DataSets,
           left_out: Optional[Mapping[str, Any]] = None) -> Grounded:
    """Replace a model-written component's reference with real values, or refuse its numbers.

    Args:
        cls: The component.
        payload: Its props, as the model wrote them.
        datasets: The conversation's data.
        left_out: Keys the model wrote that the component never takes from it, such as
            ``id``. They still count when they look like a filter.

    Raises:
        RefError: If the component can't be drawn from the data.
    """
    if not datasets.active:
        return Grounded(dict(payload))
    info = cls.__dyui__
    try:
        if not info.builtin:
            return _ground_custom(cls, payload, datasets, left_out or {})
        return ground_builtin(info.name, payload, datasets, left_out or {}) if info.name in REFERENCE_MODELS else Grounded(dict(payload))
    except RefError:
        raise
    except (ArithmeticError, TypeError, ValueError, KeyError, IndexError, RecursionError):  # a bug here mustn't end the reply
        log.exception("dyui: a reference to data couldn't be resolved")
        raise RefError("this couldn't be worked out from the data") from None


# ------------------------------------------------------------------ streaming
_PREVIEW_PROPS = {"chart": ("kind", "title"), "table": ("caption",), "stat": ("label",), "stats": (), "keyvalue": (),
                  "progress": ("label",), "json": ()}


def holds_back(cls: type[Component], datasets: Optional[DataSets]) -> bool:
    """Whether a half-written component of this class must not show its values yet."""
    if datasets is None or not datasets.active:
        return False
    info = cls.__dyui__
    return info.name in REFERENCE_MODELS or (not info.builtin and info.render_as in REFERENCE_MODELS)


def preview(cls: type[Component], props: Mapping[str, Any]) -> dict[str, Any]:
    """The props safe to show while the model is still writing: no value, typed or not."""
    return {k: props[k] for k in _PREVIEW_PROPS[cls.__dyui__.render_as] if isinstance(props.get(k), str)}


def nested_errors(instance: Any) -> Iterator[str]:
    """The errors of components inside ``instance`` that couldn't be drawn."""
    from ..ui.developer import Invalid

    if isinstance(instance, Invalid):
        yield str(instance.error)
    elif isinstance(instance, Model) or isinstance(instance, Component):
        for name in type(instance).model_fields:
            yield from nested_errors(getattr(instance, name))
    elif isinstance(instance, (list, tuple)):
        for item in instance:
            yield from nested_errors(item)


def shown_values(node: Mapping[str, Any], limit: int = 40) -> Optional[str]:
    """What a resolved component shows, as short JSON, so the model can write about it."""
    props = node.get("props") or {}
    if "__ref__" not in props:
        return None
    ui = node.get("ui")
    if ui == "chart":
        labels = (props.get("labels") or [])[:limit]
        value: Any = {"labels": labels, **{s["name"]: s["data"][:limit] for s in props.get("series", [])}}
    elif ui == "table":
        value = {"columns": props.get("columns"), "rows": (props.get("rows") or [])[:limit]}
    elif ui == "json":
        return None
    else:
        value = {k: v for k, v in props.items() if not k.startswith("__") and k != "source"}
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), default=str)
