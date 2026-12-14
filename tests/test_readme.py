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
from ltr8.jsonpointer import JsonPointer, JsonPointerFragmentParser, JsonPointerParser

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
    def check(value: object, stated: str) -> None:
        assert repr(value) == stated

    # One after another, as a reader meets them, so a later one uses the names of an earlier.
    names: dict[str, Any] = {"check": check}
    blocks = _BLOCK.findall(README)
    assert len(blocks) == README.count("```python") == 8
    stated = 0
    for indent, block in blocks:
        source = "".join(line.removeprefix(indent) for line in block.splitlines(keepends=True))
        transformer = _Stated(source.splitlines())
        tree = ast.fix_missing_locations(transformer.visit(ast.parse(source)))
        exec(compile(tree, "README.md", "exec"), names)
        # A comment after anything but an expression would not be checked.
        assert transformer.count == len(re.findall(_STATED.pattern, source, re.MULTILINE))
        stated += transformer.count
    assert stated == 23


def test_names_every_public_name() -> None:
    for name in library.__all__:
        assert f"`{name}" in README, name


def test_states_the_limits_and_the_conformance_counts() -> None:
    assert "| A JSON Pointer | 1,024 | 8,192 |" in PROSE
    assert "| A JSON Pointer as a URI fragment | 8,192 | 65,536 |" in PROSE
    assert "3,889 cases of 19 files" in PROSE
    assert "the 122 cases of a text that holds a lone surrogate" in PROSE
    assert "the 16 of a token to write that holds one" in PROSE
    assert "runs 3,381 and skips 508" in PROSE
    # The figures are those the library holds.
    assert JsonPointerParser(max_length=8192).max_length == 8192
    assert JsonPointerFragmentParser(max_length=65536).max_length == 65536
    with pytest.raises(ValueError, match="above 8192"):
        JsonPointerParser(max_length=8193)
    with pytest.raises(ValueError, match="above 65536"):
        JsonPointerFragmentParser(max_length=65537)
    assert "the text is of more octets of UTF-8 than max_length 1024" in PROSE
    with pytest.raises(
        ValueError, match=r"^the text is of more octets of UTF-8 than max_length 1024$"
    ):
        JsonPointer.parse("/" + "a" * 1024)
    assert JsonPointer.parse("/" + "a" * 1023)
    assert "`/" + "\U000000e9" + "` is 3" in PROSE
    assert len("/\U000000e9".encode()) == 3
    assert "a lone surrogate counts 3" in PROSE
    assert "in a fragment `%C3%A9` is 6" in PROSE


def test_states_the_array_index_bound_and_the_reasons() -> None:
    assert "9,007,199,254,740,991 (2^53 - 1)" in PROSE
    assert library.array_index("9007199254740991") == 2**53 - 1
    assert library.array_index("9007199254740992") is None
    assert "The reasons are five" in PROSE
    assert PROSE.count("`CHARACTER`, `PERCENT`, `ENCODING`, `START` and `ESCAPE`") == 1
    assert "Python 3.11 or later" in PROSE
    assert sys.version_info >= (3, 11)
