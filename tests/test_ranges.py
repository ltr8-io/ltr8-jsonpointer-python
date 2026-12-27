"""A read of a part of a larger text, whose ``pos`` and ``endpos`` are as ``re`` takes them."""

import re
import tracemalloc
from typing import Any

import pytest

from ltr8.jsonpointer import (
    JsonPointerConstraintError,
    JsonPointerFormat,
    JsonPointerSyntaxError,
)
from tests import FRAGMENT, LONE, STANDARD

# What stands around a part: nothing, what would be read as part of it, characters beyond ASCII, and
# a lone surrogate.
AROUND = ["", "/", "~", "%", "#", "/a~", "\U000000e9", "\U0001f600", LONE, "/" * 40]


def _answer(read: Any, *arguments: Any) -> tuple[object, ...]:
    try:
        return ("read", read(*arguments).tokens)
    except JsonPointerSyntaxError as error:
        return ("syntax", error.reason, error.index)
    except JsonPointerConstraintError as error:
        return ("constraint", error.constraint)


def test_reads_a_part_by_place_or_by_name() -> None:
    document = "id=/a~1b~"
    assert STANDARD.read_json_pointer(document, 3, 8).tokens == ("a/b",)
    assert STANDARD.read_json_pointer(document, pos=3, endpos=8).tokens == ("a/b",)
    assert STANDARD.read_json_pointer("= /a", 2).tokens == ("a",)
    assert STANDARD.read_json_pointer("/a~", endpos=2).tokens == ("a",)
    assert JsonPointerFormat().read_json_pointer(document, 3, 8).tokens == ("a/b",)
    assert STANDARD.is_valid(document, 3, 8)
    assert not STANDARD.is_valid(document, 3)
    assert not STANDARD.is_valid(document)
    assert STANDARD.try_read_json_pointer(document, 3) is None
    assert JsonPointerFormat().try_read_json_pointer(document, 3) is None
    assert FRAGMENT.read_json_pointer("x=/a%2Fb#", 2, 8).tokens == ("a", "b")
    assert FRAGMENT.is_valid("x=/a%2Fb#", 2, 8)
    assert not FRAGMENT.is_valid("x=/a%2Fb#", 2)
    assert JsonPointerFormat(form="fragment").try_read_json_pointer("x=/a%2Fb#", 2) is None


def test_an_index_is_held_to_the_text_as_re_holds_it() -> None:
    # A negative one is 0, one past the end is the end, and an end before the start is empty at the
    # start. What ``re`` takes as the range is what is read, and an index counts from the text.
    text = "/ab"
    read: tuple[object, ...] = ("read", ("ab",))
    empty: tuple[object, ...] = ("read", ())
    table = [
        ((-5, 99), read),
        ((0, 3), read),
        ((0, 99), read),
        ((1, 99), ("syntax", "START", 1)),
        ((2, 99), ("syntax", "START", 2)),
        ((3, 99), empty),
        ((99, 100), empty),
        ((2, 1), empty),
        ((3, 3), empty),
        ((-1, -1), empty),
        ((0, -2), empty),
        ((0, 0), empty),
        ((0, 1), ("read", ("",))),
    ]
    pattern = re.compile("/ab")
    for (pos, endpos), expected in table:
        assert _answer(STANDARD.read_json_pointer, text, pos, endpos) == expected, (pos, endpos)
        assert (pattern.match(text, pos, endpos) is not None) is (expected == read)
    assert _answer(STANDARD.read_json_pointer, text, 10**30, -(10**30)) == empty
    assert _answer(STANDARD.read_json_pointer, text, -(10**30), 10**30) == read
    assert _answer(STANDARD.read_json_pointer, text, 2) == ("syntax", "START", 2)
    assert _answer(FRAGMENT.read_json_pointer, "/a b", 1, 3) == ("syntax", "CHARACTER", 2)


PARTS: list[tuple[str, tuple[Any, ...]]] = [
    ("/a/b", ("read", ("a", "b"))),
    ("", ("read", ())),
    ("/~", ("syntax", "ESCAPE", 1)),
    ("a", ("syntax", "START", 0)),
    ("/\U0001f600~x", ("syntax", "ESCAPE", 2)),
    (f"/{LONE}", ("syntax", "ENCODING", 1)),
    ("/" + "a" * 50, ("read", ("a" * 50,))),
]


@pytest.mark.parametrize(
    "read", [STANDARD.read_json_pointer, JsonPointerFormat().read_json_pointer]
)
def test_what_stands_around_a_part_changes_no_answer_of_a_pointer(read: Any) -> None:
    for part, expected in PARTS:
        assert _answer(read, part) == expected, part
        for before in AROUND:
            for after in AROUND:
                start = len(before)
                got = _answer(read, before + part + after, start, start + len(part))
                shifted: tuple[Any, ...] = (
                    expected if expected[0] == "read" else (*expected[:2], expected[2] + start)
                )
                assert got == shifted, (before, part, after)


def test_what_stands_around_a_part_changes_no_answer_of_a_fragment() -> None:
    for part in ("/a%2Fb", "", "/%", "/%80", "/%7E", "a", "/a b", "/%C3%A9"):
        for before in AROUND:
            for after in AROUND:
                start = len(before)
                got = _answer(
                    FRAGMENT.read_json_pointer, before + part + after, start, start + len(part)
                )
                alone = _answer(FRAGMENT.read_json_pointer, part)
                assert got[:2] == alone[:2]
                if got[0] == "syntax":
                    assert got[2] == alone[2] + start  # type: ignore[operator]


def test_the_length_of_a_part_is_its_own() -> None:
    document = "\U0001f600" * 50 + "/ab" + "\U0001f600" * 50
    assert JsonPointerFormat(max_length=3).read_json_pointer(document, 50, 53).tokens == ("ab",)
    assert _answer(JsonPointerFormat(max_length=2).read_json_pointer, document, 50, 53) == (
        "constraint",
        "MAX_LENGTH",
    )
    assert _answer(JsonPointerFormat(min_length=4).read_json_pointer, document, 50, 53) == (
        "constraint",
        "MIN_LENGTH",
    )
    # A document of more octets than the limit is read in a part of fewer.
    big = "x" * 5000 + "/a" + "x" * 5000
    assert STANDARD.read_json_pointer(big, 5000, 5002).tokens == ("a",)


def test_copies_nothing_of_the_rest() -> None:
    document = "\U0001f600" * 3_000_000 + "/ab" + "\U0001f600" * 3_000_000
    ascii_document = "x" * 20_000_000 + "/ab" + "x" * 20_000_000
    for text, start in ((document, 3_000_000), (ascii_document, 20_000_000)):
        for read in (STANDARD.read_json_pointer, JsonPointerFormat().read_json_pointer):
            tracemalloc.start()
            try:
                assert read(text, start, start + 3).tokens == ("ab",)
                peak = tracemalloc.get_traced_memory()[1]
            finally:
                tracemalloc.stop()
            assert peak < 2000, peak
        # And a fragment, with a ``%`` in it, which is copied once for the part alone.
    fragment = "x" * 20_000_000 + "/a%2Fb" + "x" * 20_000_000
    tracemalloc.start()
    try:
        assert FRAGMENT.read_json_pointer(fragment, 20_000_000, 20_000_006).tokens == ("a", "b")
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < 3000, peak
    # Not the rest of the document, whether the part is at its start, in its middle or at its end.
    for text in ("/ab" + "x" * 20_000_000, "x" * 20_000_000 + "/ab"):
        start = 0 if text.startswith("/") else 20_000_000
        tracemalloc.start()
        try:
            assert STANDARD.read_json_pointer(text, start, start + 3).tokens == ("ab",)
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        assert peak < 2000, peak
