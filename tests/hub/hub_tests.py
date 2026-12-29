"""
The tests a Python port runs over its own library through its adapter: the suite's line, and the
proofs that the reader fails the port where the suite or the library is planted wrong. Each test
that plants a fault names the hold it expects to fail, by the case or the row, and fails on a
fault of another hold and on none.

One file in every Python port, the same bytes in each (``__init__.py``). A port's
``tests/test_hub_suite.py`` holds ``globals().update(hub_tests(ADAPTER))``, and pytest collects the
tests it answers.
"""

import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from collections.abc import Callable, Iterator, Mapping
from dataclasses import replace
from functools import cache, partial
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from .suite import (
    ABSENT,
    BEGIN,
    BESIDE_LONE,
    CAPABILITIES_HEADING,
    CONTINUED,
    END,
    FAMILIES_HEADING,
    LENGTHS_HEADER,
    LIMITS_HEADING,
    LYING_STR,
    READ_HEADINGS,
    TABLED_HEADERS,
    TALLY,
    UNBROKEN_HEADING,
    WRITER_REASONS_HEADING,
    Adapter,
    Case,
    FormatAdapter,
    Hub,
    Line,
    Outcome,
    Plant,
    cells_of,
    figure,
    figure_faults,
    file_text,
    hub_root,
    judged,
    leading_names,
    lifted_options,
    marks,
    names_in,
    on_value,
    open_hub,
    other_readers,
    run,
    skipped_by,
    spelling_out_of_bounds,
)

NOTED = frozenset({"read again, nothing read", "written past the ceiling"})
"""What the tally notes that is no question asked of the library."""


TOOLS_PYTHON = "LTR8_HUB_TOOLS_PYTHON"
"""The environment's name of the interpreter the hub's tools run on, where they need a newer
Python than the tests run on: the library under test runs on the tests' own."""


def run_tool(hub: Hub, *args: str) -> subprocess.CompletedProcess[str]:
    """The hub's ``ltr8cases.py`` run with ``args``, by the interpreter ``TOOLS_PYTHON`` names, or
    the tests' own, isolated from their paths; an ``AssertionError`` where it fails, that names
    the interpreter and the variable."""
    python = os.environ.get(TOOLS_PYTHON) or sys.executable
    tool = hub.root / "conformance" / "tools" / "ltr8cases.py"
    done = subprocess.run(
        [python, "-I", str(tool), *args], capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, (
        f"the hub's tool failed on {python}: {done.stderr.strip()}; where it needs a newer Python"
        f" than the tests', {TOOLS_PYTHON} names one to run it on"
    )
    return done


def _copy(hub: Hub, out: Path) -> Path:
    """A copy of the hub's ``conformance/`` under ``out``, with a ``PIN`` of the adapter's pin, as
    a fetch leaves one: a git checkout of the hub holds no ``PIN``."""
    shutil.copytree(hub.root / "conformance", out / "conformance")
    (out / "PIN").write_text(hub.adapter.pin + "\n", encoding="ascii")
    return out


def _flipped(outcome: Outcome) -> Outcome:
    """Another answer in place of the library's: a refusal in place of a value, and a value that
    is no answer of any case in place of a refusal."""
    if outcome.ok:
        return Outcome(raised=RuntimeError("planted"))
    return Outcome(value=object())


def _flip_one(name: str, member: str, tallied: str, outcome: Outcome) -> Outcome:
    return _flipped(outcome) if tallied == name else outcome


def _line_of(hub: Hub, select: Callable[[Case], bool]) -> Line:
    """A run of the cases ``select`` takes alone, beside the faults of the suite's files and of
    the README; nothing that only a run of every case could clear is held."""
    for family in hub.families:
        family.cases = [c for c in family.cases if select(c)]
    return run(hub, figures=False, whole=False)


def _held_by(
    line: Line, failed: set[str], words: tuple[str, ...], also: frozenset[str] = frozenset()
) -> list[str]:
    """What departs from a plant's named hold: a case failed but those named and those ``also``
    names, which may fail or pass; a case named that passed; a fault of no hold ``words`` names;
    and no fault of each hold it names."""
    out = [f"failed, and not named: {i}" for i in sorted(set(line.failed) - failed - also)]
    out += [f"named, and passed: {i}" for i in sorted(failed - set(line.failed))]
    out += [f"a fault of another hold: {f}" for f in line.faults if not any(w in f for w in words)]
    out += [f"no fault of {w!a}" for w in words if not any(w in f for f in line.faults)]
    return out


_Planted = tuple[str | None, set[str], tuple[str, ...], str]
"""A plant of a case: its line (None for the line the tool planted), the cases that fail, the
holds whose faults it gives, and what it is."""
_CAPABILITY_COUNTS = ("README.md: the capability ", "the capability ")
"""The fault of a capability's count, which a row of a README table dropped may move."""


def _past_the_end(case: dict[str, Any]) -> bool:
    """Whether a case's refusal names an index past the end of its text."""
    index = (case.get("refused") or {}).get("index")
    text = case.get("input")
    length = len(case["octets"]) // 2 if "octets" in case else len(text or "")
    return type(index) is int and index > length


def _case_line(case: dict[str, Any]) -> str:
    """A case's line, as the contract lays it out."""
    return file_text("f", "A.", [case]).split("\n")[1]


def _answer_plants(hub: Hub, original: Path, planted: Path, name: str) -> list[_Planted]:
    """What an answer the hub's tool plants asks: the case fails, and each capability the plant
    moves the case into or out of is a fault of the README's count of it, by its name. Where the
    plant moves an index past the end of the text, that is a fault of the case alone, by its words,
    and the index is planted once more inside the text, where the case fails."""
    was = json.loads(_lines_by_id(original)[name][1].rstrip(","))
    now = json.loads(_lines_by_id(planted)[name][1].rstrip(","))
    if _past_the_end(now):
        index = was["refused"]["index"]
        inside = {**was, "refused": {**was["refused"], "index": index - 1 if index else 1}}
        return [
            (None, set(), (f"case {name}: its index is past the end of its text",), "as planted"),
            (_case_line(inside), {name}, (), "its index planted inside the text"),
        ]
    return [(None, {name}, (), "as planted")]


Expected = tuple[set[str], tuple[str, ...], Callable[[Case], bool]]

# Each note of the hub's tool, by its words: the cases a run of what it planted fails, the holds
# whose faults it gives (the first among them), and the cases that run judges. A note of no row is
# a plant the reader has not been taught, and fails the test.
_NOTES: tuple[tuple[str, Callable[[re.Match[str]], Expected]], ...] = (
    (
        r"(?P<id>[a-z0-9][a-z0-9.-]*)",
        lambda m: ({m["id"]}, (), _of_id(m["id"])),
    ),
    (
        r"(?P<file>\S+\.json): keys out of order in \S+",
        lambda m: (set(), (f"{m['file']}: its layout departs",), _of_file(m["file"])),
    ),
    (
        r"(?P<file>\S+\.json): a second space after a comma",
        lambda m: (set(), (f"{m['file']}: its layout departs",), _of_file(m["file"])),
    ),
    (
        r"(?P<file>\S+\.json): the id (?P<id>\S+) repeated",
        lambda m: (set(), (f"the id {m['id']} appears 2 times",), _of_file(m["file"])),
    ),
    (
        r"(?P<file>\S+\.json): a byte beyond ASCII in about",
        lambda m: (
            set(),
            (f"{m['file']}: a byte is neither printable ASCII nor a line feed",),
            _of_file(m["file"]),
        ),
    ),
    (
        r"(?P<id>\S+): the count dropped from a refusal for a length",
        lambda m: (set(), (f"case {m['id']}: a refusal for",), _of_id(m["id"])),
    ),
    (
        r"(?P<id>\S+): the count set to the \S+ it names",
        lambda m: ({m["id"]}, (), _of_id(m["id"])),
    ),
    (
        r"(?P<id>\S+): the count moved by one from the text's code points",
        lambda m: ({m["id"]}, (), _of_id(m["id"])),
    ),
    (
        r"(?P<id>\S+): a count put beside a length of two units the text is within",
        lambda m: (set(), (f"case {m['id']}: a read's refusal of a length",), _of_id(m["id"])),
    ),
    (
        r"(?P<id>\S+): the count dropped where a length of two units needs one",
        lambda m: (set(), (f"case {m['id']}: a refusal for",), _of_id(m["id"])),
    ),
    (
        r"(?P<id>\S+): a count beside (?P<c>\S+)",
        lambda m: (set(), (f"case {m['id']}: a refusal for {m['c']} holds",), _of_id(m["id"])),
    ),
    (
        r"(?P<id>\S+): options of a length beside a value that held none",
        lambda m: (set(), ("the capability write_options marks",), _of_id(m["id"])),
    ),
    (
        r"(?P<id>\S+): an accepted text's max_length set below its length",
        lambda m: ({m["id"]}, (), _of_id(m["id"])),
    ),
    (
        r"README\.md: the row of the writer's reason (?P<r>\S+) dropped",
        lambda m: (
            set(),
            (
                f"the writer's reason {m['r']}, which no row of its table The writer's reasons",
                f"the format has no reason '{m['r']}'",
            ),
            _none,
        ),
    ),
    (
        r"README\.md: the row of the constraint (?P<c>\S+) no write breaks dropped",
        lambda m: (
            set(),
            (f"the constraint no write breaks {m['c']}, which no row of its table",),
            _none,
        ),
    ),
)


def _moved_marks(hub: Hub, there: Hub, name: str) -> tuple[str, ...]:
    """The fault of the README's count of each capability a case planted marks and did not, or
    did and does not, by its name."""
    before = next(c for c in hub.cases if c.id == name)
    after = next((c for c in there.cases if c.id == name), None)
    if after is None:
        return ()
    moved = marks(hub, before) ^ marks(there, after)
    return tuple(f"the capability {c} marks" for c in sorted(moved))


def asked_first(hub: Hub) -> dict[str, Case]:
    """The first case that asks each entry point, found by the tally of a judgment of each case
    the run judges: none that a declaration skips."""
    found: dict[str, Case] = {}
    for case in hub.cases:
        if skipped_by(hub, case):
            continue
        judged(hub, case)
        for name in TALLY.case:
            found.setdefault(name, case)
    return found


def left_out(fa: FormatAdapter, case: Case, name: str) -> str | None:
    """The entry of a case's format, or the reader's step, that a name of the tally asks: a step
    (``read back``, ``read again``) by its own name, and an entry by the name its form or a value
    read again adds to; None of a name that is neither, as a ``by`` name."""
    members = {
        *(e.name for e in fa.reads),
        *(w.name for w in fa.writes),
        *(w.check for w in fa.writes if w.check),
        *(() if fa.write_text is None else (fa.write_text.name, fa.write_text.check)),
        *(fa.more_required(case) if fa.more_required is not None else ()),
        fa.factory,
        "read back",
        "read again",
    }
    for member in (name, name.split("(", 1)[0].removesuffix(" again")):
        if member in members:
            return member
    return None


def caller_sample(hub: Hub) -> list[Case]:
    """Refused cases a caller's refusal is asked of, and that are run: of a format that takes a
    caller's refusal, a text refused and not its options, listed as no difference, which the port
    may accept, and skipped by no declaration; every
    one where they are few, and a sample of about 64 spread over the suite where they are many."""
    asked = [
        c
        for c in hub.cases
        if c.refused is not None
        and not c.options_refused
        and c.format in hub.adapter.formats
        and hub.adapter.formats[c.format].protocols is not None
        and not skipped_by(hub, c)
        and c.id not in hub.adapter.differences
    ]
    step = max(1, len(asked) // 64)
    return asked[::step]


def _of_id(name: str) -> Callable[[Case], bool]:
    return lambda case: case.id == name


def _of_file(file: str) -> Callable[[Case], bool]:
    return lambda case: case.file == file


def _none(case: Case) -> bool:
    return False


def _expected(note: str) -> Expected | None:
    for pattern, expected in _NOTES:
        if (m := re.fullmatch(pattern, note)) is not None:
            return expected(m)
    return None


_UNBROKEN_DROPPED = r"README\.md: the row of the constraint \S+ no write breaks dropped"
_WRITER_REASON_DROPPED = r"README\.md: the row of the writer's reason (?P<r>\S+) dropped"


def planted_none(note: str) -> bool:
    """Whether a note of the hub's tool says it planted nothing of a kind, as of a suite with no
    write ("so none planted") or no file of two cases ("none of that kind planted"): a note, held
    to nothing, and no plant."""
    return note.endswith((" so none planted", " none of that kind planted"))


def expected_of(hub: Hub, note: str) -> Expected | None:
    """What a plant of the hub's tool asks of the reader, by its note and the hub it is planted
    in. The table of the constraints no write breaks is one the README states only with a row, so
    the drop of its one row is the fault of a table of no row, exactly, and the listing is not
    held to it. A writer's reason that is also a reason of a read is still a reason of the format
    when its row is dropped, so its drop is the fault of the listing alone; and where the README
    counts it as a capability of its own, of that count too, since no case is then of it, and no
    fault of a case's file keeps the count from being held. A writer's reason the adapter gives by
    a limit is then no writer's reason, which is a fault of the drop too."""
    expected = _expected(note)
    if (
        expected is not None
        and re.fullmatch(_UNBROKEN_DROPPED, note)
        and hub.readme is not None
        and len(hub.readme.unbroken) == 1
    ):
        return set(), (f"its section {UNBROKEN_HEADING} has a table of no row",), _none
    dropped = re.fullmatch(_WRITER_REASON_DROPPED, note)
    if expected is not None and dropped is not None and hub.readme is not None:
        reason = dropped["r"]
        of = {f for row in hub.readme.writer_reasons if row.name == reason for f in row.formats}
        failed, words, select = expected
        if any(reason in hub.formats[f].listing.reasons for f in of if f in hub.formats):
            words = words[:1]
            if reason in hub.readme.capabilities:
                words += (f"the capability {reason} marks",)
        if any(reason in fa.writer_limits for fa in hub.adapter.formats.values()):
            words += (f"the adapter gives {reason} of ",)
        return failed, words, select
    return expected


def _may_fail(hub: Hub, note: str, failed: set[str], words: tuple[str, ...]) -> frozenset[str]:
    """The case a plant of one case names a fault of the suite in, which may also fail as a case:
    a ``max_length`` planted beside a value written in more code points than it fails a port that
    writes it under its options, beside the fault the reader names."""
    head = note.split(": ", maxsplit=1)[0]
    if failed or not words or head not in {c.id for c in hub.cases}:
        return frozenset()
    return frozenset({head})


def _lines_by_id(directory: Path) -> dict[str, tuple[str, str]]:
    """Each case's line of the files of ``directory``, by its id, with its file."""
    out: dict[str, tuple[str, str]] = {}
    for path in sorted(directory.glob("*.json")):
        for line in path.read_text(encoding="latin-1").split("\n")[1:-2]:
            try:
                case = json.loads(line.rstrip(","))
            except ValueError:
                continue
            if isinstance(case, dict) and isinstance(case.get("id"), str):
                out.setdefault(case["id"], (path.name, line))
    return out


def _one_plant(
    original: Path, planted: Path, note: str, out: Path, line: str | None = None
) -> Path:
    """A copy of the suite with the one plant ``note`` names, of the planted files: the README, a
    file, or a case's line in its file, or the line given in its place."""
    shutil.copytree(original.parent.parent, out, ignore=shutil.ignore_patterns(".git"))
    cases = out / "conformance" / "cases"
    head = note.split(": ", maxsplit=1)[0]
    if head == "README.md" or head.endswith(".json"):
        shutil.copyfile(planted / head, cases / head)
        return out
    name = head.split(":")[0]
    file, tool_line = _lines_by_id(planted)[name]
    was = _lines_by_id(original)[name][1]
    if line is not None:
        tool_line = line + ("," if was.endswith(",") else "")
    path = cases / file
    text = path.read_text(encoding="latin-1")
    assert text.count(was) == 1, f"the case {name} is not once in {file}"
    path.write_bytes(text.replace(was, tool_line).encode("latin-1"))
    return out


# -- the README's tables, planted ----------------------------------------------------------------


class ReadmePlant(NamedTuple):
    """A plant of the README: the table it plants, by its name in ``read_tables``; the README's
    lines planted; the words of the faults it gives, each of which the run holds; the names one
    of which every fault holds, where it drops or renames a row, and None where it moves a figure;
    and the words of a fault a row may give beside them, which names none of them."""

    table: str
    lines: list[str]
    words: tuple[str, ...]
    names: tuple[str, ...] | None
    also: tuple[str, ...] = ()


class ReadTable(NamedTuple):
    """A table of the README the reader reads: its name, which is its section's heading, and its
    place among the section's tables where the section has more than one; its section's heading;
    its head's cells; and the line of each of its rows."""

    name: str
    heading: str
    head: list[str]
    rows: list[int]


PLANTED_NAME = "planted_name"
"""The name a plant gives a row of a table, in place of its own."""

_ALL_FORMATS = "gives it to all"
"""The words of the fault of a row that gives a name to every format, which a format dropped from
the tables, or a name added to them, moves."""


def _tables(lines: list[str]) -> Iterator[tuple[str, list[str], list[int]]]:
    """Each table outside the contract: its section's heading, its head's cells, and the line of
    each of its rows."""
    heading, inside = "", False
    head: list[str] | None = None
    rows: list[int] = []
    for at, line in enumerate([*lines, ""]):
        if line == BEGIN:
            inside = True
        if inside:
            inside = line != END
            continue
        if line.startswith("|"):
            if head is None:
                head, rows = cells_of(line), []
            elif not set(line) <= set("|-: "):
                rows.append(at)
            continue
        if head is not None:
            yield heading, head, rows
            head = None
        if line.startswith("## "):
            heading = line[3:]


def kind_columns(heading: str, head: list[str]) -> list[tuple[int, str]]:
    """Each column of a table whose names the reader reads by the kind its header states
    (``TABLED_HEADERS``), with that kind."""
    out = []
    for column, header in enumerate(head):
        kind = TABLED_HEADERS.get(header)
        if kind is None or (kind == "format" and column != 0):
            continue
        if kind == "reason" and heading == WRITER_REASONS_HEADING:
            continue
        out.append((column, kind))
    return out


def read_tables(lines: list[str]) -> list[ReadTable]:
    """Each table of the README the reader reads: every table of a section it reads by its
    heading (``READ_HEADINGS``), and every other that has a column of a kind of name."""
    tables = list(_tables(lines))
    of_heading = Counter(heading for heading, _, _ in tables)
    seen: Counter[str] = Counter()
    out = []
    for heading, head, rows in tables:
        seen[heading] += 1
        name = heading or "the README's head"
        if of_heading[heading] > 1:
            name += f", table {seen[heading]}"
        if heading in READ_HEADINGS or kind_columns(heading, head):
            out.append(ReadTable(name, heading, head, rows))
    return out


def _moved_figure(cell: str) -> str:
    """A figure of the README, moved by one of its own unit, as the reader reads it (``figure``):
    ``16 MiB`` is moved to ``17 MiB``, and ``6,790`` to ``6,791``."""
    was = figure(cell)
    assert was is not None, f"{cell!r} is no figure the reader reads"
    number, _, unit = cell.partition(" ")
    moved = f"{int(number.replace(',', '')) + 1:,}" + (f" {unit}" if unit else "")
    assert (figure(moved) or 0) > was, (cell, moved)
    return moved


def _readme_plants(hub: Hub) -> Iterator[ReadmePlant]:
    """Each table of the README the reader reads (``read_tables``), planted. A table of a section
    the reader reads by its heading has its first row of names dropped, held to the adapter's
    listing, a fault of each of its names and every fault naming one; or, of a table of one row,
    which a drop would leave a table of no row, its first name renamed ``PLANTED_NAME``, every
    fault naming one of its names or that. A figure of a capability, a family and the families'
    total, and a ceiling, is moved by one of its unit. Any other table is planted by its own rows:
    its first row that holds a name no other row of the tables holds as a name of its kind, and
    whose cells the next row does not continue, is dropped, a fault of each such name and every
    fault naming a name of the row; where no row holds one, or the table has one row, its first
    name is renamed, a fault of ``PLANTED_NAME``. The version last."""
    lines = (hub.root / "conformance" / "cases" / "README.md").read_text(encoding="utf-8")
    lines_of = lines.split("\n")
    tables = read_tables(lines_of)

    def cell(at: int, column: int) -> str:
        cells = cells_of(lines_of[at])
        return cells[column] if column < len(cells) else ""

    def names_of(table: ReadTable, at: int) -> list[tuple[str, str]]:
        columns = kind_columns(table.heading, table.head)
        return [(kind, n) for column, kind in columns for n in leading_names(cell(at, column))]

    named: Counter[tuple[str, str]] = Counter()
    limits: set[str] = set()
    for table in tables:
        for at in table.rows:
            named.update(names_of(table, at))
            if table.heading == LIMITS_HEADING and table.head[0] == "Refusal":
                limits.update(names_in(cell(at, 0)))

    def alone(kind: str, name: str) -> bool:
        """Whether a name, dropped from its row, is no name of its kind the reader reads: a
        constraint is read with the options and the limits too."""
        if named[(kind, name)] != 1:
            return False
        return kind != "constraint" or (named[("option", name)] == 0 and name not in limits)

    def continued(at: int) -> bool:
        """Whether the next row of a table leaves empty a cell this row fills, which the reader
        reads as this row's, so that a drop would give it to the row before."""
        if not lines_of[at + 1 : at + 2] or not lines_of[at + 1].startswith("|"):
            return False
        return any(not c and cell(at, n) for n, c in enumerate(cells_of(lines_of[at + 1])))

    def changed(at: int, line: str) -> list[str]:
        return [*lines_of[:at], line, *lines_of[at + 1 :]]

    def moved(at: int, column: int) -> str:
        cells = cells_of(lines_of[at])
        cells[column] = _moved_figure(cells[column])
        return "| " + " | ".join(cells) + " |"

    def renamed(at: int, column: int, name: str) -> str:
        cells = cells_of(lines_of[at])
        cells[column] = cells[column].replace(f"`{name}`", f"`{PLANTED_NAME}`", 1)
        return "| " + " | ".join(cells) + " |"

    for table in tables:
        heading, head, rows = table.heading, table.head, table.rows
        if not rows:
            continue
        first = cells_of(lines_of[rows[0]])
        if heading == CAPABILITIES_HEADING:
            capability = leading_names(first[0])[:1]
            if capability:
                planted = changed(rows[0], moved(rows[0], 1))
                words = (f"capability {capability[0]} marks",)
                yield ReadmePlant(table.name, planted, words, None)
        elif heading == FAMILIES_HEADING:
            total = [at for at in rows if cells_of(lines_of[at])[0] == "Total"]
            family = re.match(r"\[`([^`]+)`\]", first[0])
            if family is None or not total:
                continue
            both = changed(rows[0], moved(rows[0], 1))
            both[total[0]] = moved(total[0], 1)
            yield ReadmePlant(table.name, both, (f"the family {family[1]} holds",), None)
            planted = changed(total[0], moved(total[0], 1))
            yield ReadmePlant(table.name, planted, ("its families' total is",), None)
        elif heading == LIMITS_HEADING and head[0] == LENGTHS_HEADER:
            planted = changed(rows[0], moved(rows[0], len(head) - 1))
            yield ReadmePlant(table.name, planted, ("not eight times",), None)
        elif heading in READ_HEADINGS:
            for at in rows:
                names = leading_names(cell(at, 0))
                if not names:
                    continue
                also = (_ALL_FORMATS,) if any(k == "format" for k, _ in names_of(table, at)) else ()
                if len(rows) > 1:
                    planted = [*lines_of[:at], *lines_of[at + 1 :]]
                    yield ReadmePlant(table.name, planted, tuple(names), tuple(names), also)
                else:
                    holds = (names[0], PLANTED_NAME)
                    line = renamed(at, 0, names[0])
                    yield ReadmePlant(
                        table.name, changed(at, line), holds, (*names, PLANTED_NAME), also
                    )
                break
        else:
            held = [at for at in rows if names_of(table, at)]
            if not held:
                continue
            drop = next(
                (
                    at
                    for at in held
                    if any(alone(k, n) for k, n in names_of(table, at)) and not continued(at)
                ),
                None,
            )
            at = held[0] if drop is None or len(rows) == 1 else drop
            pairs = names_of(table, at)
            of_row = tuple(dict.fromkeys(n for _, n in pairs))
            allowed = (_ALL_FORMATS,) if any(k == "format" for k, _ in pairs) else ()
            asked: tuple[str, ...]
            if at == drop and len(rows) > 1:
                asked = tuple(dict.fromkeys(n for k, n in pairs if alone(k, n)))
                planted = [*lines_of[:at], *lines_of[at + 1 :]]
                yield ReadmePlant(table.name, planted, asked, of_row, allowed)
            else:
                kind, name = pairs[0]
                column = next(
                    c for c, _ in kind_columns(heading, head) if name in leading_names(cell(at, c))
                )
                asked = ((name,) if alone(kind, name) else ()) + (PLANTED_NAME,)
                line = renamed(at, column, name)
                yield ReadmePlant(
                    table.name, changed(at, line), asked, (*of_row, PLANTED_NAME), allowed
                )
    version = [line.replace("version 3 of", "version 9 of", 1) for line in lines_of]
    yield ReadmePlant("the version", version, ("the suite is of version 9",), None)


def unplanted(hub: Hub, plants: list[ReadmePlant]) -> list[str]:
    """Each table the reader reads that no plant plants, by its name."""
    lines = (hub.root / "conformance" / "cases" / "README.md").read_text(encoding="utf-8")
    planted = {plant.table for plant in plants}
    return [t.name for t in read_tables(lines.split("\n")) if t.name not in planted]


# -- the figures, counted from the cases ---------------------------------------------------------

_WHOLE_OCTETS = (
    "bytes",
    "bytearray",
    "memoryview",
    "a memoryview of a part",
    "a bytes whose methods lie",
)
_RANGED_OCTETS = ("a range of bytes", "a range of a bytearray", "a range of a memoryview")
RUN_ALONE = ("read again, nothing read",)
"""What ``counted`` leaves to the run alone, beside each name of a write ending `` again`` and
each ``held by no write again`` of a value read again that no write holds: a
value read again is the library's answer to a text the case states refused, and no case states
it, so neither whether that read answers nor what it answers is in the case files. The ``by``
names are held to the counted calls with those writes beside them (``by_faults``)."""


def _raw_cases(hub: Hub) -> Iterator[dict[str, Any]]:
    """Each case as its file states it, read as JSON and by nothing of the reader."""
    for path in sorted((hub.root / "conformance" / "cases").glob("*.json")):
        yield from json.loads(path.read_text(encoding="ascii"))["cases"]


_ANSWERS = ("refused", "accepted", "written")


def counted(hub: Hub) -> Counter[str]:
    """Each question the run asks, counted from the case files, the README and the adapter's
    entries, asking no entry point: the reads of each form, the write of a text, the writes of a
    ``value`` and of each accepted case's ``accepted`` (made the port's value by the adapter, as a
    read must give it), each under every format the case is asked of, and the formats each is
    asked of, as the ``by`` names; the spelling out of bounds and its read back, a read again, the
    factory of options refused, and the adapter's own questions. A difference is judged twice, as
    the hub and as the port answer it. Not counted: ``RUN_ALONE`` and the writes again."""
    adapter = hub.adapter
    by_id = {c.id: c for c in hub.cases}
    out: Counter[str] = Counter()
    for raw in _raw_cases(hub):
        case = by_id[raw["id"]]
        if skipped_by(hub, case):
            continue
        _count(hub, raw, case, out)
        difference = adapter.differences.get(raw["id"])
        if difference is not None:
            gives = {k: v for k, v in difference.gives.items() if k in _ANSWERS}
            port = {**{k: v for k, v in raw.items() if k not in _ANSWERS}, **gives}
            stated = replace(
                case, **({"refused": None, "accepted": ABSENT, "written": None} | gives)
            )
            _count(hub, port, stated, out)
    return out


def _count(hub: Hub, raw: dict[str, Any], case: Case, out: Counter[str]) -> None:
    fa = hub.adapter.formats[raw["format"]]
    fmt = hub.formats[raw["format"]]
    options = raw.get("options")
    refused = raw.get("refused")
    callers = f"{fa.factory} with the reader's refusals"
    lifted = [fa.factory] + ([callers] if fa.protocols is not None else [])
    formats = list(lifted)
    if options is None and fa.standard is not None:
        formats.insert(1, fa.standard[0])
    if fa.more_required is not None:
        out.update(fa.more_required(case))
    if refused is not None and refused.get("options") is True:
        out.update(lifted)
        return

    def ask(name: str, under: list[str]) -> None:
        for each in under:
            out[name] += 1
            out[f"by {each}"] += 1

    def writes(fields: Any, held: Any, under: list[str]) -> bool:
        asked = False
        for entry in fa.writes:
            if entry.args(fields, held) is not None:
                asked = True
                ask(entry.name, under)
                if entry.check is not None:
                    ask(entry.check, under)
        reason = fa.unwritten(case) if not asked and fa.unwritten is not None else None
        if reason is not None:
            out[f"held by no write: {reason}"] += 1
        return asked

    def made(fields: Any, maker: Callable[[Any], Any] | None) -> Outcome:
        return Outcome(value=fields) if maker is None else _outcome(maker, fields)

    if "value" in raw:
        # The value as the run reads it, a text of code points as its ``str``.
        held = made(case.value, fa.value)
        if held.ok:
            writes(case.value, held.value, formats)
        return
    if not fmt.listing.reads_text:
        return
    text = raw.get("input")
    if isinstance(text, list):
        text = "".join(map(chr, text))
    ranged = fa.ranged_case(case) if fa.ranged_case is not None else True
    forms: list[tuple[str, bool]] = []
    sides = fa.continues(text) if text else ("", "")
    continued = ranged and all(sides)
    if text is not None and fa.reads_strings:
        forms += [("str", False), (LYING_STR, False)]
        forms += [("a range of a str", True), (BESIDE_LONE, True)] if ranged else []
        forms += [(f"a range of a str {CONTINUED}", True)] if continued else []
    lone = text is not None and any(0xD800 <= ord(c) <= 0xDFFF for c in text)
    if fa.reads_octets and ("octets" in raw or (text is not None and not lone)):
        forms += [(kind, False) for kind in _WHOLE_OCTETS]
        forms += [(kind, True) for kind in _RANGED_OCTETS] if ranged else []
        raw_text = bytes.fromhex(raw.get("octets") or "").decode("latin-1")
        mine = (
            continued
            if text is not None and not lone
            else ranged and bool(raw_text) and all(fa.continues(raw_text))
        )
        forms += [(f"a range of bytes {CONTINUED}", True)] if mine else []
    others = {id(entry): [each.name] for entry, each in other_readers(fa, case)}
    for kind, of_range in forms:
        for entry in fa.reads:
            of = formats if entry.reader is None else others.get(id(entry), [])
            if not of_range or entry.ranged:
                ask(f"{entry.name}({kind})", of)
    if fa.write_text is not None and text is not None:
        entry_text = fa.write_text
        for name, takes in (
            (entry_text.name, entry_text.ranged),
            (entry_text.check, entry_text.check_takes_range),
        ):
            if name is not None:
                ask(name, formats)
                if takes and ranged:
                    ask(f"{name}(a range of a str)", formats)
    if fmt.listing.writes_by_text and text is not None:
        held = made(text, fa.value)
        if held.ok:
            writes(text, held.value, formats)
    elif refused is None and "written" in raw and (text is not None or "octets" in raw):
        accepted = case.accepted
        held = made(accepted, fa.accepted_value or fa.value)
        if held.ok and writes(accepted, held.value, formats):
            spelling = spelling_out_of_bounds(hub, case)
            if spelling is None:
                out["read back"] += 1
            elif spelling.past_ceiling:
                out["written past the ceiling"] += 1
            elif lifted_options(hub, case, spelling) is not None:
                writes(accepted, held.value, lifted)
                out["read back"] += 1
    if refused is not None and (text is not None or "octets" in raw) and on_value(fmt, refused):
        out["read again"] += 1


def _outcome(maker: Callable[[Any], Any], fields: Any) -> Outcome:
    try:
        return Outcome(value=maker(fields))
    except Exception as error:  # the adapter's own maker refuses what is no value of it
        return Outcome(raised=error)


def _again(name: str) -> bool:
    """Whether a name is of a write again, of a value read again."""
    return name.endswith(" again") and name != "read again"


def _run_alone(name: str) -> bool:
    return name in RUN_ALONE or _again(name) or name.startswith("held by no write again: ")


def by_faults(stated: Mapping[str, int], found: Counter[str]) -> list[str]:
    """The ``by`` names held: each format's calls are those counted and the writes again asked of
    it, which the run alone states. A write again is asked of each format of its case alike, so
    each format's share beside its count is at least none, the factory's and that of the reader's
    refusals are the same, and all of them sum to the writes again stated."""
    again = sum(n for name, n in stated.items() if _again(name))
    over = {
        name: stated.get(name, 0) - found.get(name, 0)
        for name in set(stated) | set(found)
        if name.startswith("by ")
    }
    faults = [f"{name} is {-n} below its count" for name, n in sorted(over.items()) if n < 0]
    if sum(over.values()) != again:
        faults.append(f"the by names pass their counts by {sum(over.values())}, and the writes")
        faults[-1] += f" again are {again}"
    pairs = [
        (name, f"{name} with the reader's refusals")
        for name in over
        if f"{name} with the reader's refusals" in over
    ]
    for each, callers in sorted(pairs):
        if over[each] != over[callers]:
            faults.append(
                f"{each} passes its count by {over[each]}, and {callers} by {over[callers]}"
            )
    return faults


def hub_tests(adapter: Adapter) -> dict[str, Callable[..., None]]:
    """The shared tests of one port's adapter, by their names."""

    @cache
    def opened() -> Hub:
        return open_hub(adapter)

    @cache
    def line() -> Line:
        return run(opened())

    @cache
    def first_asking() -> dict[str, Case]:
        return asked_first(opened())

    def test_the_suite_passes() -> None:
        """Every case the port does not skip passes, the suite holds no fault, and the run's
        figures are the adapter's exactly."""
        result = line()
        print(result.text())
        assert result.ok, result.text()

    def test_the_line_states_every_figure() -> None:
        result = line()
        text = result.text()
        assert text.startswith(f"the suite of {adapter.pin}: ")
        for each in (result.files, result.cases, result.run, result.passed):
            assert f" {each} " in text
        assert result.run + sum(result.skipped.values()) == result.cases

    def test_a_checkout_at_another_commit_or_none_is_a_fault(tmp_path: Path) -> None:
        hub = opened()
        other = _copy(hub, tmp_path / "other")
        (other / "PIN").write_text("0" * 40 + "\n", encoding="ascii")
        assert any("is at 0000" in f for f in open_hub(adapter, other).faults)
        (other / "PIN").unlink()
        assert any("states no commit" in f for f in open_hub(adapter, other).faults)
        assert open_hub(adapter, tmp_path / "none").faults

    def test_the_environment_names_a_checkout_held_to_the_pin(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        hub = opened()
        other = _copy(hub, tmp_path / "other")
        monkeypatch.setenv(adapter.variable, str(other))
        assert hub_root(adapter) == other
        assert not open_hub(adapter).faults
        (other / "PIN").write_text("f" * 40 + "\n", encoding="ascii")
        assert open_hub(adapter).faults

    @pytest.mark.parametrize("kind", ["answer", "layout", "write"])
    def test_each_plant_of_the_hub_fails_by_its_hold(kind: str, tmp_path: Path) -> None:
        """Each plant of one kind the hub's tool makes, alone in a copy of the suite carrying the
        pin, fails the reader by the hold its note names: the case it planted, or a fault of that
        hold, and nothing else but the case a fault of the suite is named in, which may fail as
        a case too (``_may_fail``). A note that the tool planted none of a kind is no plant
        (``planted_none``)."""
        hub = opened()
        cases = hub.root / "conformance" / "cases"
        planted = tmp_path / "planted"
        done = run_tool(hub, "plant", "--kind", kind, "--cases", str(cases), "--out", str(planted))
        notes = [n for n in done.stdout.split("\n") if n]
        assert notes, f"the plant of {kind} planted nothing"
        departs: dict[str, list[str]] = {}
        for number, note in enumerate(notes):
            if planted_none(note):
                continue
            expected = expected_of(hub, note)
            if expected is None:
                departs[note] = ["the reader has no hold of this plant"]
                continue
            failed, words, select = expected
            plants: list[_Planted] = [(None, failed, words, "as planted")]
            if kind == "answer":
                plants = _answer_plants(hub, cases, planted, note)
            for at, (line, named, stated, what) in enumerate(plants):
                holds = stated
                copy = _one_plant(cases, planted, note, tmp_path / f"copy-{number}-{at}", line)
                (copy / "PIN").write_text(hub.adapter.pin + "\n", encoding="ascii")
                there = open_hub(adapter, copy)
                if kind == "answer" and holds == ():
                    holds = _moved_marks(hub, there, note)
                result = _line_of(there, select)
                held = _held_by(result, named, holds, _may_fail(hub, note, failed, words))
                if held:
                    departs[f"{note}, {what}"] = held
        assert not departs, departs

    def test_each_table_of_the_readme_is_held_both_ways(tmp_path: Path) -> None:
        """Each table of the README the reader reads is planted, and each plant, alone in a copy,
        is a fault of the hold that reads it: a row of names dropped is a fault that names it,
        held to the adapter's listing, and every fault names it but a capability's count that the
        row moves; a figure moved is a fault of its figure, and of no other hold."""
        plants = list(_readme_plants(opened()))
        missed = unplanted(opened(), plants)
        assert not missed, [f"the table {name} is read and not planted" for name in missed]
        departs: dict[str, list[str]] = {}
        for number, plant in enumerate(plants):
            copy = _copy(opened(), tmp_path / f"copy-{number}")
            readme = copy / "conformance" / "cases" / "README.md"
            readme.write_text("\n".join(plant.lines), encoding="utf-8")
            faults = _line_of(open_hub(adapter, copy), _none).faults
            words = plant.words
            held = [f"no fault of {w!a}" for w in words if not any(w in f for f in faults)]
            if plant.names is not None:
                held += [
                    f"a fault that names none of {', '.join(plant.names)}: {f}"
                    for f in faults
                    if not any(n in f for n in plant.names)
                    and not any(w in f for w in plant.also)
                    and not f.startswith(_CAPABILITY_COUNTS)
                ]
            else:
                held += [f"a fault of another hold: {f}" for f in faults if words[0] not in f]
            if held:
                departs[f"{plant.table}: {words[0]}"] = held
        assert not departs, departs

    def test_each_entry_planted_wrong_fails() -> None:
        """Each entry point the reader asks, its answer put to another in the first case that
        asks it, fails that case: no answer is asked and left unjudged."""
        hub = opened()
        survivors = []
        for name, case in sorted(first_asking().items()):
            if name.startswith(("held by no write", "set aside: ", "by ")) or name in NOTED:
                continue
            hub.plant = Plant(answer=partial(_flip_one, name))
            try:
                differs = judged(hub, case)
            finally:
                hub.plant = Plant()
            if not differs and name in adapter.counts.asked:
                survivors.append(f"{name} of {case.id}")
        assert not survivors, survivors

    def test_each_entry_left_out_fails() -> None:
        """Each entry point the reader does not ask, in the first case that asks it, fails that
        case by the tally: the shape of a case asks it."""
        hub = opened()
        survivors = []
        for name, case in sorted(first_asking().items()):
            member = left_out(adapter.formats[case.format], case, name)
            if member is None:
                continue
            hub.plant = Plant(drop=frozenset({member}))
            try:
                differs = judged(hub, case)
            finally:
                hub.plant = Plant()
            if not any(d.startswith("the shape asks ") for d in differs):
                survivors.append(f"{member} of {case.id}")
        assert not survivors, survivors

    def test_a_library_refusal_in_place_of_a_caller_s_fails() -> None:
        """A format made with the reader's caller refusals that raises the library's refusals
        fails every refused case it is asked, by that hold."""
        hub = opened()
        sample = caller_sample(hub)
        hub.plant = Plant(caller_as_library=True)
        try:
            judgments = {c.id: judged(hub, c) for c in sample}
        finally:
            hub.plant = Plant()
        if all(fa.protocols is None for fa in adapter.formats.values()):
            return
        assert sample
        held = "the library's refusal, and not the reader's caller refusal"
        passed = [i for i, d in judgments.items() if not any(held in each for each in d)]
        assert not passed, passed

    def test_the_figures_of_the_adapter_are_held() -> None:
        """A run held to figures one off the adapter's has a fault of each, by its name."""
        result = line()
        for name in list(adapter.counts.asked)[:5]:
            wrong = dict(adapter.counts.asked) | {name: adapter.counts.asked[name] + 1}
            counts = type(adapter.counts)(adapter.counts.run, adapter.counts.skipped, wrong)
            faults = figure_faults(counts, result)
            assert faults == [
                f"the run asked {name} {wrong[name] - 1} times, and the adapter states"
                f" {wrong[name]}"
            ], faults
        counts = type(adapter.counts)(adapter.counts.run + 1, adapter.counts.skipped, {})
        assert any("the run judged" in f for f in figure_faults(counts, result))

    def test_the_figures_are_counted_from_the_cases() -> None:
        """The adapter's figures are those a count of the case files makes, asking no entry
        point, exactly, but the names left to the run alone (``RUN_ALONE`` and the writes again);
        the ``by`` names are held to the count with the writes again beside it (``by_faults``)."""
        found = counted(opened())
        stated = adapter.counts.asked
        departs = {
            name: (stated.get(name, 0), found.get(name, 0))
            for name in sorted(set(stated) | set(found))
            if not _run_alone(name)
            and not name.startswith("by ")
            and stated.get(name, 0) != found.get(name, 0)
        }
        assert not departs, departs
        assert not by_faults(stated, found)
        cases = sum(1 for _ in _raw_cases(opened()))
        assert adapter.counts.run + sum(adapter.counts.skipped.values()) == cases

    def test_an_allowed_difference_is_judged_both_ways() -> None:
        """Each difference the adapter states fails where the port answers as the hub does, and
        no case it lists is missing."""
        hub = opened()
        ids = {c.id for c in hub.cases}
        assert set(adapter.differences) <= ids
        for name in adapter.differences:
            case = next(c for c in hub.cases if c.id == name)
            assert not judged(hub, case)

    tests: dict[str, Callable[..., Any]] = {
        name: value for name, value in locals().items() if name.startswith("test_")
    }
    return tests
