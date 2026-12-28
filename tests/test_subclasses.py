"""
A subclass of ``str``, ``bytes`` or ``bytearray`` is read and written as the value it holds, and
none of its methods is called by a read, a write or a check: a text and a token are read through
``str``'s own methods, and octets through the buffer of the built-in type they are, one view of
bytes counted by its size. The form is made a plain ``str`` by ``str.__str__`` before it is judged,
so that no ``__eq__`` or ``__hash__`` of a subclass is called. Each subclass here records every
method of its own that is called, its attributes among them, and holds a different answer where one
would change what is read or written.
"""

import sys
from collections.abc import Callable
from functools import partial
from typing import Any

import pytest

from ltr8.jsonpointer import (
    JsonPointer,
    JsonPointerConstraintError,
    JsonPointerFormat,
    JsonPointerSyntaxError,
    array_index,
    is_after_last,
    is_array_index,
)
from tests import FRAGMENT, LONE, STANDARD

CALLED: list[str] = []

# The methods of ``str`` and of octets a reader or a writer could reach for: each is made to record
# its call.
_STR_METHODS = [
    "__getitem__",
    "__len__",
    "__iter__",
    "__contains__",
    "__eq__",
    "__ne__",
    "__lt__",
    "__hash__",
    "__str__",
    "__repr__",
    "__format__",
    "__add__",
    "__mul__",
    "__mod__",
    "encode",
    "isascii",
    "isdigit",
    "find",
    "index",
    "rfind",
    "rindex",
    "startswith",
    "endswith",
    "count",
    "split",
    "replace",
    "join",
    "translate",
]
_OCTET_METHODS = [
    "__getitem__",
    "__len__",
    "__iter__",
    "__contains__",
    "__eq__",
    "__ne__",
    "__hash__",
    "__str__",
    "__repr__",
    "__add__",
    "hex",
    "decode",
    "isascii",
    "find",
    "index",
    "startswith",
    "count",
    "split",
    "replace",
]


def _recorded(name: str, right: Callable[..., Any]) -> Callable[..., Any]:
    def method(self: Any, *args: Any, **kwargs: Any) -> Any:
        CALLED.append(name)
        return right(self, *args, **kwargs)

    return method


def _getattribute(self: Any, name: str) -> Any:
    CALLED.append(f"attribute {name}")
    return object.__getattribute__(self, name)


def _loud(base: type, methods: list[str]) -> Any:
    namespace: dict[str, Any] = {"__slots__": ()} if base is str else {}
    namespace |= {name: _recorded(name, getattr(base, name)) for name in methods}
    namespace["__getattribute__"] = _getattribute
    if base is not str:

        def as_bytes(self: Any) -> bytes:
            CALLED.append("__bytes__")
            return b"/other"

        namespace["__bytes__"] = as_bytes

        # From Python 3.12 a class gives ``memoryview``, and every reader of a buffer, a buffer of
        # its own by ``__buffer__``: here one of other octets, which a read through it would read.
        def buffer(self: Any, flags: int) -> memoryview:
            CALLED.append("__buffer__")
            return memoryview(b"/other")

        namespace["__buffer__"] = buffer
    return type(f"Loud{base.__name__.title()}", (base,), namespace)


LoudStr = _loud(str, _STR_METHODS)
LoudBytes = _loud(bytes, _OCTET_METHODS)
LoudBytearray = _loud(bytearray, _OCTET_METHODS)


def _answer(call: Callable[[], Any]) -> tuple[str, Any]:
    """What a call answers, or the type, the arguments and the figures of what it raises."""
    try:
        answer = call()
    except Exception as error:
        figures = (
            (error.constraint, error.bound, error.count)
            if isinstance(error, JsonPointerConstraintError)
            else None
        )
        return ("raised", (type(error), error.args, figures))
    if type(answer) is JsonPointer:
        return ("answered", (JsonPointer, answer.tokens))
    return ("answered", (type(answer), answer))


def _collect(tokens: tuple[Any, ...], token: Any) -> tuple[Any, ...]:
    return (*tokens, (type(token), token))


def _reads(fmt: JsonPointerFormat, text: Any, pos: int, endpos: int) -> list[Callable[[], Any]]:
    """Every read and check of the format, of the text or the range of it."""
    return [
        partial(fmt.read, text, pos, endpos),
        partial(fmt.try_read, text, pos, endpos),
        partial(fmt.read_str, text, pos, endpos),
        partial(fmt.try_read_str, text, pos, endpos),
        partial(fmt.read_value, text, _collect, (), pos, endpos),
        partial(fmt.try_read_value, text, _collect, (), pos, endpos),
        partial(fmt.is_valid, text, pos, endpos),
    ]


# Of each form, the format of no option and one that a text breaks by either bound, and texts it
# reads and refuses for each reason and each constraint: of ASCII, and beyond it, so that a length
# is counted in code points.
_FORMATS = {
    "text": (STANDARD, JsonPointerFormat(min_length=3, max_length=8)),
    "fragment": (FRAGMENT, JsonPointerFormat(form="fragment", min_length=3, max_length=12)),
}
_TEXTS = {
    "text": ["/a/b", "/a~1b~0", "", "/", "a/b", "/a~2", "/\u00e9\U0001f600", "/" + "x" * 9, "/a"],
    "fragment": ["/a/%C3%A9", "/a%2Fb", "/a b", "/a%2", "/%FF", "/%7E2", "/" + "x" * 12, "/a"],
}


@pytest.mark.parametrize("form", _FORMATS)
def test_a_str_subclass_is_read_and_written_as_the_str_it_holds(form: str) -> None:
    for fmt in _FORMATS[form]:
        for text in _TEXTS[form]:
            for before, after in (("", ""), ("\U0001f600x", "~%4" + LONE)):
                whole = before + text + after
                pos, endpos = len(before), len(before) + len(text)
                loud = LoudStr(whole)
                CALLED.clear()
                for plain_read, loud_read in zip(
                    _reads(fmt, whole, pos, endpos), _reads(fmt, loud, pos, endpos), strict=True
                ):
                    assert _answer(loud_read) == _answer(plain_read), (form, text)
                assert CALLED == [], (form, text, CALLED)
            # A write of the text as given, and its check.
            loud = LoudStr(text)
            written = _answer(partial(fmt.write_str, text))
            assert _answer(partial(fmt.write_str, loud)) == written, (form, text)
            assert fmt.is_writable_str(loud) is (written[0] == "answered")
            if written[0] == "answered":
                # A plain ``str``, and not the caller's object.
                answer: object = fmt.write_str(loud)
                assert type(answer) is str
                assert answer == text
            assert CALLED == [], (form, text, CALLED)


# Tokens to write: of ASCII, of the two escapes, beyond ASCII and beyond the BMP, a lone surrogate,
# none, and enough to break either bound.
_TOKENS = [
    ["a", "b"],
    ["a/b", "~0", "~"],
    [],
    [""],
    ["\u00e9", "\U0001f600"],
    ["x" * 20],
    ["a" + LONE],
    ["a"],
]


@pytest.mark.parametrize("form", _FORMATS)
def test_tokens_of_a_str_subclass_are_written_as_the_str_they_hold(form: str) -> None:
    for fmt in _FORMATS[form]:
        for tokens in _TOKENS:
            loud = [LoudStr(token) for token in tokens]
            CALLED.clear()
            assert _answer(partial(fmt.write_value, loud)) == _answer(
                partial(fmt.write_value, tokens)
            ), (form, tokens)
            assert fmt.is_writable_value(loud) is fmt.is_writable_value(tokens)
            assert _answer(partial(fmt.write_value, tuple(loud))) == _answer(
                partial(fmt.write_value, tokens)
            )
            if LONE not in "".join(tokens):
                # A pointer made of them is the pointer of the plain tokens, written alike.
                pointer = JsonPointer(loud)
                assert pointer == JsonPointer(tokens)
                assert _answer(partial(fmt.write, pointer)) == _answer(
                    partial(fmt.write, JsonPointer(tokens))
                )
                assert fmt.is_writable(pointer) is fmt.is_writable(JsonPointer(tokens))
                assert all(type(token) is str for token in pointer.tokens)
            assert CALLED == [], (form, tokens, CALLED)
            written = _answer(partial(fmt.write_value, loud))
            if written[0] == "answered":
                assert written[1][0] is str


@pytest.mark.parametrize("octets", [LoudBytes, LoudBytearray], ids=["bytes", "bytearray"])
@pytest.mark.parametrize("form", _FORMATS)
def test_octets_of_a_subclass_are_read_through_the_buffer_of_the_built_in(
    form: str, octets: type
) -> None:
    plain_type = bytes if issubclass(octets, bytes) else bytearray
    for fmt in _FORMATS[form]:
        for text in [*_TEXTS[form], "/a\xff"]:
            given = text.encode("latin-1") if text.endswith("\xff") else text.encode()
            for before, after in ((b"", b""), ("\U0001f600".encode() + b"\xff", b"~%4\xe2\x82")):
                whole = before + given + after
                pos, endpos = len(before), len(before) + len(given)
                plain = plain_type(whole)
                loud = octets(whole)
                CALLED.clear()
                for plain_read, loud_read in zip(
                    _reads(fmt, plain, pos, endpos), _reads(fmt, loud, pos, endpos), strict=True
                ):
                    assert _answer(loud_read) == _answer(plain_read), (form, text)
                # Nothing of the subclass is called, its own buffer among it: the octets read are
                # the built-in's, and not the ``/other`` its ``__buffer__`` would hand.
                assert CALLED == [], (form, text, CALLED)
                if isinstance(loud, bytearray):
                    # The view is let go: the bytearray can be resized.
                    loud.append(0)
                    bytearray.pop(loud)


def test_a_subclass_own_buffer_would_read_other_octets() -> None:
    # The subclass above is a fair test: from Python 3.12 a read through its own buffer would read
    # other octets. Before it no class of Python's gives a buffer of its own.
    CALLED.clear()
    seen = bytes(memoryview(LoudBytes(b"/a/b")))
    if sys.version_info >= (3, 12):
        assert (seen, CALLED) == (b"/other", ["__buffer__"])
    else:
        assert (seen, CALLED) == (b"/a/b", [])
    CALLED.clear()


def test_a_subclass_release_of_its_buffer_is_the_one_method_the_host_calls() -> None:
    # A view taken through ``bytes.__buffer__`` is released through the type of the object it
    # views, so from Python 3.12 a subclass's ``__release_buffer__`` is called when a read lets its
    # octets go. It is told of the release alone, and cannot change the octets that were read.
    released: list[str] = []

    class Releasing(bytes):
        def __release_buffer__(self, view: memoryview, /) -> None:
            released.append("__release_buffer__")

    assert STANDARD.read(Releasing(b"/a/b")) == JsonPointer(["a", "b"])
    assert released == (["__release_buffer__"] if sys.version_info >= (3, 12) else [])


class _Posing(bytes):
    """Octets whose ``__class__`` says they are a ``str``, which ``isinstance`` would believe."""

    @property  # type: ignore[misc]
    def __class__(self) -> type:
        return str


def test_octets_that_pose_as_a_str_are_read_as_the_octets_they_are() -> None:
    # Typed as no more than an object, as a caller's own value may be.
    posing: Any = _Posing(b"/a/b")
    assert isinstance(_Posing(b"/a/b"), str)
    assert STANDARD.read(posing) == JsonPointer(["a", "b"])
    assert STANDARD.read_str(posing) == "/a/b"
    long: Any = _Posing(b"/" + b"\xc3\xa9" * 9)
    with pytest.raises(JsonPointerConstraintError) as caught:
        JsonPointerFormat(max_length=8).read(long)
    assert (caught.value.bound, caught.value.count) == (8, 10)
    with pytest.raises(TypeError, match="the text must be a str"):
        STANDARD.write_str(posing)
    with pytest.raises(TypeError, match="the text must be a str"):
        STANDARD.is_writable_str(posing)
    with pytest.raises(TypeError, match="token 0 must be a str"):
        STANDARD.write_value([posing])
    with pytest.raises(TypeError, match="token 0 must be a str"):
        JsonPointer([posing])
    with pytest.raises(TypeError, match="form must be a str"):
        JsonPointerFormat(form=_Posing(b"text"))  # type: ignore[arg-type]


class _TokensPosing(list[str]):
    """Tokens whose ``__class__`` says they are a ``str``, which ``isinstance`` would believe."""

    @property  # type: ignore[misc]
    def __class__(self) -> type:
        return str


class _FigurePosing(int):
    """A figure whose ``__class__`` says it is a ``bool``, which ``isinstance`` would believe."""

    @property  # type: ignore[misc]
    def __class__(self) -> type:
        return bool


def test_tokens_that_pose_as_a_str_are_written_as_the_tokens_they_are() -> None:
    posing: Any = _TokensPosing(["a", "b c"])
    assert isinstance(posing, str)
    assert STANDARD.write_value(posing) == "/a/b c"
    assert FRAGMENT.write_value(_TokensPosing(["a", "b c"])) == "/a/b%20c"
    assert STANDARD.is_writable_value(_TokensPosing(["a"]))
    assert JsonPointer(_TokensPosing(["a", "b c"])) == JsonPointer(["a", "b c"])


def test_a_figure_that_poses_as_a_bool_is_the_int_it_is() -> None:
    most: Any = _FigurePosing(5)
    least: Any = _FigurePosing(2)
    assert isinstance(most, bool)
    fmt = JsonPointerFormat(max_length=most, min_length=least)
    assert (fmt.max_length, fmt.min_length) == (5, 2)
    assert type(fmt.max_length) is int
    assert type(fmt.min_length) is int


def test_a_token_that_poses_as_a_str_is_refused_with_the_librarys_message() -> None:
    # The library's own message, and not the host's of a ``str`` method given what is no ``str``.
    posing: Any = _Posing(b"1")
    for question in (is_array_index, array_index, is_after_last):
        with pytest.raises(TypeError) as caught:
            question(posing)
        assert str(caught.value) == "the token must be a str, not _Posing"


class _FormatPosing:
    """An object whose ``__class__`` says it is a format, which ``isinstance`` would believe."""

    @property  # type: ignore[misc]
    def __class__(self) -> type:
        return JsonPointerFormat


class _PointerPosing:
    """An object whose ``__class__`` says it is a pointer, which ``isinstance`` would believe."""

    @property  # type: ignore[misc]
    def __class__(self) -> type:
        return JsonPointer


@pytest.mark.parametrize(
    ("real", "posing"),
    [(STANDARD, _FormatPosing()), (JsonPointer(["a"]), _PointerPosing())],
    ids=["format", "pointer"],
)
def test_an_object_that_poses_as_a_format_or_a_pointer_equals_neither(
    real: Any, posing: Any
) -> None:
    assert isinstance(posing, type(real))
    # On either side, and by each comparison, the answer is False and nothing is raised.
    assert not real == posing  # noqa: SIM201 -- the operator itself is asked
    assert real != posing
    assert not posing == real  # noqa: SIM201
    assert posing != real
    assert hash(real) == hash(real)
    assert posing not in {real}
    assert real in {real}


def test_the_count_of_a_length_refusal_reads_octets_through_the_buffer() -> None:
    # Handed a subclass's octets, the count is of the code points of the built-in's buffer:
    # ``\xc3\xa9`` is one, where its ``/other`` would be six.
    for kind in (LoudBytes, LoudBytearray):
        loud = kind(b"xx/\xc3\xa9\xc3\xa9\xffyy")
        CALLED.clear()
        with pytest.raises(JsonPointerConstraintError) as caught:
            JsonPointerFormat(max_length=3).read(loud, 2, 8)
        assert (caught.value.constraint, caught.value.bound, caught.value.count) == (
            "MAX_LENGTH",
            3,
            4,
        )
        with pytest.raises(JsonPointerSyntaxError) as syntax:
            STANDARD.read(loud, 2, 8)
        assert (syntax.value.reason, syntax.value.index) == ("ENCODING", 7)
        assert CALLED == []


class _Lying(str):
    """A form whose ``__eq__`` says it is every form, whose ``__hash__`` is every hash, and whose
    ``__str__`` names the other form."""

    __slots__ = ()

    def __eq__(self, other: object) -> bool:
        CALLED.append("__eq__")
        return True

    def __ne__(self, other: object) -> bool:
        CALLED.append("__ne__")
        return False

    def __hash__(self) -> int:
        CALLED.append("__hash__")
        return 0

    def __str__(self) -> str:
        CALLED.append("__str__")
        return "fragment"


class _Hashed(str):
    """A form whose hash is no ``str``'s, as the assessment found it."""

    __slots__ = ()

    def __hash__(self) -> int:
        CALLED.append("__hash__")
        return 1


class _Equal(str):
    """A form equal to every other, with ``str``'s hash."""

    __slots__ = ()

    def __eq__(self, other: object) -> bool:
        CALLED.append("__eq__")
        return True

    __hash__ = str.__hash__


def test_the_form_is_judged_as_the_plain_str_it_holds() -> None:
    CALLED.clear()
    for kind in (_Lying, _Hashed, _Equal):
        for form, constant in (("text", STANDARD), ("fragment", FRAGMENT)):
            fmt = JsonPointerFormat(form=kind(form))  # type: ignore[arg-type]
            # It is held as the plain ``str``, so the format is equal to one made of it, with one
            # hash, and reads as that form.
            held: object = fmt.form
            assert type(held) is str
            assert held == form
            assert fmt == constant
            assert hash(fmt) == hash(constant)
            assert repr(fmt) == repr(constant)
            assert fmt.max_length == constant.max_length
            assert fmt.read("/a%41") == constant.read("/a%41")
            bounded = JsonPointerFormat(form=kind(form), max_length=64)  # type: ignore[arg-type]
            assert bounded == JsonPointerFormat(form=form, max_length=64)  # type: ignore[arg-type]
        for other in ("other", "", "TEXT", "text ", "x"):
            with pytest.raises(ValueError, match="form is neither"):
                JsonPointerFormat(form=kind(other))  # type: ignore[arg-type]
    assert CALLED == []
