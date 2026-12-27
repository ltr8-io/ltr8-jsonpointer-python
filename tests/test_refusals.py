"""The refusals: each message whole, what they carry, and that they pickle and keep no text."""

import copy
import gc
import pickle
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest

from ltr8.jsonpointer import (
    JsonPointer,
    JsonPointerConstraintError,
    JsonPointerFormat,
    JsonPointerParserError,
    JsonPointerSyntaxError,
)
from tests import FRAGMENT, LONE, STANDARD

# What stands before the part read, so that its index is not its place in the part: a character
# beyond ASCII and one beyond U+FFFF, which count one each.
BEFORE = "\U000000e9\U0001f600 "
START = len(BEFORE)
# Characters that a message would show if it quoted the text: none of them is in any message.
SECRET = f"\U000000e9\U0001f600\U0000ff21\n\x00{LONE}"


def _refusal(read: Any, text: str, *arguments: int) -> JsonPointerParserError:
    with pytest.raises(JsonPointerParserError) as caught:
        read(text, *arguments)
    return caught.value


def test_the_message_of_a_character_quotes_nothing_of_it() -> None:
    for character in SECRET + ' #[]^|{}<>`"\\':
        error = _refusal(FRAGMENT.read_json_pointer, BEFORE + "/a" + character + "b", START)
        assert isinstance(error, JsonPointerSyntaxError)
        assert (error.reason, error.index) == ("CHARACTER", START + 2)
        assert str(error) == f"the character at index {START + 2} is not one that a fragment admits"


def test_the_messages_of_each_kind_of_refusal_are_these() -> None:
    cases = [
        (
            FRAGMENT.read_json_pointer,
            "/a" + "\U000000e9",
            ("CHARACTER", START + 2),
            f"the character at index {START + 2} is not one that a fragment admits",
        ),
        (
            FRAGMENT.read_json_pointer,
            "/a%4",
            ("PERCENT", START + 2),
            f"the '%' at index {START + 2} is not followed by two hexadecimal digits",
        ),
        (
            FRAGMENT.read_json_pointer,
            "/a%C3",
            ("ENCODING", START + 2),
            f"the text is no UTF-8 at index {START + 2}, a lone surrogate or an octet that is none",
        ),
        (
            STANDARD.read_json_pointer,
            f"/a{LONE}",
            ("ENCODING", START + 2),
            f"the text is no UTF-8 at index {START + 2}, a lone surrogate or an octet that is none",
        ),
        (
            STANDARD.read_json_pointer,
            "a/",
            ("START", START),
            f"the text is not empty and its first character, at index {START}, is not '/'",
        ),
        (
            FRAGMENT.read_json_pointer,
            "a/",
            ("START", START),
            f"the text is not empty and its first character, at index {START}, is not '/'",
        ),
        (
            STANDARD.read_json_pointer,
            "/a~\U0001f600",
            ("ESCAPE", START + 2),
            f"the '~' at index {START + 2} is not followed by '0' or '1'",
        ),
        (
            FRAGMENT.read_json_pointer,
            "/a%7E",
            ("ESCAPE", START + 2),
            f"the '~' at index {START + 2} is not followed by '0' or '1'",
        ),
    ]
    for read, text, refusal, message in cases:
        error = _refusal(read, BEFORE + text, START)
        assert isinstance(error, JsonPointerSyntaxError)
        assert (error.reason, error.index) == refusal, text
        assert str(error) == message, text
        # The message is the one argument that shows, and the three arguments are what is held.
        assert error.args == (message, *refusal)
        assert not set(str(error)) & set(SECRET), text


def test_the_message_of_a_constraint_is_as_stated_and_quotes_no_text() -> None:
    long = "/" + "\U000000e9" * 1100
    cases = [
        (
            JsonPointerFormat(max_length=10).read_json_pointer,
            BEFORE + long,
            "MAX_LENGTH",
            "max_length 10",
        ),
        (
            JsonPointerFormat(max_length=0).read_json_pointer,
            "/\U0001f600",
            "MAX_LENGTH",
            "max_length 0",
        ),
        (
            JsonPointerFormat(min_length=1000).read_json_pointer,
            "/\U0001f600",
            "MIN_LENGTH",
            "min_length 1000",
        ),
        (
            JsonPointerFormat(form="fragment", max_length=3).read_json_pointer,
            "/%C3",
            "MAX_LENGTH",
            "max_length 3",
        ),
        (
            JsonPointerFormat(form="fragment", min_length=9).read_json_pointer,
            "/%C3",
            "MIN_LENGTH",
            "min_length 9",
        ),
        (STANDARD.read_json_pointer, long, "MAX_LENGTH", "max_length 1024"),
        (FRAGMENT.read_json_pointer, "/" * 8193, "MAX_LENGTH", "max_length 8192"),
    ]
    for read, text, constraint, option in cases:
        error = _refusal(read, text)
        assert isinstance(error, JsonPointerConstraintError)
        assert error.constraint == constraint
        more = "more" if constraint == "MAX_LENGTH" else "fewer"
        message = f"the text is of {more} code points than {option}"
        assert str(error) == message
        # The bound is the figure of the option, and no part of the text.
        assert error.bound == int(option.rsplit(" ", 1)[1])
        assert error.args == (message, constraint, error.bound)
        assert not hasattr(error, "index")
        assert not set(str(error)) & set(SECRET)


def test_the_error_types() -> None:
    assert issubclass(JsonPointerSyntaxError, JsonPointerParserError)
    assert issubclass(JsonPointerConstraintError, JsonPointerParserError)
    assert issubclass(JsonPointerParserError, ValueError)
    assert JsonPointerSyntaxError.__mro__[1] is JsonPointerParserError
    assert JsonPointerConstraintError.__mro__[1] is JsonPointerParserError


def _all_refusals() -> Iterator[ValueError]:
    yield _refusal(STANDARD.read_json_pointer, BEFORE + "a/", START)
    yield _refusal(FRAGMENT.read_json_pointer, BEFORE + "/a%80", START)
    yield _refusal(JsonPointerFormat(max_length=2).read_json_pointer, "/abc")
    yield _refusal(JsonPointerFormat(form="fragment", min_length=9).read_json_pointer, "/abc")
    # A token to write is no text that is read: its refusal is a plain ``ValueError``.
    with pytest.raises(ValueError, match="lone surrogate") as caught:
        JsonPointer([f"a{LONE}"])
    assert type(caught.value) is ValueError
    yield caught.value


def test_pickles_and_copies_whole() -> None:
    # An exception that does not pickle breaks the pool of the process that raises it.
    for error in _all_refusals():
        error.add_note("a note")
        for clone in (
            pickle.loads(pickle.dumps(error)),
            copy.copy(error),
            copy.deepcopy(error),
        ):
            assert type(clone) is type(error)
            assert clone.args == error.args
            assert str(clone) == str(error)
            assert vars(clone).keys() == vars(error).keys()
            for name, value in vars(error).items():
                if name != "__notes__":
                    assert getattr(clone, name) == value
    for protocol in range(pickle.HIGHEST_PROTOCOL + 1):
        for error in _all_refusals():
            clone = pickle.loads(pickle.dumps(error, protocol))
            assert (str(clone), clone.args) == (str(error), error.args)


def test_keeps_nothing_of_the_text() -> None:
    text = "/\U0001f600~\U0000ff21" * 2
    error = _refusal(STANDARD.read_json_pointer, text)
    assert isinstance(error, JsonPointerSyntaxError)
    held = [*vars(error).values(), *error.args, error.__cause__, error.__context__]
    assert all(value is not text for value in held)
    assert {value for value in held if isinstance(value, str)} == {str(error), error.reason}
    assert error.__cause__ is None
    assert error.__suppress_context__ is False
    assert error.__context__ is None


SECRET_TEXT = "/\U000000e9~0/%C3%A9"


def test_a_refusal_of_every_reason_has_no_context_that_holds_the_text() -> None:
    # A fragment refused for ENCODING was once raised from inside the handler of the host's decoder
    # error, whose ``object`` is the octets, which are the text: ``from None`` hides that and keeps
    # it as the ``__context__``.
    pointer = STANDARD.read_json_pointer
    fragment = FRAGMENT.read_json_pointer
    cases = [
        (pointer, "/a" + LONE, "ENCODING"),
        (pointer, "a", "START"),
        (pointer, "/a~", "ESCAPE"),
        (fragment, "/a b", "CHARACTER"),
        (fragment, "/a%", "PERCENT"),
        (fragment, "/a%80", "ENCODING"),
        (fragment, "/a%C3%28", "ENCODING"),
        (fragment, "a", "START"),
        (fragment, "/a%7E", "ESCAPE"),
        (fragment, "/%C3%A9%FF" + "a" * 6000 + "%7E", "ENCODING"),
    ]
    reasons = set()
    for read, text, reason in cases:
        with pytest.raises(JsonPointerSyntaxError) as caught:
            read(text)
        error = caught.value
        assert error.reason == reason
        assert error.__context__ is None, text
        assert error.__cause__ is None
        assert error.__suppress_context__ is False
        reasons.add(error.reason)
    assert reasons == {"CHARACTER", "PERCENT", "ENCODING", "START", "ESCAPE"}
    # And with options, and in a range of a larger text, which reads the octets as well.
    with pytest.raises(JsonPointerSyntaxError) as caught:
        JsonPointerFormat(form="fragment", max_length=100).read_json_pointer("x/%80", 1)
    assert caught.value.__context__ is None


def test_says_the_same_where_the_digits_of_an_int_are_limited() -> None:
    # The least that ``sys.set_int_max_str_digits`` takes is 640, and an index is shown in digits.
    big = 10**700
    with _int_digits_limited(640):
        with pytest.raises(ValueError, match="digits"):
            str(big)
        for error in _all_refusals():
            assert str(error)
        expected = [str(error) for error in _all_refusals()]
        # A part that starts at an index of many digits is read, as ``re`` reads one, as empty.
        assert STANDARD.read_json_pointer("a", big, big + 5) == JsonPointer()
        assert STANDARD.read_json_pointer("/a", -big, big) == JsonPointer(["a"])
        # Options of many digits are refused without their number in the message.
        for option in ("max_length", "min_length"):
            for form in ("text", "fragment"):
                with pytest.raises(ValueError, match="the upper bound") as caught:
                    JsonPointerFormat(form=form, **{option: big})  # type: ignore[arg-type]
                assert str(caught.value) in {
                    f"{option} is above 8192, the upper bound",
                    f"{option} is above 65536, the upper bound",
                }
                with pytest.raises(ValueError, match=f"^{option} is below 0$"):
                    JsonPointerFormat(form=form, **{option: -big})  # type: ignore[arg-type]
    assert expected == [str(error) for error in _all_refusals()]


@contextmanager
def _int_digits_limited(limit: int) -> Iterator[None]:
    before = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(limit)
    try:
        yield
    finally:
        sys.set_int_max_str_digits(before)


def test_a_refusal_leaves_no_cycle_for_the_collector() -> None:
    gc.collect()
    gc.disable()
    try:
        for read, text in (
            (STANDARD.read_json_pointer, "a"),
            (STANDARD.read_json_pointer, "/~"),
            (FRAGMENT.read_json_pointer, "/%80"),
            (FRAGMENT.read_json_pointer, "/%"),
            (JsonPointerFormat(max_length=1).read_json_pointer, "/ab"),
        ):
            with pytest.raises(JsonPointerParserError):
                read(text)
            assert gc.collect() == 0, text
        with pytest.raises(ValueError, match="lone surrogate"):
            JsonPointer([LONE])
        assert gc.collect() == 0
        assert STANDARD.try_read_json_pointer("a") is None
        assert STANDARD.is_valid("a") is False
        assert gc.collect() == 0
    finally:
        gc.enable()


def test_the_traceback_holds_the_text_and_is_let_go_of_by_with_traceback() -> None:
    text = "/" * 3 + "~"
    with pytest.raises(JsonPointerParserError) as caught:
        STANDARD.read_json_pointer(text)
    error = caught.value
    assert error.__traceback__ is not None
    assert error.with_traceback(None).__traceback__ is None


def test_every_refusing_path_holds_nothing_of_the_text() -> None:
    # A text of a distinctive piece, refused on each path: for each reason, each constraint, the
    # fragment's octets that ltr8-unicode-units judges, a range of a larger text, and the parsers.
    piece = "q\U0001f600\U000000e9Z"
    parse, fragment = STANDARD.read_json_pointer, FRAGMENT.read_json_pointer
    paths: list[tuple[Any, str, tuple[int, ...]]] = [
        (parse, "/" + piece + LONE, ()),
        (parse, piece, ()),
        (parse, "/" + piece + "~", ()),
        (parse, "/" + piece * 400, ()),
        (parse, BEFORE + "/" + piece + "~", (START,)),
        (fragment, "/" + piece, ()),
        (fragment, "/" + piece[:1] + "%", ()),
        (fragment, "/a%C3%28" + "%41", ()),
        (fragment, "/a%80", ()),
        (fragment, "/a%E2%82", ()),
        (fragment, "/qZ%7E", ()),
        (fragment, "q" + "Z" * 9000, ()),
        (JsonPointerFormat(max_length=3).read_json_pointer, "/" + piece, ()),
        (JsonPointerFormat(min_length=40).read_json_pointer, "/" + piece, ()),
        (JsonPointerFormat(form="fragment", max_length=3).read_json_pointer, "/qZqZ", ()),
        (JsonPointerFormat(form="fragment", min_length=40).read_json_pointer, "/qZ", ()),
    ]
    for read, text, arguments in paths:
        error = _refusal(read, text, *arguments)
        held = [*vars(error).values(), *error.args, error.__cause__, error.__context__]
        assert error.__cause__ is None
        assert error.__context__ is None
        assert not getattr(error, "__notes__", None)
        # What is held is the message, the reason or the constraint, and an index: no text.
        named = {str(error), getattr(error, "reason", None), getattr(error, "constraint", None)}
        for value in held:
            assert value is None or isinstance(value, int) or value in named, (text, value)
        # No three characters of the text are in the message, as it was or as UTF-8's Latin-1.
        shown = str(error)
        for start in range(max(0, len(text) - 2)):
            if text[start : start + 3].isascii() and set(text[start : start + 3]) <= set("/ ~%"):
                continue
            assert text[start : start + 3] not in shown
        assert not set(shown) & set("\U0001f600\U000000e9Z\U0000ff21")
