"""
What a refused read of octets costs, in each form: a few calls a block, and never one a character
or an ill-formed subpart. No test of this library reads a clock, so the cost is held by the calls
a read makes; its time over 1,000,000 octets is measured outside the tests, and grows as the octets
do.
"""

import sys
from collections.abc import Callable
from types import FrameType
from typing import Any

import pytest

from ltr8.jsonpointer import JsonPointerFormat

EMOJI = "\U0001f600".encode()
# A bound that refuses each text of either size for its length, the dearest refusal of octets: its
# count decodes the whole range.
FORMATS = {
    "text": JsonPointerFormat(max_length=1000),
    "fragment": JsonPointerFormat(form="fragment", max_length=1000),
}


def _fill(unit: bytes, size: int, tail: bytes = b"") -> bytes:
    body = size - len(tail)
    return (unit * (body // len(unit) + 1))[:body] + tail


def _worst(size: int) -> dict[str, bytes]:
    """
    Octets of ``size`` each format refuses, whose every octet a raising read counts: each kind of
    ill-formed UTF-8, characters of two and of four octets, and the grammar up to a fault at its
    end, whose length refuses it first.
    """
    return {
        "FF": _fill(b"\xff", size),
        "E2 82": _fill(b"\xe2\x82", size),
        "ED A0 80": _fill(b"\xed\xa0\x80", size),
        "F4 90 80 80": _fill(b"\xf4\x90\x80\x80", size),
        "C0 AF": _fill(b"\xc0\xaf", size),
        "U+1F600 FF": _fill(EMOJI + b"\xff", size),
        "slash e-acute": _fill(b"/\xc3\xa9", size),
        "~0 then ~": _fill(b"/~0", size, b"~"),
        "%C3%A9 then %FF": _fill(b"/%C3%A9", size, b"%FF"),
    }


def _refused(call: Callable[[Any], object], octets: bytes) -> None:
    """The read, which refuses by raising, or by answering None or False where it is quiet."""
    try:
        answer = call(octets)
    except ValueError:
        return
    if answer is not None and answer is not False:
        raise AssertionError("the octets were read")


def _calls(call: Callable[[Any], object], octets: bytes) -> int:
    """The calls made by a refused read, of Python's functions and of the host's."""
    made = 0

    def count(frame: FrameType, event: str, arg: object) -> None:
        nonlocal made
        if event in {"call", "c_call"}:
            made += 1

    sys.setprofile(count)
    try:
        _refused(call, octets)
    finally:
        sys.setprofile(None)
    return made


@pytest.mark.parametrize("form", FORMATS)
def test_a_refused_read_of_octets_makes_a_few_calls_a_block_and_none_a_character(
    form: str,
) -> None:
    fmt = FORMATS[form]
    for kind, octets in _worst(100_000).items():
        assert fmt.try_read(octets) is None
        # A few dozen today, for 100,000 octets: a call a character would be 100,000.
        assert _calls(fmt.read, octets) < 1_000, (form, kind)
        assert _calls(fmt.try_read, octets) < 1_000, (form, kind)
        assert _calls(fmt.is_valid, octets) < 1_000, (form, kind)
