"""The rows your code supplies, so a model never has to type a number.

- :class:`Data` — one named set of rows, copied and typed when it's made.
- :class:`DataSets` — the data one conversation may use (``chat.data``).
- :func:`add_data` — register rows from inside a tool, without a ``chat`` at hand.

A model refers to the rows by id and column name; :mod:`dyui.genui.refs` checks the
reference, does the maths here in Python and builds the component.
"""
from __future__ import annotations

import json
import logging
import math
import re
import threading
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation
from typing import Any, Callable, Iterable, Iterator, Literal, Mapping, Optional, Sequence, Union

__all__ = ["Data", "DataSets", "Column", "RefError", "add_data", "current_data", "NUMBERS", "MAX_ROWS", "MAX_CELLS", "MAX_DATASETS"]

log = logging.getLogger("dyui")

Numbers = Literal["auto", "python", "model"]
NUMBERS = ("auto", "python", "model")

MAX_ROWS = 100_000
"""Most rows one :class:`Data` holds. Beyond that, aggregate in your query first."""
MAX_CELLS = 2_000_000
MAX_DATASETS = 50
"""Most datasets one conversation keeps; adding more drops the oldest."""

_ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
# A number written as text. Leading zeros mean a code (a zip, a phone), and "1e5" may be one.
_NUMBER_TEXT = re.compile(r"-?(?:0|[1-9][0-9]{0,29})(?:\.[0-9]{1,30})?")
_DATE_TEXT = re.compile(r"\d{4}-(?:0[1-9]|1[0-2])(?:-(?:0[1-9]|[12]\d|3[01])(?:[T ]\d{2}:\d{2}.*)?)?")
_HUGE = 10**300  # past this a browser shows Infinity; such a value counts as missing
_CELL_CHARS = 80  # longest cell shown to the model


class RefError(ValueError):
    """A reference that can't be drawn. The message says why, for the model and the developer.

    Attributes:
        path: The prop that is wrong.
    """

    def __init__(self, message: str, path: str = "") -> None:
        super().__init__(message)
        self.path = path


@dataclass(frozen=True)
class Column:
    """A column: its ``name``, its ``type`` (``number``, ``date``, ``boolean`` or ``text``) and ``unit``."""

    name: str
    type: str
    unit: Optional[str] = None


def _plain(value: Any) -> Any:
    """One cell as a JSON scalar (or ``Decimal``); ``None`` for anything missing."""
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value if value.strip() else None
    if isinstance(value, int):
        return int(value) if abs(value) < _HUGE else None
    if isinstance(value, float):
        return float(value) if math.isfinite(value) else None
    if isinstance(value, Decimal):
        return value if value.is_finite() and abs(value) < _HUGE else None
    if isinstance(value, (date, datetime, time)):
        try:
            text = value.isoformat()
        except ValueError:  # pandas.NaT
            return None
        return None if text == "NaT" else text
    item = getattr(value, "item", None)  # numpy scalars
    if callable(item) and getattr(value, "shape", None) == ():
        return _plain(item())
    if type(value).__name__ in ("NAType", "NaTType"):
        return None
    if not isinstance(value, (list, tuple, dict)):  # a pandas Period, a duration…
        return str(value)
    try:
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"), default=str)
    except (TypeError, ValueError):
        return str(value)


def to_number(cell: Any) -> Optional[Decimal]:
    """A cell as an exact number, or ``None`` if it isn't one."""
    if cell is None or isinstance(cell, bool):
        return None
    if isinstance(cell, Decimal):
        return cell if cell.is_finite() else None
    if isinstance(cell, int):
        return Decimal(cell)
    if isinstance(cell, float):
        return Decimal(repr(cell)) if math.isfinite(cell) else None
    if isinstance(cell, str) and _NUMBER_TEXT.fullmatch(cell.strip()):
        try:
            return Decimal(cell.strip())
        except InvalidOperation:  # pragma: no cover - the pattern already excludes these
            return None
    return None


def timestamp(text: str) -> str:
    """``2026-03-01 12:00`` written the way a date column may hold it: with a ``T``."""
    return text[:10] + "T" + text[11:] if re.match(r"\d{4}-\d{2}-\d{2} \d", text) else text


def same_text(text: str) -> str:
    """What two spellings of one value have in common."""
    return timestamp(text.strip()).casefold()


def _column_type(cells: Iterable[Any]) -> str:
    seen = [c for c in cells if c is not None]
    if not seen:
        return "text"
    if all(isinstance(c, bool) for c in seen):
        return "boolean"
    if all(to_number(c) is not None for c in seen):
        return "number"
    if all(isinstance(c, str) and _DATE_TEXT.fullmatch(c) for c in seen):
        return "date"
    return "text"


def _tabular(rows: Any, columns: Optional[Sequence[str]]) -> tuple[list[str], list[Sequence[Any]]]:
    """Column names and raw rows of any shape :class:`Data` accepts."""
    if type(rows).__name__ == "LazyFrame":
        raise ValueError("that is a LazyFrame, which holds no rows yet; call .collect() on it first")
    if hasattr(rows, "to_dicts"):  # polars
        rows = rows.to_dicts()
    elif hasattr(rows, "to_dict") and hasattr(rows, "columns"):  # pandas
        if any(name is not None for name in getattr(getattr(rows, "index", None), "names", ())):
            rows = rows.reset_index()  # groupby("region") keeps the regions in the index
        if columns is None:
            columns = [str(c) for c in rows.columns]
        rows = [{str(k): v for k, v in r.items()} for r in rows.to_dict(orient="records")]
    if isinstance(rows, Mapping):  # {"month": [...], "revenue": [...]}
        lists = {str(k): list(v) for k, v in rows.items()}
        if len({len(v) for v in lists.values()}) > 1:
            raise ValueError("every column must have the same number of values")
        rows = [dict(zip(lists, values)) for values in zip(*lists.values())]
        columns = list(columns) if columns is not None else list(lists)
    rows = list(rows)
    if len(rows) > MAX_ROWS:
        raise ValueError(f"{len(rows):,} rows is too many (at most {MAX_ROWS:,}); aggregate in your query first")
    if rows and all(isinstance(r, Mapping) for r in rows):
        known = dict.fromkeys(str(k) for r in rows for k in r)
        names = [str(c) for c in columns] if columns is not None else list(known)
        missing = [n for n in names if n not in known]
        if missing:
            raise ValueError(f"no column {missing[0]!r} in the rows (they have {', '.join(known)})")
        text_keys = [{str(k): v for k, v in r.items()} for r in rows]
        return names, [[r.get(n) for n in names] for r in text_keys]
    if columns is None:
        if not rows:
            return [], []
        raise ValueError("rows must be dicts, a dict of columns or a DataFrame; for lists of values also pass columns=[...]")
    names = [str(c) for c in columns]
    for r in rows:
        if isinstance(r, (str, bytes, Mapping)) or not hasattr(r, "__len__") or len(r) != len(names):
            raise ValueError(f"every row must have {len(names)} values, one per column")
    return names, rows


class Data:
    """A named set of rows a model can chart without seeing, or retyping, every value.

    The rows are copied and can't change afterwards.

    Args:
        id: The name the model uses (letters, digits, ``_`` and ``-``).
        rows: A list of dicts, a dict of columns, a pandas or polars DataFrame, or a list
            of value lists together with ``columns``. A DataFrame's named index becomes
            a column too.
        description: What the rows are, in a few words. The model reads it.
        columns: The columns to keep, in order (or the names for value lists). Leave out
            any column this user shouldn't see: the model can show every one you register.
        units: The unit of a column, e.g. ``{"revenue": "$", "share": "%"}``. Only your
            code can set a unit; one that the model writes is ignored.
        sample: How many rows the model sees. ``0`` shows it the column names and types,
            and no values at all.
        source: The name in the small source line under a component (default: the id).
            ``""`` leaves the line out.

    Example:
        >>> import dyui
        >>> sales = dyui.Data("sales", [{"month": "Jan", "revenue": 41200}], units={"revenue": "$"})
        >>> sales.columns[1].type
        'number'
    """

    def __init__(
        self,
        id: str,
        rows: Any,
        *,
        description: str = "",
        columns: Optional[Sequence[str]] = None,
        units: Optional[Mapping[str, str]] = None,
        sample: int = 20,
        source: Optional[str] = None,
    ) -> None:
        if not isinstance(id, str) or not _ID.fullmatch(id):
            raise ValueError(f"{id!r} can't be a data id: start with a letter, then letters, digits, _ or -")
        names, raw = _tabular(rows, columns)
        if len(raw) * len(names) > MAX_CELLS:
            raise ValueError(f"that is more than {MAX_CELLS:,} values; aggregate in your query first")
        for i, name in enumerate(names):
            if not name.strip():
                raise ValueError("every column needs a name")
            if name in names[:i]:
                raise ValueError(f"two columns are called {name!r}")
        units = dict(units or {})
        for name in units:
            if name not in names:
                raise ValueError(f"units: there is no column {name!r}")
        cells = [[_plain(r[i]) for r in raw] for i in range(len(names))]
        for i, column in enumerate(cells):  # a whole column of midnights is a column of days
            if column and all(c is None or (isinstance(c, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}T00:00:00", c)) for c in column):
                cells[i] = [c[:10] if c else None for c in column]
            if all(c is None or (type(c) is float and c.is_integer() and abs(c) < 2**53) for c in column):
                cells[i] = [None if c is None else int(c) for c in column]  # pandas turns a year column with a gap into 2024.0
        self.id = id
        self.description = _line(description or "", 400)
        self.columns = tuple(Column(n, _column_type(cells[i]), str(units[n]) if units.get(n) else None)
                             for i, n in enumerate(names))
        self.sample = max(0, int(sample))
        self.source = id if source is None else str(source)
        self._cells: tuple[tuple[Any, ...], ...] = tuple(tuple(c) for c in cells)
        self._numbers: dict[int, tuple[Optional[Decimal], ...]] = {}
        self._rows_by_value: dict[int, dict[Any, list[int]]] = {}
        self._spellings: dict[int, dict[str, list[str]]] = {}
        self._length = len(raw)

    def __len__(self) -> int:
        return self._length

    def __repr__(self) -> str:
        return f"Data({self.id!r}, {len(self)} rows: {', '.join(c.name for c in self.columns)})"

    def __str__(self) -> str:
        return self.summary()

    def same_as(self, other: "Data") -> bool:
        """Whether ``other`` holds the same columns and values."""
        return self.columns == other.columns and self._cells == other._cells

    # ------------------------------------------------------------- reading
    def cells(self, column: int) -> tuple[Any, ...]:
        """Every value of a column."""
        return self._cells[column]

    def numbers(self, column: int) -> tuple[Optional[Decimal], ...]:
        """Every value of a column as an exact number (``None`` where there is none)."""
        if column not in self._numbers:
            self._numbers[column] = tuple(to_number(c) for c in self._cells[column])
        return self._numbers[column]

    def rows_by_value(self, column: int) -> dict[Any, list[int]]:
        """Row numbers by value: exact numbers in a number column, otherwise the value's text."""
        if column not in self._rows_by_value:
            found: dict[Any, list[int]] = {}
            number = self.columns[column].type == "number"
            for i, cell in enumerate(self.numbers(column) if number else self._cells[column]):
                found.setdefault(cell if number or cell is None else str(cell), []).append(i)
            self._rows_by_value[column] = found
        return self._rows_by_value[column]

    def values_like(self, column: int, text: str) -> list[str]:
        """The column's values that differ from ``text`` only in case or outer spaces."""
        if column not in self._spellings:
            found: dict[str, list[str]] = {}
            for value in self.rows_by_value(column):
                if isinstance(value, str):
                    found.setdefault(same_text(value), []).append(value)
            self._spellings[column] = found
        return self._spellings[column].get(same_text(text), [])

    # ------------------------------------------------------------- for the model
    def summary(self) -> str:
        """What the model is told: id, columns, types and a sample.

        Return it (or ``str(data)``) from a tool, so the model knows what it can draw.
        """
        rows = "1 row" if len(self) == 1 else f"{len(self)} rows"
        out = [f"{self.id} ({rows})" + (f": {self.description}" if self.description else "")]
        out.append("  columns: " + " | ".join(
            f"{_line(c.name)} ({c.type}{', ' + _line(c.unit) if c.unit else ''})" for c in self.columns))
        shown = min(self.sample, len(self))
        if shown:
            if shown < len(self):
                out.extend(f"  {line}" for line in self._facts())
            out.append("  all rows:" if shown == len(self) else f"  first {shown} of {len(self)} rows:")
            out.extend("  " + line for line in self.csv(shown))
        return "\n".join(out)

    def _facts(self) -> Iterator[str]:
        """What a sample leaves out: the values to filter on, and the range and total of numbers."""
        for i, c in enumerate(self.columns):
            if c.type == "number":
                values = [v for v in self.numbers(i) if v is not None]
                yield f"{_line(c.name)}: min {plain_number(min(values))}, max {plain_number(max(values))}, sum {plain_number(sum(values))}"
            elif c.type in ("text", "date"):
                values = list(dict.fromkeys(v for v in self._cells[i] if v is not None))
                if c.type == "date" and values:
                    yield f"{_line(c.name)}: {min(values)} to {max(values)}"
                elif 0 < len(values) <= 20:
                    yield f"{_line(c.name)}: " + ", ".join(_line(v) for v in values)
                elif values:
                    yield f"{_line(c.name)}: {len(values)} different values"

    def csv(self, limit: Optional[int] = None) -> list[str]:
        """The first ``limit`` rows as CSV lines, header first. Long cells are cut."""
        n = len(self) if limit is None else min(limit, len(self))
        lines = [",".join(_csv(c.name) for c in self.columns)]
        for r in range(n):
            lines.append(",".join("" if col[r] is None else _csv(col[r]) for col in self._cells))
        return lines


def _line(value: Any, limit: int = _CELL_CHARS) -> str:
    """Text on one line: a cell can't add lines (or a fence) to the prompt."""
    text = " ".join(str(value).replace("```", "'''").split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _csv(value: Any) -> str:
    text = _line(value if not isinstance(value, bool) else str(value).lower())
    return '"' + text.replace('"', '""') + '"' if any(ch in text for ch in ',"') else text


def plain_number(value: Union[Decimal, int]) -> Union[int, float]:
    """An exact number as the JSON number closest to it."""
    value = Decimal(value)
    if value == value.to_integral_value() and abs(value) < Decimal(10) ** 30:
        return int(value)
    return float(value)


class _Rows:
    """What the views of one conversation's data share."""

    def __init__(self) -> None:
        self.items: dict[str, Data] = {}
        self.lock = threading.Lock()
        self.used = False


class DataSets(Mapping[str, Data]):
    """The data one conversation may use: ``chat.data``.

    A reference that a model writes is looked up here and nowhere else, so it can only
    reach rows registered for the same conversation.

    Args:
        numbers: Who supplies the numbers of model-written components: ``"python"``,
            ``"model"`` or ``"auto"`` (see :class:`dyui.App`).
    """

    def __init__(self, numbers: Numbers = "auto") -> None:
        self._rows = _Rows()
        self.taught = False
        """Whether the current reply's prompt explained references."""
        self.numbers = numbers

    def for_reply(self, numbers: Numbers) -> "DataSets":
        """The same data with a switch of its own, so one reply's setting can't change another's."""
        view = DataSets(numbers)
        view._rows = self._rows
        return view

    # ------------------------------------------------------------- the switch
    @property
    def used(self) -> bool:
        """Whether this conversation ever had data (remembered with the conversation)."""
        return self._rows.used

    @used.setter
    def used(self, value: bool) -> None:
        self._rows.used = value

    @property
    def numbers(self) -> Numbers:
        """Who supplies the numbers: ``"python"``, ``"model"`` or ``"auto"``."""
        return self._mode

    @numbers.setter
    def numbers(self, value: Numbers) -> None:
        if value not in NUMBERS:
            raise ValueError(f"numbers must be 'auto', 'python' or 'model', not {value!r}")
        self._mode = value

    @property
    def strict(self) -> bool:
        """Whether numbers typed by the model are refused right now."""
        return self._mode == "python" or (self._mode == "auto" and self.used)

    @property
    def active(self) -> bool:
        """Whether references mean anything in this conversation."""
        return self.strict or bool(self._rows.items)

    # ------------------------------------------------------------- registering
    def add(self, id: Union[str, Data], rows: Any = None, *, keep: bool = False, **options: Any) -> Data:
        """Register rows, replacing earlier ones with the same id.

        Args:
            id: The name the model will use, or a :class:`Data` made earlier.
            rows: See :class:`Data`, which also takes the other ``options``.
            keep: Keep earlier data: if ``id`` is taken by other rows, the new ones get
                ``<id>_2``, ``<id>_3``… Use the returned ``.id``.

        Returns:
            The registered data. ``str()`` of it is the text to return from a tool.
        """
        data = id if isinstance(id, Data) else Data(id, rows, **options)
        if isinstance(id, Data) and (rows is not None or options):
            raise TypeError("pass a Data object on its own, without rows or options")
        with self._rows.lock:
            if keep:
                base, n = data.id, 1
                while data.id in self._rows.items:
                    if self._rows.items[data.id].same_as(data):
                        break
                    n += 1
                    data = _renamed(data, f"{base[:60]}_{n}")
            self._rows.items.pop(data.id, None)  # re-adding moves it to the end
            self._rows.items[data.id] = data
            while len(self._rows.items) > MAX_DATASETS:
                self._rows.items.pop(next(iter(self._rows.items)))
            self.used = True
        return data

    def remove(self, id: str) -> None:
        """Forget one dataset. References to it are refused from now on."""
        with self._rows.lock:
            self._rows.items.pop(id, None)

    def clear(self) -> None:
        """Forget all data. Typed numbers stay refused under ``"auto"``."""
        with self._rows.lock:
            self._rows.items.clear()

    def __getitem__(self, id: str) -> Data:
        return self._rows.items[id]

    def __iter__(self) -> Iterator[str]:
        return iter(list(self._rows.items))

    def __len__(self) -> int:
        return len(self._rows.items)

    def __repr__(self) -> str:
        return f"DataSets({', '.join(self._rows.items) or 'empty'}; numbers={self._mode!r})"


def _renamed(data: Data, id: str) -> Data:
    copy = object.__new__(Data)
    copy.__dict__.update(data.__dict__)
    copy.source = id if data.source == data.id else data.source
    copy.id = id
    return copy


_CURRENT: ContextVar[Optional[DataSets]] = ContextVar("dyui_data", default=None)


def current_data() -> Optional[DataSets]:
    """The data of the conversation being answered (``None`` outside a handler)."""
    return _CURRENT.get()


def using_data(datasets: Optional[DataSets]) -> Callable[[], None]:
    """Make ``datasets`` current for this task; returns the function that undoes it."""
    token = _CURRENT.set(datasets)
    return lambda: _CURRENT.reset(token)


def add_data(id: Union[str, Data], rows: Any = None, **options: Any) -> Data:
    """Register rows for the conversation being answered, from inside an agent's tool.

    Like ``chat.data.add`` for code that has no ``chat``. Earlier data is never replaced:
    if ``id`` is taken by other rows, the new ones get ``<id>_2`` and so on. Return
    ``str(data)`` from the tool, so the model learns the id and the columns.

    Example::

        @tool
        def forecast(city: str) -> str:
            \"\"\"Daily temperatures for a city.\"\"\"
            return str(dyui.add_data("forecast", fetch(city), description=f"{city}, next 7 days"))

    Raises:
        RuntimeError: Outside a DyUI handler.
    """
    datasets = current_data()
    if datasets is None:
        raise RuntimeError("dyui.add_data() only works while DyUI is answering a message; "
                           "in a handler you can also use chat.data.add(...)")
    return datasets.add(id, rows, keep=True, **options)
