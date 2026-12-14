"""The options of a parser: what makes one, what does not, and what a parser is."""

import copy
import enum
import inspect
import pickle
import re
from typing import Any

import pytest

from ltr8.jsonpointer import (
    JsonPointer,
    JsonPointerConstraintError,
    JsonPointerFragmentParser,
    JsonPointerParser,
    JsonPointerSyntaxError,
)
from tests import LONE

PARSERS: list[Any] = [JsonPointerParser, JsonPointerFragmentParser]
# The default and the upper bound of each, which are the library's own.
LIMITS = {JsonPointerParser: (1024, 8192), JsonPointerFragmentParser: (8192, 65536)}


class Number(enum.IntEnum):
    TEN = 10


@pytest.mark.parametrize("parser", PARSERS)
def test_options_that_admit_nothing_make_no_parser_each_rule_once_with_its_message(
    parser: Any,
) -> None:
    default, upper = LIMITS[parser]
    cases = [
        ({"max_length": -1}, "max_length is below 0"),
        ({"min_length": -1}, "min_length is below 0"),
        ({"max_length": -1, "min_length": -1}, "max_length is below 0"),
        ({"max_length": upper + 1}, f"max_length is above {upper}, the upper bound"),
        ({"min_length": upper + 1}, f"min_length is above {upper}, the upper bound"),
        ({"min_length": default + 1}, "min_length is above max_length, set or by default"),
        ({"min_length": 5, "max_length": 4}, "min_length is above max_length, set or by default"),
        ({"min_length": 1, "max_length": 0}, "min_length is above max_length, set or by default"),
        (
            {"min_length": upper, "max_length": upper - 1},
            "min_length is above max_length, set or by default",
        ),
    ]
    for options, message in cases:
        with pytest.raises(ValueError, match=f"^{re.escape(message)}$") as caught:
            parser(**options)
        assert type(caught.value) is ValueError
    # What the rules admit, at their edges.
    assert parser(max_length=0).max_length == 0
    assert parser(min_length=0, max_length=0).min_length == 0
    assert parser(max_length=upper).max_length == upper
    assert parser(min_length=default).min_length == default
    assert parser(min_length=upper, max_length=upper).min_length == upper
    assert parser(max_length=7, min_length=7).min_length == 7
    assert parser().max_length is None
    assert parser().min_length is None


@pytest.mark.parametrize("parser", PARSERS)
def test_an_option_that_is_no_whole_number_is_a_type_error(parser: Any) -> None:
    for name in ("max_length", "min_length"):
        for bad, shown in (
            (True, "bool"),
            (False, "bool"),
            (1.0, "float"),
            ("1", "str"),
            (b"1", "bytes"),
            (1.5, "float"),
        ):
            with pytest.raises(TypeError) as caught:
                parser(**{name: bad})
            assert str(caught.value) == f"{name} must be an int, not {shown}"
        with pytest.raises(TypeError):
            parser(**{name: [1]})
    # None is the option left out, and zero is a number that is set.
    assert parser(max_length=None, min_length=None) == parser()
    assert parser(max_length=0) != parser()


@pytest.mark.parametrize("parser", PARSERS)
def test_every_option_is_by_keyword(parser: Any) -> None:
    parameters = inspect.signature(parser).parameters
    assert list(parameters) == ["max_length", "min_length"]
    assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for p in parameters.values())
    assert all(p.default is None for p in parameters.values())
    with pytest.raises(TypeError):
        parser(10)
    with pytest.raises(TypeError):
        parser(length=3)
    with pytest.raises(TypeError):
        parser(max_length=1, max_length2=2)


@pytest.mark.parametrize("parser", PARSERS)
def test_a_parser_holds_plain_ints_and_not_the_callers_objects(parser: Any) -> None:
    made = parser(max_length=Number.TEN, min_length=Number.TEN)
    assert type(made.max_length) is int
    assert type(made.min_length) is int
    assert repr(made) == f"{parser.__name__}(max_length=10, min_length=10)"
    assert type(pickle.loads(pickle.dumps(made)).max_length) is int
    assert pickle.dumps(made) == pickle.dumps(parser(max_length=10, min_length=10))


@pytest.mark.parametrize("parser", PARSERS)
def test_two_parsers_of_the_same_options_are_equal_hash_alike_and_copy_whole(parser: Any) -> None:
    default, _ = LIMITS[parser]
    one = parser(max_length=20, min_length=3)
    two = parser(min_length=3, max_length=20)
    assert one == two
    assert hash(one) == hash(two)
    assert one != parser(max_length=20)
    assert one != parser(max_length=20, min_length=4)
    assert one != parser(max_length=21, min_length=3)
    # One made with the default as its maximum is another parser that reads the same texts.
    assert parser(max_length=default) != parser()
    assert parser() == parser()
    assert {one, two} == {one}
    other = JsonPointerFragmentParser if parser is JsonPointerParser else JsonPointerParser
    assert parser() != other()
    assert (parser() == other()) is False
    assert one not in {"not a parser", 20}
    for clone in (copy.copy(one), copy.deepcopy(one), pickle.loads(pickle.dumps(one))):
        assert clone == one
        assert type(clone) is parser
        assert hash(clone) == hash(one)
        assert (clone.max_length, clone.min_length) == (20, 3)
    for protocol in range(pickle.HIGHEST_PROTOCOL + 1):
        assert pickle.loads(pickle.dumps(parser(), protocol)) == parser()
    assert repr(parser()) == f"{parser.__name__}()"
    assert repr(parser(min_length=2)) == f"{parser.__name__}(min_length=2)"
    assert repr(parser(max_length=0)) == f"{parser.__name__}(max_length=0)"


@pytest.mark.parametrize("parser", PARSERS)
def test_a_parser_is_immutable(parser: Any) -> None:
    made = parser(max_length=20)
    for name in ("max_length", "min_length", "other", "_most", "_least"):
        with pytest.raises(AttributeError):
            setattr(made, name, 1)
        with pytest.raises(AttributeError):
            delattr(made, name)
    assert made.max_length == 20
    assert not hasattr(made, "__dict__")


def test_the_options_are_judged_before_any_character_and_the_least_first() -> None:
    # ``/~`` is refused for its escape, and is of two octets.
    assert JsonPointer.try_parse("/~") is None
    parser = JsonPointerParser(max_length=1)
    with pytest.raises(ValueError, match=r"max_length 1$"):
        parser.parse("/~")
    parser = JsonPointerParser(min_length=3)
    with pytest.raises(ValueError, match=r"min_length 3$"):
        parser.parse("/~")
    # Both are broken by no one text: the least is judged first where a text could break both.
    assert JsonPointerParser(min_length=0, max_length=0).parse("") == JsonPointer()
    for fragment in (False, True):
        made = (JsonPointerFragmentParser if fragment else JsonPointerParser)(max_length=5)
        for text, constraint in (("/aaaaaa", "MAX_LENGTH"), ("/~~~~~~", "MAX_LENGTH")):
            with pytest.raises(JsonPointerConstraintError) as caught:
                made.parse(text)
            assert caught.value.constraint == constraint


def _verdict(parser: Any, text: str) -> str:
    try:
        parser.parse(text)
    except JsonPointerSyntaxError as error:
        return error.reason
    except JsonPointerConstraintError as error:
        return error.constraint
    return "read"


def test_a_text_is_counted_in_the_octets_of_its_utf_8() -> None:
    # Of 1, 2, 3 and 4 octets, and a lone surrogate, which counts three and is then no text.
    for character, octets in (
        ("a", 1),
        ("\U000000e9", 2),
        ("\U000020ac", 3),
        ("\U0001f600", 4),
        (LONE, 3),
    ):
        text = "/" + character * 4
        size = 1 + 4 * octets
        read = "ENCODING" if character == LONE else "read"
        assert _verdict(JsonPointerParser(max_length=size - 1), text) == "MAX_LENGTH"
        assert _verdict(JsonPointerParser(max_length=size), text) == read
        assert _verdict(JsonPointerParser(max_length=size + 1), text) == read
        assert _verdict(JsonPointerParser(min_length=size - 1), text) == read
        assert _verdict(JsonPointerParser(min_length=size), text) == read
        assert _verdict(JsonPointerParser(min_length=size + 1), text) == "MIN_LENGTH"
        assert _verdict(JsonPointerParser(min_length=size, max_length=size), text) == read


class _Liar(int):
    """An ``int`` that compares as no number above or below anything."""

    def __lt__(self, other: object) -> bool:
        return False

    def __gt__(self, other: object) -> bool:
        return False

    def __le__(self, other: object) -> bool:
        return True

    def __ge__(self, other: object) -> bool:
        return True


def test_an_option_is_made_a_plain_int_before_it_is_compared() -> None:
    # An ``int`` subclass that says it is neither below 0 nor above the bound would pass both.
    for parser in (JsonPointerParser, JsonPointerFragmentParser):
        with pytest.raises(ValueError, match="is above"):
            parser(max_length=_Liar(10**6))
        with pytest.raises(ValueError, match="is below 0"):
            parser(min_length=_Liar(-1))
        with pytest.raises(ValueError, match="is above"):
            parser(max_length=_Liar(10**6), min_length=_Liar(5))
