"""
Reads the cases of a hub's conformance suite, by version 2 of the case format, the contract that the
hub's ``conformance/cases/README.md`` states. It knows nothing of JSON Pointers: a ``Format`` says
what a hub's README does of each of its formats. ``test_conformance_suite.py`` states those and
asks the library each case.

What the contract does not describe is a fault, reported with its file and never passed over: a
reader that ignored it could pass a suite it does not understand.
"""

from __future__ import annotations

import itertools
import json
import re
from collections import Counter
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, TypeAlias

VERSIONS = frozenset({2})

_VERSION = re.compile(r"The cases are written to version ([0-9]+) of the case format\.")
_NAME = re.compile(r"[a-z0-9-]+(?:\.[a-z0-9-]+)*")
_BASE16 = re.compile(r"(?:[0-9a-f]{2})*")
_ALLOWED_BYTES = bytes([0x0A, *range(0x20, 0x7F)])
_FILE_KEYS = frozenset({"family", "about", "cases"})
_CASE_KEYS = frozenset(
    {"id", "format", "options", "input", "octets", "value", "refused", "accepted", "written"}
)

Shape: TypeAlias = Callable[[Any], bool]
"""Whether a value of JSON is one that the hub's README describes."""


@dataclass(frozen=True)
class Format:
    """What a hub's README says of a format."""

    value: Shape
    options: Mapping[str, Shape] = field(default_factory=dict)
    # Each reason it refuses a text for, and whether the refusal has an index.
    reasons: Mapping[str, bool] = field(default_factory=dict)
    # What it refuses for an option or a rule, and those that hold where the case does not set them.
    constraints: frozenset[str] = frozenset()
    defaults: frozenset[str] = frozenset()
    # Whether a text of it is read, and whether a value of it is written.
    reads: bool = True
    writes: bool = False


@dataclass(frozen=True)
class Refused:
    """The text is refused, or the value is, which has no index."""

    reason: str
    index: int | None


@dataclass(frozen=True)
class Broken:
    """The text or its value breaks an option."""

    constraint: str


@dataclass(frozen=True)
class NoParser:
    """The options make no parser."""


@dataclass(frozen=True)
class Accepted:
    """The text is read to ``value``, which is written as ``written`` where the format writes."""

    value: Any
    written: str | None


@dataclass(frozen=True)
class Written:
    """The case's value is written so."""

    text: str


Outcome: TypeAlias = Refused | Broken | NoParser | Accepted | Written


@dataclass(frozen=True)
class Case:
    id: str
    format: str
    options: Mapping[str, Any]
    # What is asked of: a text, octets or a value, and none of them where the options are refused.
    text: str | None
    octets: bytes | None
    value: Any
    outcome: Outcome
    capabilities: frozenset[str]


@dataclass
class Family:
    """A file of the suite: its well-formed cases, and its faults."""

    cases: list[Case] = field(default_factory=list)
    faults: list[str] = field(default_factory=list)


class _Fault(Exception):
    pass


def read_suite(directory: Path, formats: Mapping[str, Format]) -> dict[str, Family]:
    """
    Each file of the suite by its name. A fault of no one file is the fault of one named ``""``. A
    suite of a version that this does not read is that fault alone, and none of it is read.
    """
    whole = Family()
    families = {"": whole}
    whole.faults += _version_faults(directory / "README.md")
    if whole.faults:
        return families
    for entry in sorted(directory.iterdir()):
        if not entry.name.endswith(".json"):
            continue
        if entry.is_file() and not entry.is_symlink():
            families[entry.name] = _read_family(entry, formats)
        else:
            whole.faults.append(f"{entry.name} is no regular file")
    if len(families) == 1:
        whole.faults.append("the suite has no file")
    cases = [case for family in families.values() for case in family.cases]
    if not cases:
        whole.faults.append("the suite has no case")
    ids = Counter(case.id for case in cases)
    whole.faults += [f"the id {name} appears {n} times" for name, n in ids.items() if n > 1]
    return families


def _version_faults(readme: Path) -> list[str]:
    reads = f"this reader reads {', '.join(map(str, sorted(VERSIONS)))}"
    try:
        lines = readme.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        return [f"the suite's README cannot be read, so it states no version: {error}"]
    for line in lines:
        if line == "<!-- common: begin -->":
            break
        match = _VERSION.fullmatch(line)
        if match is not None:
            version = int(match[1])
            return (
                [] if version in VERSIONS else [f"the suite is of version {version}, and {reads}"]
            )
    return [f"the suite's README states no version, and {reads}"]


def _read_family(path: Path, formats: Mapping[str, Format]) -> Family:
    family = Family()
    data = path.read_bytes()
    if data.translate(None, _ALLOWED_BYTES):
        family.faults.append("a byte is neither printable ASCII nor a line feed")
        return family
    try:
        document = json.loads(
            data, object_pairs_hook=_object, parse_constant=_no_constant, parse_float=_no_fraction
        )
        _check_document(document, path.name.removesuffix(".json"))
    except (_Fault, ValueError) as error:
        family.faults.append(str(error))
        return family
    for position, value in enumerate(document["cases"]):
        try:
            family.cases.append(_case(value, document["family"], formats))
        except _Fault as fault:
            name = value.get("id") if isinstance(value, dict) else None
            family.faults.append(f"case {name or position}: {fault}")
    return family


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(pairs)
    _check(len(result) == len(pairs), "an object has a key twice")
    _check(None not in result.values(), "a null")
    return result


def _no_constant(name: str) -> Any:
    raise _Fault(f"{name} is no JSON")


def _no_fraction(text: str) -> Any:
    raise _Fault(f"{text} is no integer")


def _check(holds: bool, fault: str) -> None:
    if not holds:
        raise _Fault(fault)


def _check_document(document: Any, name: str) -> None:
    _check(isinstance(document, dict) and document.keys() == _FILE_KEYS, "the keys of the file")
    _check(document["family"] == name, f"the family is {document['family']!a}")
    _check(_is_string(document["about"]), "about is no string")
    _check(isinstance(document["cases"], list), "cases is no array")


def _case(value: Any, family: str, formats: Mapping[str, Format]) -> Case:
    _check(isinstance(value, dict), "it is no object")
    _check(value.keys() <= _CASE_KEYS, f"unknown keys {sorted(value.keys() - _CASE_KEYS)}")
    name = value.get("id")
    _check(
        isinstance(name, str)
        and name.startswith(f"{family}.")
        and _NAME.fullmatch(name.removeprefix(f"{family}.")) is not None,
        "the id is not of its family",
    )
    _check(value.get("format") in formats, f"the format is {value.get('format')!a}")
    form = formats[value["format"]]
    options = value.get("options", {})
    _check(isinstance(options, dict), "options is no object")
    for option, setting in options.items():
        _check(option in form.options, f"the format takes no option {option!a}")
        _check(form.options[option](setting), f"the option {option} is {setting!a}")

    sources = value.keys() & {"input", "octets", "value"}
    outcomes = value.keys() & {"refused", "accepted", "written"}
    _check(len(sources) <= 1, f"it has {sorted(sources)}")
    source = next(iter(sources), None)
    if source is None:
        _check(outcomes == {"refused"}, "it asks nothing, and does not refuse its options")
    elif source == "value":
        _check(form.writes, "its format writes no value")
        _check("options" not in value, "a case that writes a value holds no options")
        _check(outcomes in ({"refused"}, {"written"}), f"a value has {sorted(outcomes)}")
        _check(form.value(value["value"]), f"the value is {value['value']!a}")
    else:
        _check(form.reads, "its format reads no text")
        accepted = {"accepted", "written"} if form.writes else {"accepted"}
        _check(outcomes in ({"refused"}, accepted), f"a text has {sorted(outcomes)}")
    text = _text(value["input"]) if source == "input" else None
    octets = value.get("octets")
    _check(
        octets is None or (isinstance(octets, str) and _BASE16.fullmatch(octets) is not None),
        "octets is no base16",
    )
    outcome: Outcome
    if "refused" in value:
        outcome = _refusal(value["refused"], form, source, options)
        if isinstance(outcome, Refused) and outcome.index is not None:
            size = len(text) if text is not None else len(octets or "") // 2
            _check(outcome.index <= size, "its index is past the end of the text")
    elif "accepted" in value:
        _check(form.value(value["accepted"]), f"accepted is {value['accepted']!a}")
        outcome = Accepted(
            value["accepted"], _text(value["written"]) if "written" in value else None
        )
    else:
        outcome = Written(_text(value["written"]))
    return Case(
        id=value["id"],
        format=value["format"],
        options=options,
        text=text,
        octets=None if octets is None else bytes.fromhex(octets),
        value=value.get("value"),
        outcome=outcome,
        capabilities=frozenset(_capabilities(value)),
    )


def _refusal(value: Any, form: Format, source: str | None, options: Mapping[str, Any]) -> Outcome:
    _check(isinstance(value, dict), "refused is no object")
    if value.keys() == {"options"}:
        _check(source is None, "it refuses its options, and asks something")
        _check(value["options"] is True, "options is not true")
        return NoParser()
    _check(source is not None, "it asks nothing, and does not refuse its options")
    if value.keys() == {"constraint"}:
        constraint = value["constraint"]
        _check(constraint in form.constraints, f"the format has no constraint {constraint!a}")
        _check(
            constraint in options or constraint in form.defaults, f"{constraint} is not in force"
        )
        return Broken(constraint)
    _check({"reason"} <= value.keys() <= {"reason", "index"}, f"refused has {sorted(value)}")
    _check(value["reason"] in form.reasons, f"the format has no reason {value['reason']!a}")
    index = value.get("index")
    _check(index is None or (type(index) is int and index >= 0), f"the index is {index!a}")
    positioned = source != "value" and form.reasons[value["reason"]]
    _check((index is not None) == positioned, "its index is missing, or its reason has none")
    return Refused(value["reason"], index)


def _text(value: Any) -> str:
    """A text value: a string, or the code points of a text that holds a lone surrogate."""
    if isinstance(value, str):
        _check(_is_string(value), "a string holds a lone surrogate")
        return value
    _check(isinstance(value, list), "a text is neither a string nor an array")
    _check(all(type(c) is int and 0 <= c <= 0x10FFFF for c in value), "no code point")
    _check(any(map(_is_surrogate, value)), "an array of code points holds no lone surrogate")
    for high, low in itertools.pairwise(value):
        _check(not (0xD800 <= high < 0xDC00 <= low < 0xE000), "an array holds a surrogate pair")
    return "".join(map(chr, value))


def _is_string(value: Any) -> bool:
    return isinstance(value, str) and not any(_is_surrogate(ord(c)) for c in value)


def _is_surrogate(code_point: Any) -> bool:
    return type(code_point) is int and 0xD800 <= code_point < 0xE000


def _capabilities(case: dict[str, Any]) -> list[str]:
    """What the case asks that a port may be unable to."""
    marks = []
    if "octets" in case:
        marks.append("octets")
    if _holds_code_points(case):
        marks.append("lone_surrogates")
    if "value" in case and "refused" in case:
        marks.append(case["refused"]["reason"])
    return marks


def _holds_code_points(value: Any) -> bool:
    if isinstance(value, dict):
        return any(map(_holds_code_points, value.values()))
    if isinstance(value, list):
        return any(_is_surrogate(item) or _holds_code_points(item) for item in value)
    return False
