"""The format: the reads and the writes of a pointer, in one form and under one set of options."""

import re
import sys
from collections.abc import Callable, Iterable
from functools import partial
from typing import Any, ClassVar, Literal, Protocol, TypeAlias, TypeVar, final

from ltr8.unicode_units import code_point_length

from ._errors import (
    Constraint,
    JsonPointerConstraintError,
    JsonPointerSyntaxError,
    JsonPointerTextError,
    Reason,
    TextReason,
)
from ._pointer import JsonPointer
from ._read import (
    FRAGMENT_MAX,
    FRAGMENT_UPPER,
    POINTER_MAX,
    POINTER_UPPER,
    LengthFault,
    Octets,
    SyntaxFault,
    byte_view,
    clamp,
    fragment_of,
    is_str,
    length_fault,
    octets_of,
    part,
    read,
    read_octets,
)

# A minor version may add a form; a caller that matches every form keeps a default arm.
Form: TypeAlias = Literal["text", "fragment"]

T = TypeVar("T")

_END = sys.maxsize
_SURROGATE = re.compile(r"[\ud800-\udfff]")
_FORMS: tuple[Form, ...] = ("text", "fragment")
_DEFAULTS: dict[Form, tuple[int, int]] = {
    "text": (POINTER_MAX, POINTER_UPPER),
    "fragment": (FRAGMENT_MAX, FRAGMENT_UPPER),
}


def _whole(name: str, given: object, upper: int) -> int | None:
    if given is None:
        return None
    # A bool is an int in Python, and no number of code points. Of the type, as ``is_str`` says.
    kind = type(given)
    if not issubclass(kind, int) or issubclass(kind, bool):
        raise TypeError(f"{name} must be an int, not {kind.__name__}")
    # A plain int, made before it is compared: an ``int`` subclass may compare as it likes, and an
    # ``IntEnum`` would otherwise be shown and pickled as itself.
    whole = int.__index__(given)  # type: ignore[arg-type]
    if whole < 0:
        raise ValueError(f"{name} is below 0")
    if whole > upper:
        raise ValueError(f"{name} is above {upper}, the upper bound")
    return whole


def _refusal(name: str, given: object, methods: tuple[str, ...]) -> None:
    for method in methods:
        if not callable(getattr(given, method, None)):
            raise TypeError(f"{name} has no method {method}, which a refusal answers")


def _spelt(tokens: Iterable[object]) -> str | None:
    """The text of the tokens, or None where one holds a lone surrogate, which no form spells."""
    # Of the type, as ``is_str`` says, for the tokens and for each token.
    if issubclass(type(tokens), str | bytes | bytearray | memoryview):
        raise TypeError(
            f"tokens must be an iterable of str, and a {type(tokens).__name__} is not read as one"
        )
    written = []
    for position, token in enumerate(tokens):
        if not is_str(token):
            raise TypeError(f"token {position} must be a str, not {type(token).__name__}")
        # By ``str``'s own methods, which a subclass cannot override. ``~`` is escaped first.
        written.append("/" + str.replace(str.replace(token, "~", "~0"), "/", "~1"))
    text = "".join(written)
    return None if _SURROGATE.search(text) is not None else text


def _tokens(text: str) -> list[str]:
    # ``~1`` is read before ``~0``, so that ``~01`` is the token ``~1`` and not ``/``.
    return [token.replace("~1", "/").replace("~0", "~") for token in text[1:].split("/")]


@final
class JsonPointerFormat:
    """
    Reads a JSON Pointer from its text and writes it back, in one form and under one set of
    options. It is immutable, holds nothing of a read, and may be shared between threads as freely
    as the refusals it is made with; the library's may.

    The form is the pointer's own text, RFC 6901 section 3, ``'text'``, or its URI fragment
    identifier without the ``#``, section 6, ``'fragment'``: one value, written two ways. Every
    text is held to a length in code points, judged before anything else of it, as it is written:
    ``~0`` is two and a fragment's ``%C3%A9`` six, a lone surrogate one. Of octets it is the code
    points they decode to, each maximal subpart of a sequence that is no UTF-8 one.

    ========== ========================= ======================
    Form       ``max_length`` by default The greatest it can be
    ========== ========================= ======================
    text       1,024                     8,192
    fragment   8,192                     65,536
    ========== ========================= ======================

    A read takes a ``str``, or octets (``bytes``, ``bytearray``, ``memoryview``), UTF-8 for the
    text form and ASCII for the fragment, and ``pos`` and ``endpos``, as ``re.Pattern.match``
    takes them, to read a part of a larger one: below 0 is 0, past the end is the end. An index
    counts code points of a ``str`` and octets of octets, from the start of what was given. A
    refused read raises what the format's ``read_refusal`` answers. A read whose name begins
    ``try_`` answers None in place of refusing, and ``is_valid`` a ``bool``; neither calls a
    refusal or makes an exception.

    A write answers the text that a read of this format reads back to an equal pointer: in the
    text form the one text a pointer has, and in the fragment form its UTF-8 with the fewest
    escapes, in upper case. It refuses where that read would refuse the text, which for a pointer
    is only for its length, and a write of tokens where one holds a lone surrogate. A refused
    write raises what the format's ``write_refusal`` answers. ``write_str`` answers a text as it
    is given, where ``read_str`` reads it.

    So a pointer this format reads is one it writes, for every option but a bound on the text's
    length: a fragment ``/%61`` is read under a ``min_length`` of 4, and its pointer is written
    ``/a``, which that format refuses. ``read_str`` and ``write_str`` go both ways always.

    Args:
        form: ``'text'`` or ``'fragment'``: ``'text'`` where it is not given.
        max_length: The most code points of a text, from 0 to the form's greatest: the form's
            default where it is not given. At 0 the format takes the empty text alone.
        min_length: The fewest, from 0 to the ``max_length`` in force: 0 where it is not given.
        read_refusal: What a refused read raises: ``DEFAULT_READ_REFUSAL`` where it is not given.
        write_refusal: What a refused write raises: ``DEFAULT_WRITE_REFUSAL`` where it is not
            given.

    Raises:
        TypeError: if an option is of a wrong type, a ``bool`` for a length among them, or a
            refusal lacks a method it must have.
        ValueError: if a form is none of the two, or the lengths admit nothing.
    """

    class ReadRefusal(Protocol):
        """
        What a read of a ``JsonPointerFormat`` raises in place of a value for a text it refuses:
        each method answers the exception, and the format raises it. It is called only where a
        read refuses, never by a quiet read or ``is_valid``, and by position. Each method is handed
        the very object the read was given, the same reference, a ``str`` or the caller's octets,
        and the range read, then the format that refused, whose options it may read back, then
        why. Nothing handed is to be kept past the call.
        """

        def syntax(  # noqa: PLR0913, PLR0917 -- what was read, the format, and why
            self,
            text: str | Octets,
            pos: int,
            endpos: int,
            fmt: "JsonPointerFormat",
            reason: Reason,
            index: int,
            /,
        ) -> Exception:
            """The exception for a range that is no pointer in the format's form: the reason and
            its index into ``text``, not into the range."""
            ...

        def length(  # noqa: PLR0913, PLR0917 -- what was read, the format, and why
            self,
            text: str | Octets,
            pos: int,
            endpos: int,
            fmt: "JsonPointerFormat",
            constraint: Constraint,
            count: int,
            bound: int,
            /,
        ) -> Exception:
            """The exception for a range of a length the format refuses, judged before anything
            else of it: the bound broken, the range's code points, counted only for the refusal,
            and the bound in force."""
            ...

    class WriteRefusal(Protocol):
        """
        What a write of a ``JsonPointerFormat`` raises in place of a text it refuses: each method
        answers the exception, and the format raises it, called by position and only where a
        write refuses. Each is handed the format that refused, then why. ``syntax`` is reached by
        ``write_str`` alone and is handed the caller's own text; ``length`` by every write, and is
        handed no text, only the count and the bound; ``unwritable`` by ``write_value`` alone, and
        is handed nothing of the value.
        """

        def syntax(
            self, text: str, fmt: "JsonPointerFormat", reason: Reason, index: int, /
        ) -> Exception:
            """The exception for a text to write as given that the format's read refuses."""
            ...

        def length(
            self, fmt: "JsonPointerFormat", constraint: Constraint, count: int, bound: int, /
        ) -> Exception:
            """The exception for a write whose text is of a length the format refuses: the code
            points the text would be of, and the bound in force."""
            ...

        def unwritable(self, fmt: "JsonPointerFormat", reason: TextReason, /) -> Exception:
            """The exception for tokens that no form spells: a token with a lone surrogate."""
            ...

    STANDARD: ClassVar["JsonPointerFormat"]
    """The text form, and no other option: RFC 6901's reading, and the library's refusals."""
    FRAGMENT: ClassVar["JsonPointerFormat"]
    """The fragment form, and no other option."""
    DEFAULT_READ_REFUSAL: ClassVar[ReadRefusal]
    """The library's refusal of a read: a ``JsonPointerSyntaxError`` or a
    ``JsonPointerConstraintError``, holding nothing of the text."""
    DEFAULT_WRITE_REFUSAL: ClassVar[WriteRefusal]
    """The library's refusal of a write: a ``JsonPointerSyntaxError``, a
    ``JsonPointerConstraintError`` or a ``JsonPointerTextError``, holding nothing of the value."""

    __slots__ = ("_form", "_fragment", "_least", "_most", "_read_refusal", "_write_refusal")

    _form: Form
    _fragment: bool
    _least: int
    _most: int
    _read_refusal: ReadRefusal
    _write_refusal: WriteRefusal

    def __init__(
        self,
        *,
        form: Form = "text",
        max_length: int | None = None,
        min_length: int | None = None,
        read_refusal: ReadRefusal | None = None,
        write_refusal: WriteRefusal | None = None,
    ) -> None:
        if not is_str(form):
            raise TypeError(f"form must be a str, not {type(form).__name__}")
        # A plain ``str``, made before it is judged: by ``str``'s own equality and hash, so that no
        # ``__eq__`` or ``__hash__`` of a subclass is called.
        named = str.__str__(form)
        if named not in _FORMS:
            raise ValueError("form is neither 'text' nor 'fragment'")
        default, upper = _DEFAULTS[named]
        most = _whole("max_length", max_length, upper)
        least = _whole("min_length", min_length, upper)
        most = default if most is None else most
        least = 0 if least is None else least
        if least > most:
            raise ValueError("min_length is above max_length, set or by default")
        reading = _READ if read_refusal is None else read_refusal
        writing = _WRITE if write_refusal is None else write_refusal
        _refusal("read_refusal", reading, ("syntax", "length"))
        _refusal("write_refusal", writing, ("syntax", "length", "unwritable"))
        setting = object.__setattr__
        setting(self, "_form", named)
        setting(self, "_fragment", named == "fragment")
        setting(self, "_least", least)
        setting(self, "_most", most)
        setting(self, "_read_refusal", reading)
        setting(self, "_write_refusal", writing)

    @property
    def form(self) -> Form:
        """The form read and written, ``'text'`` or ``'fragment'``."""
        return self._form

    @property
    def max_length(self) -> int:
        """The most code points of a text in force: what was given, or the form's default."""
        return self._most

    @property
    def min_length(self) -> int:
        """The fewest code points of a text in force: what was given, or 0."""
        return self._least

    # The reads.

    def read(self, text: str | Octets, /, pos: int = 0, endpos: int = _END) -> JsonPointer:
        """
        The pointer that the text, or the range of it, is in the format's form.

        Raises:
            Exception: what the format's ``read_refusal`` answers, by default a
                ``JsonPointerSyntaxError`` or a ``JsonPointerConstraintError``.
            TypeError: if the text is neither a ``str`` nor octets, or an index is no ``int``.
        """
        found, start, end = self._judge(text, pos, endpos)
        if not isinstance(found, str):
            raise self._refused(text, start, end, found)
        return JsonPointer._of(found)

    def try_read(
        self, text: str | Octets, /, pos: int = 0, endpos: int = _END
    ) -> JsonPointer | None:
        """As ``read``, with None in place of a refusal. A wrong type raises."""
        found = self._judge(text, pos, endpos)[0]
        return None if not isinstance(found, str) else JsonPointer._of(found)

    def read_str(self, text: str | Octets, /, pos: int = 0, endpos: int = _END) -> str:
        """
        The text, or the range of it, as it was given, judged as ``read`` judges it:
        a plain ``str``, the text itself where it is one and is all of it, and of octets what they
        decode to.

        Raises:
            Exception: what the format's ``read_refusal`` answers.
            TypeError: if the text is neither a ``str`` nor octets, or an index is no ``int``.
        """
        found, start, end = self._judge(text, pos, endpos)
        if not isinstance(found, str):
            raise self._refused(text, start, end, found)
        return self._as_given(text, start, end)

    def try_read_str(self, text: str | Octets, /, pos: int = 0, endpos: int = _END) -> str | None:
        """As ``read_str``, with None in place of a refusal. A wrong type raises."""
        found, start, end = self._judge(text, pos, endpos)
        return None if not isinstance(found, str) else self._as_given(text, start, end)

    def read_value(
        self,
        text: str | Octets,
        fold: Callable[[T, str], T],
        start: T,
        /,
        pos: int = 0,
        endpos: int = _END,
    ) -> T:
        """
        What ``fold`` makes of the pointer's tokens, as ``functools.reduce(fold, tokens, start)``
        makes it: called once for each token, decoded, in order, with the value of the tokens
        before it, from ``start``, the value of the empty pointer. The whole text is judged before
        ``fold`` is first called, so a refused text calls it never. The empty pointer answers
        ``start``.

        Raises:
            Exception: what the format's ``read_refusal`` answers.
            TypeError: if the last value is None, which no read answers, the text is neither a
                ``str`` nor octets, or an index is no ``int``.
        """
        found, first, end = self._judge(text, pos, endpos)
        if not isinstance(found, str):
            raise self._refused(text, first, end, found)
        return _folded(found, fold, start)

    def try_read_value(
        self,
        text: str | Octets,
        fold: Callable[[T, str], T],
        start: T,
        /,
        pos: int = 0,
        endpos: int = _END,
    ) -> T | None:
        """As ``read_value``, with None in place of a refusal. A last value of None raises."""
        found = self._judge(text, pos, endpos)[0]
        return None if not isinstance(found, str) else _folded(found, fold, start)

    def is_valid(self, text: str | Octets, /, pos: int = 0, endpos: int = _END) -> bool:
        """Whether a read of the text, or the range of it, would answer, and not refuse it."""
        return isinstance(self._judge(text, pos, endpos)[0], str)

    # The writes.

    def write(self, pointer: JsonPointer, /) -> str:
        """
        The text of the pointer in the format's form, which a read of this format reads back to an
        equal pointer.

        Raises:
            Exception: what the format's ``write_refusal`` answers, by default a
                ``JsonPointerConstraintError``, where the text is of a length the format refuses.
            TypeError: if ``pointer`` is no ``JsonPointer``.
        """
        written = self._written(pointer)
        fault = length_fault(str.__len__(written), self._least, self._most)
        if fault is not None:
            raise self._write_refusal.length(
                self, fault.constraint, str.__len__(written), fault.bound
            )
        return written

    def is_writable(self, pointer: JsonPointer, /) -> bool:
        """Whether ``write`` writes the pointer, and does not refuse it."""
        written = self._written(pointer)
        return length_fault(str.__len__(written), self._least, self._most) is None

    def write_value(self, tokens: Iterable[str], /) -> str:
        """
        The text of the pointer of the tokens, in order, as ``write`` writes a
        pointer's: the tokens that ``read_value`` hands its fold, decoded, so that a caller's own
        type is written as it is read. The tokens are read once.

        Raises:
            Exception: what the format's ``write_refusal`` answers: its ``unwritable``, by default
                a ``JsonPointerTextError`` of ``'LONE_SURROGATE'``, where a token holds a lone
                surrogate, judged before the length; and its ``length``.
            TypeError: if ``tokens`` is a ``str`` or octets, or a token is no ``str``.
        """
        spelt = _spelt(tokens)
        if spelt is None:
            raise self._write_refusal.unwritable(self, "LONE_SURROGATE")
        written = fragment_of(spelt) if self._fragment else spelt
        fault = length_fault(str.__len__(written), self._least, self._most)
        if fault is not None:
            raise self._write_refusal.length(
                self, fault.constraint, str.__len__(written), fault.bound
            )
        return written

    def is_writable_value(self, tokens: Iterable[str], /) -> bool:
        """
        Whether ``write_value`` writes the tokens: false too where a token holds a lone surrogate.
        A wrong type raises.
        """
        spelt = _spelt(tokens)
        if spelt is None:
            return False
        written = fragment_of(spelt) if self._fragment else spelt
        return length_fault(str.__len__(written), self._least, self._most) is None

    def write_str(self, text: str, /) -> str:
        """
        The text as it is given, a plain ``str``, where ``read_str`` reads it.

        Raises:
            Exception: what the format's ``write_refusal`` answers where the read would refuse
                the text: its ``syntax``, handed the text, the reason and the index, or its
                ``length``, handed the constraint, the count and the bound and no text.
            TypeError: if the text is no ``str``.
        """
        if not is_str(text):
            raise TypeError(f"the text must be a str, not {type(text).__name__}")
        size = str.__len__(text)
        found = read(text, self._fragment, self._least, self._most, 0, size)
        if isinstance(found, SyntaxFault):
            raise self._write_refusal.syntax(text, self, found.reason, found.at)
        if isinstance(found, LengthFault):
            raise self._write_refusal.length(self, found.constraint, size, found.bound)
        return part(text, 0, size)

    def is_writable_str(self, text: str, /) -> bool:
        """Whether ``write_str`` writes the text: what ``is_valid`` answers of a ``str``."""
        if not is_str(text):
            raise TypeError(f"the text must be a str, not {type(text).__name__}")
        return self.is_valid(text)

    # What the reads and the writes share.

    def _judge(
        self, text: str | Octets, pos: int, endpos: int
    ) -> tuple[str | SyntaxFault | LengthFault, int, int]:
        if is_str(text):
            start, end = clamp(str.__len__(text), pos, endpos)
            return read(text, self._fragment, self._least, self._most, start, end), start, end
        view = byte_view(octets_of(text))
        try:
            start, end = clamp(view.nbytes, pos, endpos)
            found = read_octets(view, self._fragment, self._least, self._most, start, end)
        finally:
            view.release()
        return found, start, end

    def _refused(
        self, text: str | Octets, start: int, end: int, fault: SyntaxFault | LengthFault
    ) -> Exception:
        if isinstance(fault, SyntaxFault):
            return self._read_refusal.syntax(text, start, end, self, fault.reason, fault.at)
        return self._read_refusal.length(
            text, start, end, self, fault.constraint, _count(text, start, end), fault.bound
        )

    def _as_given(self, text: str | Octets, start: int, end: int) -> str:
        if is_str(text):
            return part(text, start, end)
        view = byte_view(octets_of(text))
        try:
            return str(view[start:end], "ascii" if self._fragment else "utf-8")
        finally:
            view.release()

    def _written(self, pointer: JsonPointer) -> str:
        if type(pointer) is not JsonPointer:
            raise TypeError(f"the pointer must be a JsonPointer, not {type(pointer).__name__}")
        return pointer.fragment() if self._fragment else str(pointer)

    def _given(self) -> dict[str, Any]:
        default = _DEFAULTS[self._form][0]
        given: dict[str, Any] = {}
        if self._form != "text":
            given["form"] = self._form
        if self._most != default:
            given["max_length"] = self._most
        if self._least != 0:
            given["min_length"] = self._least
        if self._read_refusal is not _READ:
            given["read_refusal"] = self._read_refusal
        if self._write_refusal is not _WRITE:
            given["write_refusal"] = self._write_refusal
        return given

    def __eq__(self, other: object) -> bool:
        # Of the type, which is final: ``isinstance`` asks an object's ``__class__``, which it may
        # answer itself, and such an object has no ``_key``.
        if type(other) is not JsonPointerFormat:
            return NotImplemented
        return self._key() == other._key()

    def __hash__(self) -> int:
        return hash((JsonPointerFormat, *self._key()))

    def _key(self) -> tuple[object, ...]:
        return (self._form, self._least, self._most, self._read_refusal, self._write_refusal)

    def __repr__(self) -> str:
        options = ", ".join(f"{name}={value!r}" for name, value in self._given().items())
        return f"JsonPointerFormat({options})"

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError("a JsonPointerFormat does not change")

    def __delattr__(self, name: str) -> None:
        raise AttributeError("a JsonPointerFormat does not change")

    def __reduce__(self) -> tuple[Any, ...]:
        return partial(JsonPointerFormat, **self._given()), ()


def _count(text: str | Octets, start: int, end: int) -> int:
    """
    The code points of the range, for a refusal alone: of a ``str`` the range's length, and of
    octets the code points they decode to, read through the buffer of the built-in type they are.
    """
    if is_str(text):
        return end - start
    view = byte_view(octets_of(text))
    try:
        return code_point_length(view, start, end)
    finally:
        view.release()


def _folded(text: str, fold: Callable[[T, str], T], start: T) -> T:
    value = start
    if text:
        for token in _tokens(text):
            value = fold(value, token)
    if value is None:
        raise TypeError("the fold's last value is None, which no read answers")
    return value


class _LibraryReadRefusal:
    """The library's refusal of a read, which holds nothing of what it is handed."""

    __slots__ = ()

    def syntax(  # noqa: PLR0913, PLR0917 -- as the protocol takes them
        self,
        text: str | Octets,
        pos: int,
        endpos: int,
        fmt: JsonPointerFormat,
        reason: Reason,
        index: int,
        /,
    ) -> Exception:
        return syntax_error(reason, index)

    def length(  # noqa: PLR0913, PLR0917 -- as the protocol takes them
        self,
        text: str | Octets,
        pos: int,
        endpos: int,
        fmt: JsonPointerFormat,
        constraint: Constraint,
        count: int,
        bound: int,
        /,
    ) -> Exception:
        return constraint_error(constraint, count, bound)

    def __repr__(self) -> str:
        return "JsonPointerFormat.DEFAULT_READ_REFUSAL"

    def __reduce__(self) -> tuple[Any, ...]:
        return getattr, (JsonPointerFormat, "DEFAULT_READ_REFUSAL")


class _LibraryWriteRefusal:
    """The library's refusal of a write, which holds nothing of what it is handed."""

    __slots__ = ()

    def syntax(self, text: str, fmt: JsonPointerFormat, reason: Reason, index: int, /) -> Exception:
        return syntax_error(reason, index)

    def length(
        self, fmt: JsonPointerFormat, constraint: Constraint, count: int, bound: int, /
    ) -> Exception:
        return constraint_error(constraint, count, bound)

    def unwritable(self, fmt: JsonPointerFormat, reason: TextReason, /) -> Exception:
        return JsonPointerTextError(
            "a token holds a lone surrogate, which no UTF-8 encodes", reason
        )

    def __repr__(self) -> str:
        return "JsonPointerFormat.DEFAULT_WRITE_REFUSAL"

    def __reduce__(self) -> tuple[Any, ...]:
        return getattr, (JsonPointerFormat, "DEFAULT_WRITE_REFUSAL")


def syntax_error(reason: Reason, at: int) -> JsonPointerSyntaxError:
    return JsonPointerSyntaxError(_MESSAGES[reason].format(at), reason, at)


_MESSAGES: dict[Reason, str] = {
    "CHARACTER": "the character at index {0} is not one that a fragment admits",
    "PERCENT": "the '%' at index {0} is not followed by two hexadecimal digits",
    "ENCODING": "the text is no UTF-8 at index {0}, a lone surrogate or an octet that is none",
    "START": "the text is not empty and its first character, at index {0}, is not '/'",
    "ESCAPE": "the '~' at index {0} is not followed by '0' or '1'",
}


def constraint_error(name: Constraint, count: int, bound: int) -> JsonPointerConstraintError:
    if name == "MIN_LENGTH":
        message = f"the text is of fewer code points than min_length {bound}"
    else:
        message = f"the text is of more code points than max_length {bound}"
    return JsonPointerConstraintError(message, name, bound, count)


_READ = _LibraryReadRefusal()
_WRITE = _LibraryWriteRefusal()
JsonPointerFormat.DEFAULT_READ_REFUSAL = _READ
JsonPointerFormat.DEFAULT_WRITE_REFUSAL = _WRITE
JsonPointerFormat.STANDARD = JsonPointerFormat()
JsonPointerFormat.FRAGMENT = JsonPointerFormat(form="fragment")
