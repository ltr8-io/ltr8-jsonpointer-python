"""The default maxima and their upper bounds, and the cost of a text over them."""

import itertools
import tracemalloc
from typing import Any

import pytest

from ltr8.jsonpointer import (
    JsonPointer,
    JsonPointerConstraintError,
    JsonPointerFragmentParser,
    JsonPointerParser,
    JsonPointerSyntaxError,
)
from ltr8.jsonpointer._length import is_longer_than, is_shorter_than
from tests import LONE

# The octets of UTF-8 a character takes, and one such character that is neither ``/`` nor ``~``.
CHARACTERS = {1: "a", 2: "\U000000e9", 3: "\U000020ac", 4: "\U0001f600"}


def _pointer(octets: int, width: int = 1) -> str:
    """A pointer of exactly this many octets of UTF-8, of tokens of characters of this width."""
    whole, rest = divmod(octets - 1, width)
    return "/" + CHARACTERS[width] * whole + "a" * rest


def _fragment(octets: int) -> str:
    return "/" + "a" * (octets - 1)


def _verdict(read: Any, text: str, *arguments: Any) -> str:
    try:
        read(text, *arguments)
    except JsonPointerSyntaxError as error:
        return error.reason
    except JsonPointerConstraintError as error:
        return error.constraint
    return "read"


@pytest.mark.parametrize("width", [1, 2, 3, 4])
def test_the_default_admits_1024_octets_of_a_pointer_and_refuses_one_more(width: int) -> None:
    for read in (JsonPointer.parse, JsonPointerParser().parse):
        assert _verdict(read, _pointer(1024, width)) == "read"
        assert _verdict(read, _pointer(1025, width)) == "MAX_LENGTH"
        assert _verdict(read, _pointer(1023, width)) == "read"
    assert JsonPointer.try_parse(_pointer(1025, width)) is None
    assert JsonPointer.is_valid(_pointer(1025, width)) is False


def test_the_default_admits_8192_octets_of_a_fragment_and_refuses_one_more() -> None:
    for read in (JsonPointer.parse_fragment, JsonPointerFragmentParser().parse):
        assert _verdict(read, _fragment(8192)) == "read"
        assert _verdict(read, _fragment(8193)) == "MAX_LENGTH"
    # The length of a fragment is of the text as written: ``%C3%A9`` is six octets.
    admitted = "/" + "%C3%A9" * 1365 + "a" * 1
    assert len(admitted) == 8192
    assert _verdict(JsonPointer.parse_fragment, admitted) == "read"
    assert _verdict(JsonPointer.parse_fragment, admitted + "a") == "MAX_LENGTH"


@pytest.mark.parametrize("width", [1, 2, 3, 4])
def test_the_upper_bound_of_a_pointer_is_8192_octets_and_no_more(width: int) -> None:
    parser = JsonPointerParser(max_length=8192)
    assert _verdict(parser.parse, _pointer(8192, width)) == "read"
    assert _verdict(parser.parse, _pointer(8193, width)) == "MAX_LENGTH"
    with pytest.raises(ValueError, match=r"^max_length is above 8192, the upper bound$"):
        JsonPointerParser(max_length=8193)


def test_the_upper_bound_of_a_fragment_is_65536_octets_and_no_more() -> None:
    parser = JsonPointerFragmentParser(max_length=65536)
    assert _verdict(parser.parse, _fragment(65536)) == "read"
    assert _verdict(parser.parse, _fragment(65537)) == "MAX_LENGTH"
    with pytest.raises(ValueError, match="max_length is above 65536, the upper bound"):
        JsonPointerFragmentParser(max_length=65537)
    # The fragment's bound is not the pointer's.
    assert JsonPointerFragmentParser(max_length=8193).max_length == 8193
    with pytest.raises(ValueError, match=r"^max_length is above 8192, the upper bound$"):
        JsonPointerParser(max_length=65536)


def test_a_limit_raised_reads_what_the_default_refuses_and_nothing_else_changes() -> None:
    text = _pointer(5000)
    assert JsonPointer.try_parse(text) is None
    assert JsonPointerParser(max_length=5000).parse(text) == JsonPointer([text[1:]])
    assert JsonPointerParser(max_length=4999).try_parse(text) is None
    assert JsonPointerParser(max_length=5000).try_parse(text + "~") is None


def test_the_length_is_judged_before_any_character_is_read() -> None:
    # Whatever else is wrong with a text over the limit, it is refused for the limit.
    for text in (
        "a" * 1025,
        "~" * 1025,
        "/" + LONE * 1025,
        LONE * 1025,
        "\U000000e9" * 1025,
    ):
        assert _verdict(JsonPointer.parse, text) == "MAX_LENGTH", text[:3]
    for text in ("#" * 8193, "%" * 8193, "/%80" * 4000, LONE * 8193, "\U000000e9" * 8193):
        assert _verdict(JsonPointer.parse_fragment, text) == "MAX_LENGTH", text[:3]
    # And under the least, before the text is read: the least is judged first.
    assert _verdict(JsonPointerParser(min_length=5).parse, "~") == "MIN_LENGTH"
    assert _verdict(JsonPointerFragmentParser(min_length=5).parse, "#") == "MIN_LENGTH"
    assert _verdict(JsonPointerParser(min_length=5).parse, LONE) == "MIN_LENGTH"
    # At the limit the text is read.
    assert _verdict(JsonPointer.parse, "a" * 1024) == "START"
    assert _verdict(JsonPointer.parse_fragment, "#" * 8192) == "CHARACTER"


def test_a_text_that_breaks_both_options_is_refused_for_the_least() -> None:
    # No such text for options that admit something; one that is short and then long cannot be.
    parser = JsonPointerParser(min_length=3, max_length=3)
    assert _verdict(parser.parse, "/a") == "MIN_LENGTH"
    assert _verdict(parser.parse, "/aaa") == "MAX_LENGTH"
    assert _verdict(parser.parse, "/aa") == "read"


def test_the_counting_functions_say_whether_and_stop_where_the_rest_changes_nothing() -> None:
    text = "\U000000e9" * 10
    # Each character is two octets: 20.
    for limit, longer in ((19, True), (20, False), (21, False), (40, False), (9, True)):
        assert is_longer_than(text, 0, 10, limit) is longer
    for least, shorter in ((20, False), (21, True), (40, True), (41, True), (10, False)):
        assert is_shorter_than(text, 0, 10, least) is shorter
    # A range is counted alone, and what stands around it is not.
    around = "\U0001f600" * 5 + text + "\U0001f600" * 5
    assert is_longer_than(around, 5, 15, 19)
    assert not is_longer_than(around, 5, 15, 20)
    assert is_shorter_than(around, 5, 15, 21)
    assert not is_shorter_than(around, 5, 15, 20)
    # A lone surrogate counts three.
    assert is_longer_than(LONE * 3, 0, 3, 8)
    assert not is_longer_than(LONE * 3, 0, 3, 9)
    # The empty range.
    assert not is_longer_than("", 0, 0, 0)
    assert not is_shorter_than("", 0, 0, 0)
    assert is_shorter_than("", 0, 0, 1)


def test_the_counting_functions_agree_with_the_encoding_over_every_short_text() -> None:
    alphabet = ["a", "\U000000e9", "\U000020ac", "\U0001f600", LONE]
    count = 0
    for size in range(5):
        for letters in itertools.product(alphabet, repeat=size):
            text = "".join(letters)
            octets = len(text.encode("utf-8", "surrogatepass"))
            for limit in range(18):
                assert is_longer_than(text, 0, size, limit) is (octets > limit), (text, limit)
                assert is_shorter_than(text, 0, size, limit) is (octets < limit), (text, limit)
            count += 1
    assert count == sum(5**n for n in range(5))


def _peak(run: Any) -> int:
    tracemalloc.start()
    try:
        run()
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def test_a_text_over_the_limit_is_refused_without_a_look_at_it_or_a_copy() -> None:
    # 20 million characters, as one kind and then another: nothing but the refusal is allocated.
    ascii_text = "a" * 20_000_000
    beyond = "\U000000e9" * 20_000_000
    astral = "\U0001f600" * 5_000_000
    for text in (ascii_text, beyond, astral):
        for read in (
            JsonPointer.parse,
            JsonPointer.parse_fragment,
            JsonPointerParser(max_length=8192).parse,
            JsonPointerFragmentParser(max_length=65536).parse,
        ):
            peak = _peak(lambda text=text, read=read: _verdict(read, text))
            assert peak < 20_000, (len(text), read)
        assert _peak(lambda text=text: JsonPointer.try_parse(text)) < 20_000
        assert _peak(lambda text=text: JsonPointer.is_valid_fragment(text)) < 20_000


def test_a_text_within_the_limit_beyond_ascii_is_counted_in_a_copy_of_itself_at_most() -> None:
    # The largest a read counts is the limit: 8,192 characters of four octets, encoded once.
    text = "/" + "\U0001f600" * 2047 + "a"
    assert _peak(lambda: JsonPointerParser(max_length=8192).parse(text)) < 8192 * 4 * 2
    big = "\U000000e9" * 8191
    assert _peak(lambda: JsonPointerParser(max_length=8192).try_parse("/" + big)) < 8192 * 4 * 2


def test_the_count_of_a_part_of_a_larger_text_is_the_count_of_the_part() -> None:
    document = "\U0001f600" * 3_000_000 + "/ab" + "\U0001f600" * 3_000_000
    start = 3_000_000
    assert JsonPointerParser(max_length=3).parse(document, start, start + 3).tokens == ("ab",)
    assert (
        _verdict(JsonPointerParser(max_length=2).parse, document, start, start + 3) == "MAX_LENGTH"
    )
    assert (
        _verdict(JsonPointerParser(min_length=4).parse, document, start, start + 3) == "MIN_LENGTH"
    )
    assert _peak(lambda: JsonPointer.parse(document, start, start + 3)) < 2000


def test_the_greatest_fragment_holds_a_small_multiple_of_its_octets() -> None:
    # The grammar of a fragment is one possessive run, which keeps no way back for a character. A
    # run with no possessive group holds 4.3 MB for 65,536 octets, a pattern that is no run of its
    # own: what is measured here is 1.6 KB.
    parser = JsonPointerFragmentParser(max_length=65536)
    plain = "/" + "a" * 65535
    assert _peak(lambda: parser.parse(plain)) < 8192
    pointer = "/" + "a" * 8191
    assert _peak(lambda: JsonPointerParser(max_length=8192).parse(pointer)) < 4096
    # A fault last holds as little.
    character, percent = "/" + "a" * 65534 + "#", "/" + "a" * 65534 + "%"
    assert _peak(lambda: parser.try_parse(character)) < 8192
    assert _peak(lambda: parser.try_parse(percent)) < 8192
    # Escaped octets are made into octets, and the octets into a text: 3.4 times the octets at the
    # most for texts of escaped octets that are UTF-8, and a ``=`` costs ten times, which the
    # README says. They are held here so that a copy more is seen.
    escaped = "/" + "%C3%A9" * 10_922
    assert len(escaped) == 65533
    assert _peak(lambda: parser.parse(escaped)) < 4 * 65536
    equals = "/" + "=" * 65532 + "%41"
    assert len(equals) == 65536
    assert _peak(lambda: parser.parse(equals)) < 11 * 65536
