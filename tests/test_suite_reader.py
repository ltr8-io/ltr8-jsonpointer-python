"""
The suite's reader finds what the contract does not describe. Each test makes a suite of a format
of its own, so none needs the hub's.
"""

import json
from pathlib import Path
from typing import Any

import pytest

from tests import LONE
from tests.suite_reader import (
    Accepted,
    Broken,
    Case,
    Format,
    NoParser,
    Refused,
    Written,
    read_suite,
)

VERSION = "The cases are written to version 2 of the case format.\n"
FORMATS = {
    "word": Format(
        value=lambda value: isinstance(value, str),
        options={"max": lambda value: type(value) is int, "min": lambda value: type(value) is int},
        reasons={"BAD": True, "ODD": False},
        constraints=frozenset({"max", "min"}),
        defaults=frozenset({"max"}),
        writes=True,
    ),
    "test": Format(value=lambda value: isinstance(value, bool), reasons={"BAD": True}),
}


def _write(
    directory: Path, *cases: dict[str, Any], family: str = "f", readme: str = VERSION
) -> None:
    (directory / "README.md").write_text(readme, encoding="utf-8")
    document = {"family": family, "about": "A family.", "cases": list(cases)}
    (directory / f"{family}.json").write_text(json.dumps(document), encoding="ascii")


def _faults(directory: Path) -> list[str]:
    return [fault for family in read_suite(directory, FORMATS).values() for fault in family.faults]


def _cases(directory: Path) -> list[Case]:
    return [case for family in read_suite(directory, FORMATS).values() for case in family.cases]


def test_reads_each_kind_of_case(tmp_path: Path) -> None:
    refused = {"reason": "BAD", "index": 1}
    _write(
        tmp_path,
        {"id": "f.1", "format": "word", "input": "a", "accepted": "b", "written": "c"},
        {"id": "f.2", "format": "word", "input": [0xD800, 97], "refused": refused},
        {"id": "f.3", "format": "word", "octets": "ff00", "refused": {"reason": "ODD"}},
        {"id": "f.4", "format": "word", "input": "abc", "refused": {"constraint": "max"}},
        {"id": "f.5", "format": "word", "options": {"max": -1}, "refused": {"options": True}},
        {"id": "f.6", "format": "word", "value": "a", "written": "b"},
        {"id": "f.7.a-b", "format": "word", "value": "a", "refused": {"reason": "ODD"}},
        {"id": "f.8", "format": "test", "input": "a", "accepted": False},
    )
    assert _faults(tmp_path) == []
    cases = _cases(tmp_path)
    assert [case.outcome for case in cases] == [
        Accepted("b", "c"),
        Refused("BAD", 1),
        Refused("ODD", None),
        Broken("max"),
        NoParser(),
        Written("b"),
        Refused("ODD", None),
        Accepted(False, None),
    ]
    assert [case.text for case in cases[:3]] == ["a", f"{LONE}a", None]
    assert cases[2].octets == b"\xff\x00"
    assert [sorted(case.capabilities) for case in cases] == [
        [],
        ["lone_surrogates"],
        ["octets"],
        [],
        [],
        [],
        ["ODD"],
        [],
    ]


GOOD: dict[str, Any] = {
    "id": "f.1",
    "format": "word",
    "input": "a",
    "refused": {"constraint": "max"},
}


@pytest.mark.parametrize(
    "changes",
    [
        {"id": "g.1"},
        {"id": "f.A"},
        {"id": 1},
        {"format": "letter"},
        {"note": "a"},
        {"options": {"most": 1}},
        {"options": {"max": "1"}},
        {"options": []},
        {"input": None},
        {"input": 1},
        {"input": [97]},
        {"input": []},
        {"input": [0xD800, 0xDC00]},
        {"input": [0xD800, 0x110000]},
        {"octets": "00"},
        {"input": ..., "octets": "0"},
        {"input": ..., "octets": "FF"},
        {"input": ...},
        {"accepted": "b", "written": "a"},
        {"refused": ...},
        {"refused": ..., "accepted": "b"},
        {"refused": ..., "accepted": 1, "written": "b"},
        {"refused": ..., "written": "b"},
        {"refused": {}},
        {"refused": {"options": True}},
        {"refused": {"constraint": "min"}},
        {"refused": {"constraint": "most"}},
        {"refused": {"reason": "WORSE", "index": 0}},
        {"refused": {"reason": "BAD"}},
        {"refused": {"reason": "BAD", "index": -1}},
        {"refused": {"reason": "BAD", "index": 2}},
        {"refused": {"reason": "ODD", "index": 0}},
        # A null is no absence: ``"index": null`` beside a reason that has none, and ``"octets"``.
        {"refused": {"reason": "ODD", "index": None}},
        {"refused": {"reason": "BAD", "index": None}},
        {"input": ..., "octets": None},
        {"octets": None},
        {"refused": {"reason": "BAD", "index": 0, "constraint": "max"}},
        # No format of a hub that carries no value in a refusal has one in its cases.
        {"refused": {"reason": "BAD", "index": 0, "value": "a"}},
        {"refused": {"reason": "BAD", "index": 0, "value": [0xD800]}},
        {"format": "test", "refused": ..., "accepted": True, "written": "a"},
        {"format": "test", "input": ..., "value": True, "refused": ..., "written": "a"},
        # A case that writes a value holds no options: a write is asked of no parser.
        {"input": ..., "value": "a", "options": {"max": 1}, "refused": ..., "written": "a"},
    ],
)
def test_finds_a_case_the_contract_does_not_describe(
    tmp_path: Path, changes: dict[str, Any]
) -> None:
    case = {key: value for key, value in (GOOD | changes).items() if value is not ...}
    _write(tmp_path, case)
    assert any("f.1" in fault or "case " in fault or "null" in fault for fault in _faults(tmp_path))
    assert _cases(tmp_path) == []


def test_a_value_is_read_with_no_options_and_a_text_with_them(tmp_path: Path) -> None:
    value = {"input": ..., "value": "a", "refused": ..., "written": "a"}
    case = {key: v for key, v in (GOOD | value).items() if v is not ...}
    _write(tmp_path, case)
    assert _faults(tmp_path) == []
    assert len(_cases(tmp_path)) == 1
    with_options = case | {"options": {"max": 1}}
    _write(tmp_path, with_options)
    assert _faults(tmp_path) != []


def test_reads_the_version_first(tmp_path: Path) -> None:
    for readme, fault in (
        (VERSION.replace("2", "3"), "the suite is of version 3, and this reader reads 2"),
        ("No version.\n", "the suite's README states no version, and this reader reads 2"),
        # The contract names the line too, after the hub's own, and does not state a version by it.
        (f"<!-- common: begin -->\n{VERSION}", "the suite's README states no version, and this"),
    ):
        _write(tmp_path, GOOD, readme=readme)
        (found,) = _faults(tmp_path)
        assert found.startswith(fault)
        assert _cases(tmp_path) == []
    (tmp_path / "README.md").unlink()
    assert len(_faults(tmp_path)) == 1


def test_finds_a_fault_of_the_directory(tmp_path: Path) -> None:
    _write(tmp_path, GOOD)
    assert _faults(tmp_path) == []
    _write(tmp_path, GOOD | {"id": "g.1"}, GOOD | {"id": "g.1"}, family="g")
    (tmp_path / "h.json").mkdir()
    (tmp_path / "i.json").symlink_to(tmp_path / "f.json")
    assert _faults(tmp_path) == [
        "h.json is no regular file",
        "i.json is no regular file",
        "the id g.1 appears 2 times",
    ]
    empty = tmp_path / "empty"
    empty.mkdir()
    (empty / "README.md").write_text(VERSION, encoding="utf-8")
    assert _faults(empty) == ["the suite has no file", "the suite has no case"]


@pytest.mark.parametrize(
    "text",
    [
        '{"family": "f", "about": "A.", "cases": [], "cases": []}',
        '{"family": "g", "about": "A.", "cases": []}',
        '{"family": "f", "cases": []}',
        '{"family": "f", "about": "A.", "cases": {}}',
        '{"family": "f", "about": 1, "cases": []}',
        '{"family": "f", "about": "A.", "cases": [1.5]}',
        '{"family": "f", "about": "A.", "cases": [NaN]}',
        '{"family": "f", "about": "A.", "cases": []} 1',
        '{"family": "f", "about": "A.", "cases": [],}',
        '{"family": "f",\t"about": "A.", "cases": []}',
        '\ufeff{"family": "f", "about": "A.", "cases": []}',
        '{"family": "f", "about": "\u00e9.", "cases": []}',
        "[]",
    ],
)
def test_finds_a_fault_of_a_file(tmp_path: Path, text: str) -> None:
    _write(tmp_path, GOOD, family="other")
    (tmp_path / "other.json").write_text(
        json.dumps({"family": "other", "about": "A.", "cases": [GOOD | {"id": "other.1"}]})
    )
    (tmp_path / "f.json").write_text(text, encoding="utf-8")
    assert len(_faults(tmp_path)) == 1
    assert [case.id for case in _cases(tmp_path)] == ["other.1"]
