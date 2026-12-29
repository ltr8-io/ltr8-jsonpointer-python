"""
The README's examples, run as they are written, and the figures it states of the limits and of the
suite. In an example, an expression with a comment after it has the value whose ``repr`` the
comment is.
"""

import ast
import re
import sys
from pathlib import Path
from typing import Any

import pytest

import ltr8.jsonpointer as library
from ltr8.jsonpointer import JsonPointerFormat
from tests import STANDARD
from tests.hub_adapter import ADAPTER

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
# The prose as one line, which is wrapped.
PROSE = " ".join(README.split())
# A block within a list is indented, and so is its fence.
_BLOCK = re.compile(r"^( *)```python\n(.*?)^\1```$", re.MULTILINE | re.DOTALL)
_STATED = re.compile(r"  # (.*)$")


class _Stated(ast.NodeTransformer):
    """Passes each expression that has a comment to ``check``, with the comment."""

    def __init__(self, lines: list[str]) -> None:
        self._lines = lines
        self.count = 0

    def visit_Expr(self, node: ast.Expr) -> ast.AST:
        assert node.end_lineno is not None
        comment = _STATED.search(self._lines[node.end_lineno - 1])
        if comment is None:
            return node
        self.count += 1
        arguments = [node.value, ast.Constant(comment[1])]
        return ast.Expr(ast.Call(ast.Name("check", ast.Load()), arguments, []))


def test_the_examples_answer_as_written() -> None:
    checked: list[str] = []

    def check(value: object, stated: str) -> None:
        assert repr(value) == stated
        checked.append(stated)

    # One after another, as a reader meets them, so a later one uses the names of an earlier.
    names: dict[str, Any] = {"check": check}
    blocks = _BLOCK.findall(README)
    assert len(blocks) == README.count("```python") == 10
    stated = 0
    for indent, block in blocks:
        source = "".join(line.removeprefix(indent) for line in block.splitlines(keepends=True))
        transformer = _Stated(source.splitlines())
        tree = ast.fix_missing_locations(transformer.visit(ast.parse(source)))
        exec(compile(tree, "README.md", "exec"), names)
        # A comment after anything but an expression would not be checked.
        assert transformer.count == len(re.findall(_STATED.pattern, source, re.MULTILINE))
        stated += transformer.count
    assert stated == 29
    # Each was run: an expression in an ``except`` that was never entered checks nothing.
    assert len(checked) == stated


def test_names_every_public_name() -> None:
    for name in library.__all__:
        assert f"`{name}" in README, name


def test_states_the_limits_and_the_conformance_counts() -> None:
    assert "| A JSON Pointer | 1,024 | 8,192 |" in PROSE
    assert "| A JSON Pointer as a URI fragment | 8,192 | 65,536 |" in PROSE
    assert "4,031 cases of 19 files, written to version 3 of the case format" in PROSE
    assert "runs all 4,031 and skips none: the 522 cases of `octets`, the 136 of a lone" in PROSE
    assert "30 of them a token to write that holds one, and the 506 that write a value" in PROSE
    assert "108 of them under options and 85 refused" in PROSE
    assert "the 148 that state a count among them" in PROSE
    assert "The 302 cases of `array-index`" in PROSE
    # The figure is the one the suite's run is held to.
    assert ADAPTER.counts.run == 4_031
    # The figures are those the library holds.
    assert JsonPointerFormat(max_length=8192).max_length == 8192
    assert JsonPointerFormat(form="fragment", max_length=65536).max_length == 65536
    with pytest.raises(ValueError, match="above 8192"):
        JsonPointerFormat(max_length=8193)
    with pytest.raises(ValueError, match="above 65536"):
        JsonPointerFormat(form="fragment", max_length=65537)
    assert "the text is of more code points than max_length 1024" in PROSE
    with pytest.raises(ValueError, match=r"^the text is of more code points than max_length 1024$"):
        STANDARD.read("/" + "a" * 1024)
    assert STANDARD.read("/" + "a" * 1023)
    assert "`/" + "\U000000e9" + "` is 2" in PROSE
    assert len("/\U000000e9") == 2
    assert "a lone surrogate counts 1" in PROSE
    assert "in a fragment `%C3%A9` is 6" in PROSE
    # A write is held to the bounds, and the pointer's own spellings are not.
    assert "`STANDARD` refuses to write a pointer of more than 1,024 code points" in PROSE
    pointer = library.JsonPointer(["a" * 1024])
    assert not STANDARD.is_writable(pointer)
    assert len(str(pointer)) == len(pointer.fragment()) == 1025


def test_gives_the_call_that_takes_the_place_of_each_of_1_0_0() -> None:
    for removed in (
        "`JsonPointer.parse(text, ...)`",
        "`JsonPointer.try_parse`, `is_valid`",
        "`JsonPointer.parse_fragment(text, ...)`",
        "`JsonPointer.try_parse_fragment`, `is_valid_fragment`",
        "`JsonPointerParser(max_length=..., min_length=...)`",
        "`JsonPointerFragmentParser(...)`",
        "`parser.parse`, `try_parse`, `is_valid`",
    ):
        assert f"| {removed} |" in PROSE, removed
    for gone in ("parse", "try_parse", "is_valid", "parse_fragment", "try_parse_fragment"):
        assert not hasattr(library.JsonPointer, gone), gone
    assert not hasattr(library, "JsonPointerParser")
    assert not hasattr(library, "JsonPointerFragmentParser")


def test_states_the_array_index_bound_and_the_reasons() -> None:
    assert "9,007,199,254,740,991 (2^53 - 1)" in PROSE
    assert library.array_index("9007199254740991") == 2**53 - 1
    assert library.array_index("9007199254740992") is None
    assert "The reasons are five" in PROSE
    assert PROSE.count("`CHARACTER`, `PERCENT`, `ENCODING`, `START` and `ESCAPE`") == 1
    assert "Python 3.11 or later" in PROSE
    assert sys.version_info >= (3, 11)
