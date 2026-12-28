"""The options of a format: what makes one, what does not, and what a format is."""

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
    JsonPointerFormat,
    JsonPointerSyntaxError,
)
from tests import FRAGMENT, LONE, STANDARD

FORMS = ["text", "fragment"]
# The default and the upper bound of each, which are the library's own.
LIMITS = {"text": (1024, 8192), "fragment": (8192, 65536)}


class Number(enum.IntEnum):
    TEN = 10


def _make(form: str, **options: Any) -> JsonPointerFormat:
    return JsonPointerFormat(form=form, **options)  # type: ignore[arg-type]


@pytest.mark.parametrize("form", FORMS)
def test_options_that_admit_nothing_make_no_format_each_rule_once_with_its_message(
    form: str,
) -> None:
    default, upper = LIMITS[form]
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
            _make(form, **options)
        assert type(caught.value) is ValueError
    # What the rules admit, at their edges.
    assert _make(form, max_length=0).max_length == 0
    assert _make(form, min_length=0, max_length=0).min_length == 0
    assert _make(form, max_length=upper).max_length == upper
    assert _make(form, min_length=default).min_length == default
    assert _make(form, min_length=upper, max_length=upper).min_length == upper
    assert _make(form, max_length=7, min_length=7).min_length == 7


@pytest.mark.parametrize("form", FORMS)
def test_an_accessor_answers_the_option_in_force(form: str) -> None:
    default, _ = LIMITS[form]
    made = _make(form)
    assert (made.form, made.max_length, made.min_length) == (form, default, 0)
    assert type(made.max_length) is int
    assert type(made.min_length) is int
    made = _make(form, max_length=9, min_length=2)
    assert (made.form, made.max_length, made.min_length) == (form, 9, 2)
    # A format made again of what its accessors answer is the format.
    again = JsonPointerFormat(
        form=made.form, max_length=made.max_length, min_length=made.min_length
    )
    assert again == made
    assert (STANDARD.form, FRAGMENT.form) == ("text", "fragment")


def test_a_form_is_one_of_the_two() -> None:
    for bad in ("TEXT", "Fragment", "pointer", ""):
        with pytest.raises(ValueError, match=r"^form is neither 'text' nor 'fragment'$"):
            JsonPointerFormat(form=bad)  # type: ignore[arg-type]
    for wrong in (None, 1, b"text"):
        with pytest.raises(TypeError, match=r"^form must be a str, not "):
            JsonPointerFormat(form=wrong)  # type: ignore[arg-type]

    class Mine(str):
        __slots__ = ()

    made = JsonPointerFormat(form=Mine("fragment"))  # type: ignore[arg-type]
    held: object = made.form
    assert type(held) is str
    assert made == FRAGMENT


@pytest.mark.parametrize("form", FORMS)
def test_an_option_that_is_no_whole_number_is_a_type_error(form: str) -> None:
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
                _make(form, **{name: bad})
            assert str(caught.value) == f"{name} must be an int, not {shown}"
        with pytest.raises(TypeError):
            _make(form, **{name: [1]})
    # None is the option left out, and zero is a number that is set.
    assert _make(form, max_length=None, min_length=None) == _make(form)
    assert _make(form, max_length=0) != _make(form)


def test_every_option_is_by_keyword() -> None:
    parameters = inspect.signature(JsonPointerFormat).parameters
    assert list(parameters) == ["form", "max_length", "min_length", "read_refusal", "write_refusal"]
    assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for p in parameters.values())
    assert parameters["form"].default == "text"
    assert all(p.default is None for name, p in parameters.items() if name != "form")
    with pytest.raises(TypeError):
        JsonPointerFormat(10)  # type: ignore[call-arg, arg-type]
    with pytest.raises(TypeError):
        JsonPointerFormat(length=3)  # type: ignore[call-arg]
    with pytest.raises(TypeError):
        JsonPointerFormat(max_length=1, max_length2=2)  # type: ignore[call-arg]


@pytest.mark.parametrize("form", FORMS)
def test_a_format_holds_plain_ints_and_not_the_callers_objects(form: str) -> None:
    made = _make(form, max_length=Number.TEN, min_length=Number.TEN)
    assert type(made.max_length) is int
    assert type(made.min_length) is int
    shown = "" if form == "text" else "form='fragment', "
    assert repr(made) == f"JsonPointerFormat({shown}max_length=10, min_length=10)"
    assert type(pickle.loads(pickle.dumps(made)).max_length) is int
    assert pickle.dumps(made) == pickle.dumps(_make(form, max_length=10, min_length=10))


class _Refusal:
    def syntax(self, *handed: object) -> Exception:
        return ValueError()

    def length(self, *handed: object) -> Exception:
        return ValueError()

    def unwritable(self, *handed: object) -> Exception:
        return ValueError()


@pytest.mark.parametrize("form", FORMS)
def test_two_formats_of_the_same_options_are_equal_hash_alike_and_copy_whole(form: str) -> None:
    default, _ = LIMITS[form]
    one = _make(form, max_length=20, min_length=3)
    two = _make(form, min_length=3, max_length=20)
    assert one == two
    assert hash(one) == hash(two)
    assert one != _make(form, max_length=20)
    assert one != _make(form, max_length=20, min_length=4)
    assert one != _make(form, max_length=21, min_length=3)
    # One made with the default as its maximum reads and writes as one given nothing, and is it.
    assert _make(form, max_length=default) == _make(form)
    assert _make(form, min_length=0) == _make(form)
    assert _make(form) == _make(form)
    assert {one, two} == {one}
    other = "fragment" if form == "text" else "text"
    assert _make(form) != _make(other)
    # The form is of the format, though every bound is the same.
    for bounds in ({"max_length": 1024}, {"max_length": 64, "min_length": 2}):
        assert _make(form, **bounds) != _make(other, **bounds)
        assert {_make(form, **bounds), _make(other, **bounds)} != {_make(form, **bounds)}
    assert _make("fragment", max_length=1024) != STANDARD
    assert (_make(form) == _make(other)) is False
    assert one not in {"not a format", 20}
    # The refusals are of the format: one of another refusal is another format, by identity.
    mine = _Refusal()
    assert _make(form, read_refusal=mine) == _make(form, read_refusal=mine)
    assert _make(form, read_refusal=mine) != _make(form)
    assert _make(form, read_refusal=mine) != _make(form, read_refusal=_Refusal())
    assert _make(form, write_refusal=mine) != _make(form)
    assert _make(form, write_refusal=mine) != _make(form, read_refusal=mine)
    assert _make(form, read_refusal=JsonPointerFormat.DEFAULT_READ_REFUSAL) == _make(form)
    for clone in (copy.copy(one), copy.deepcopy(one), pickle.loads(pickle.dumps(one))):
        assert clone == one
        assert type(clone) is JsonPointerFormat
        assert hash(clone) == hash(one)
        assert (clone.form, clone.max_length, clone.min_length) == (form, 20, 3)
    for protocol in range(pickle.HIGHEST_PROTOCOL + 1):
        assert pickle.loads(pickle.dumps(_make(form), protocol)) == _make(form)
    shown = "" if form == "text" else "form='fragment'"
    joined = ", " if shown else ""
    assert repr(_make(form)) == f"JsonPointerFormat({shown})"
    assert repr(_make(form, min_length=2)) == f"JsonPointerFormat({shown}{joined}min_length=2)"
    assert repr(_make(form, max_length=0)) == f"JsonPointerFormat({shown}{joined}max_length=0)"


def test_the_formats_of_no_option_are_the_constants() -> None:
    assert JsonPointerFormat() == STANDARD
    assert JsonPointerFormat(form="fragment") == FRAGMENT
    assert STANDARD != FRAGMENT
    assert pickle.loads(pickle.dumps(STANDARD)) == STANDARD
    assert repr(STANDARD) == "JsonPointerFormat()"
    assert repr(FRAGMENT) == "JsonPointerFormat(form='fragment')"


@pytest.mark.parametrize("form", FORMS)
def test_a_format_is_immutable(form: str) -> None:
    made = _make(form, max_length=20)
    for name in ("max_length", "min_length", "form", "other", "_most", "_least", "_read_refusal"):
        with pytest.raises(AttributeError):
            setattr(made, name, 1)
        with pytest.raises(AttributeError):
            delattr(made, name)
    assert made.max_length == 20
    assert not hasattr(made, "__dict__")


def test_the_options_are_judged_before_any_character_and_the_least_first() -> None:
    # ``/~`` is refused for its escape, and is of two code points.
    assert STANDARD.try_read("/~") is None
    made = JsonPointerFormat(max_length=1)
    with pytest.raises(ValueError, match=r"max_length 1$"):
        made.read("/~")
    made = JsonPointerFormat(min_length=3)
    with pytest.raises(ValueError, match=r"min_length 3$"):
        made.read("/~")
    # Both are broken by no one text: the least is judged first where a text could break both.
    assert JsonPointerFormat(min_length=0, max_length=0).read("") == JsonPointer()
    for form in FORMS:
        made = _make(form, max_length=5)
        for text, constraint in (("/aaaaaa", "MAX_LENGTH"), ("/~~~~~~", "MAX_LENGTH")):
            with pytest.raises(JsonPointerConstraintError) as caught:
                made.read(text)
            assert caught.value.constraint == constraint


def _verdict(made: JsonPointerFormat, text: str | bytes) -> str:
    try:
        made.read(text)
    except JsonPointerSyntaxError as error:
        return error.reason
    except JsonPointerConstraintError as error:
        return error.constraint
    return "read"


def test_a_text_is_counted_in_its_code_points() -> None:
    # Of 1, 2, 3 and 4 octets, and a lone surrogate, which is one and is then no text: each counts
    # one, however many octets its UTF-8 takes, in a ``str`` and in octets alike.
    for character in ("a", "\U000000e9", "\U000020ac", "\U0001f600", LONE):
        text = "/" + character * 4
        size = 5
        read = "ENCODING" if character == LONE else "read"
        texts: list[str | bytes] = [text] if character == LONE else [text, text.encode()]
        for given in texts:
            assert _verdict(JsonPointerFormat(max_length=size - 1), given) == "MAX_LENGTH"
            assert _verdict(JsonPointerFormat(max_length=size), given) == read
            assert _verdict(JsonPointerFormat(max_length=size + 1), given) == read
            assert _verdict(JsonPointerFormat(min_length=size - 1), given) == read
            assert _verdict(JsonPointerFormat(min_length=size), given) == read
            assert _verdict(JsonPointerFormat(min_length=size + 1), given) == "MIN_LENGTH"
            assert _verdict(JsonPointerFormat(min_length=size, max_length=size), given) == read
    # Of octets that are no UTF-8, each maximal subpart counts one: ``ED A0 80`` is three.
    assert _verdict(JsonPointerFormat(max_length=3), b"/\xed\xa0\x80") == "MAX_LENGTH"
    assert _verdict(JsonPointerFormat(max_length=4), b"/\xed\xa0\x80") == "ENCODING"
    assert _verdict(JsonPointerFormat(max_length=1), b"/\xe2\x82") == "MAX_LENGTH"
    assert _verdict(JsonPointerFormat(max_length=2), b"/\xe2\x82") == "ENCODING"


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
    for form in FORMS:
        with pytest.raises(ValueError, match="is above"):
            _make(form, max_length=_Liar(10**6))
        with pytest.raises(ValueError, match="is below 0"):
            _make(form, min_length=_Liar(-1))
        with pytest.raises(ValueError, match="is above"):
            _make(form, max_length=_Liar(10**6), min_length=_Liar(5))


def test_a_refusal_lacking_a_method_makes_no_format() -> None:
    class Half:
        def syntax(self, *handed: object) -> Exception:
            return ValueError()

    with pytest.raises(TypeError, match=r"^read_refusal has no method length, which a refusal"):
        JsonPointerFormat(read_refusal=Half())  # type: ignore[arg-type]
    with pytest.raises(TypeError, match=r"^write_refusal has no method length, which a refusal"):
        JsonPointerFormat(write_refusal=Half())  # type: ignore[arg-type]

    class NoUnwritable(Half):
        def length(self, *handed: object) -> Exception:
            return ValueError()

    JsonPointerFormat(read_refusal=NoUnwritable())
    with pytest.raises(TypeError, match=r"^write_refusal has no method unwritable, which a"):
        JsonPointerFormat(write_refusal=NoUnwritable())  # type: ignore[arg-type]

    class NotCallable:
        syntax = length = unwritable = 1

    with pytest.raises(TypeError, match=r"^read_refusal has no method syntax"):
        JsonPointerFormat(read_refusal=NotCallable())  # type: ignore[arg-type]
