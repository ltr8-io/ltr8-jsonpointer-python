"""
The read of a pointer's text and of a fragment, of a ``str`` or of octets: the range, the length,
the layers of the text, and the octets of a fragment. Nothing here raises a refusal or makes a
``JsonPointer``: a read answers the text of the pointer, or the ``Fault`` that refuses it, so that
a quiet read and a check make no exception.
"""

import binascii
import re
from collections.abc import Callable
from operator import index
from typing import NamedTuple, TypeAlias, TypeGuard, cast

from ltr8.unicode_units import (
    is_longer_than_code_points,
    is_shorter_than_code_points,
    lone_surrogate_index,
    utf8_refusal,
)

from ._errors import Constraint, Reason

Octets: TypeAlias = bytes | bytearray | memoryview

POINTER_MAX = 1024
POINTER_UPPER = 8 * POINTER_MAX
FRAGMENT_MAX = 8192
FRAGMENT_UPPER = 8 * FRAGMENT_MAX

# A ``~`` that no ``0`` or ``1`` follows, the end of the text included.
_BAD_ESCAPE = re.compile(r"~(?![01])")
_BAD_ESCAPE_OCTETS = re.compile(rb"~(?![01])")
# RFC 3986 section 3.5: pchar, "/" and "?", with each character written as an ASCII range. The run
# is possessive, so that no way back is kept for a character taken. The two digits of an escape are
# written out and not as ``{2}``: in a fault of CPython 3.11.0 to 3.11.4, a possessive group whose
# body fails part-way does not go back, and ``%//`` is read to its end. ``tests/test_host.py`` holds
# the pattern to a plain one over short texts.
_FRAGMENT = re.compile(r"(?:[A-Za-z0-9\-._~!$&'()*+,;=:@/?]++|%[0-9A-Fa-f][0-9A-Fa-f])*+")
_FRAGMENT_OCTETS = re.compile(rb"(?:[A-Za-z0-9\-._~!$&'()*+,;=:@/?]++|%[0-9A-Fa-f][0-9A-Fa-f])*+")
_UNSAFE = re.compile(rb"[^A-Za-z0-9\-._~!$&'()*+,;=:@/?]")


class SyntaxFault(NamedTuple):
    """Why a text is refused for its syntax: the reason, and its index into the whole text."""

    reason: Reason
    at: int


class LengthFault(NamedTuple):
    """Why a text is refused for its length: the bound broken, and the bound in force."""

    constraint: Constraint
    bound: int


Fault: TypeAlias = SyntaxFault | LengthFault


def text_span(text: str, pos: int, endpos: int) -> tuple[int, int]:
    """
    The range of ``text`` that ``pos`` and ``endpos`` give, each held to the text as ``re`` holds
    it. Where ``endpos`` is before ``pos`` the range is empty, at ``pos``.
    """
    # By ``str``'s own method, which a subclass cannot override.
    return clamp(str.__len__(text), pos, endpos)


def clamp(size: int, pos: int, endpos: int) -> tuple[int, int]:
    start = min(max(index(pos), 0), size)
    return start, max(min(index(endpos), size), start)


# What ``memoryview`` asks of a buffer, ``inspect.BufferFlags.FULL_RO``: its format, its shape and
# its strides, read only.
_FULL_RO = 0x11C
# The buffers of the built-in types, from Python 3.12, where a class may give one of its own by
# ``__buffer__``, which ``memoryview`` and every reader of a buffer would then call. Before it no
# class of Python's can, and ``memoryview`` reads the built-in's.
_BYTES_BUFFER: Callable[[bytes, int], memoryview] | None = getattr(bytes, "__buffer__", None)
_BYTEARRAY_BUFFER: Callable[[bytearray, int], memoryview] | None = getattr(
    bytearray, "__buffer__", None
)


def is_str(text: object) -> TypeGuard[str]:
    """
    Whether ``text`` is a ``str``, of a subclass or not, by its type: ``isinstance`` asks an
    object's ``__class__`` where its type fails, which a subclass of octets may answer itself.
    """
    return issubclass(type(text), str)


def _buffer(octets: Octets) -> memoryview:
    """
    A view of the octets, taken by the buffer of the built-in type they are and never through a
    subclass's methods. A ``memoryview`` has no subclass.
    """
    kind = type(octets)
    if kind is bytes or kind is bytearray or kind is memoryview or _BYTES_BUFFER is None:
        return memoryview(octets)
    if issubclass(kind, bytes):
        return _BYTES_BUFFER(octets, _FULL_RO)  # type: ignore[arg-type]
    if _BYTEARRAY_BUFFER is None:
        raise AssertionError("bytearray has a buffer where bytes has one")
    return _BYTEARRAY_BUFFER(octets, _FULL_RO)  # type: ignore[arg-type]


def byte_view(octets: Octets) -> memoryview:
    """
    The octets as one view of bytes, which the caller releases, so that a ``bytearray`` can be
    resized after a read, a refused one among them. Made with no ``with``, so that a quiet read
    raises nothing, not even a generator's end. The octets are taken through the buffer of
    ``bytes`` or ``bytearray`` itself: from Python 3.12 a class may give ``memoryview`` a buffer of
    its own by ``__buffer__``, which would read other octets.
    """
    whole = _buffer(octets)
    if not whole.c_contiguous:
        whole.release()
        raise TypeError("the octets must be one run of bytes")
    if whole.format == "B" and whole.ndim == 1:
        return whole
    if whole.itemsize != 1:
        whole.release()
        raise TypeError("the octets must be a run of bytes, not of wider items")
    view = whole.cast("B")
    whole.release()
    return view


def octets_of(text: object) -> Octets:
    """
    The text as octets, or a ``TypeError`` where ``text``, which is no ``str``, is no octets either:
    by its type, as ``is_str`` says.
    """
    if not issubclass(type(text), bytes | bytearray | memoryview):
        raise TypeError(
            f"the text must be a str, bytes, a bytearray or a memoryview, not {type(text).__name__}"
        )
    return cast(Octets, text)


def read(  # noqa: PLR0913, PLR0917 -- the form, the bounds and the range of one read
    text: str, fragment: bool, least: int, most: int, start: int, end: int
) -> str | Fault:
    """The pointer's text that the range of ``text`` is, or the fault that refuses it."""
    # A ``str`` is its code points, and the range is their count. The least is judged first, and
    # before any character of the text is looked at.
    if end - start < least:
        return LengthFault("MIN_LENGTH", least)
    if end - start > most:
        return LengthFault("MAX_LENGTH", most)
    if fragment:
        return _read_fragment(text, start, end)
    fault = _judge_pointer(text, start, end)
    return fault if fault is not None else part(text, start, end)


def read_octets(  # noqa: PLR0911, PLR0913, PLR0917 -- the form, the bounds and the range
    view: memoryview, fragment: bool, least: int, most: int, start: int, end: int
) -> str | Fault:
    """
    The pointer's text that the octets of the range are, UTF-8 for a pointer and ASCII for a
    fragment, or the fault. The length is the code points the octets decode to, each maximal
    subpart one, and is read no further than the bound needs.
    """
    if least > 0 and is_shorter_than_code_points(view, least, start, end):
        return LengthFault("MIN_LENGTH", least)
    if is_longer_than_code_points(view, most, start, end):
        return LengthFault("MAX_LENGTH", most)
    if fragment:
        grammar = _FRAGMENT_OCTETS.match(view, start, end)
        if grammar is None:
            raise AssertionError("a run that may be empty did not match")
        stop = grammar.end()
        if stop != end:
            return SyntaxFault("PERCENT" if view[stop] == 0x25 else "CHARACTER", stop)
        # The range is ASCII, a character an octet, so its indexes are the octets'.
        piece = str(view[start:end], "ascii")
        found = _read_fragment(piece, 0, end - start)
        if isinstance(found, SyntaxFault):
            return SyntaxFault(found.reason, start + found.at)
        return found
    refusal = utf8_refusal(view, start, end)
    if refusal is not None:
        return SyntaxFault("ENCODING", refusal.index)
    if start < end and view[start] != 0x2F:
        return SyntaxFault("START", start)
    bad = _BAD_ESCAPE_OCTETS.search(view, start, end)
    if bad is not None:
        return SyntaxFault("ESCAPE", bad.start())
    # Judged as UTF-8 already: the host's decoder, which agrees with Table 3-7, raises nothing.
    return str(view[start:end], "utf-8")


def length_fault(count: int, least: int, most: int) -> LengthFault | None:
    """The fault of a written text of ``count`` code points, or None."""
    if count < least:
        return LengthFault("MIN_LENGTH", least)
    if count > most:
        return LengthFault("MAX_LENGTH", most)
    return None


def _read_fragment(text: str, start: int, end: int) -> str | Fault:
    grammar = _FRAGMENT.match(text, start, end)
    if grammar is None:
        raise AssertionError("a run that may be empty did not match")
    stop = grammar.end()
    if stop != end:
        character = str.__getitem__(text, stop)
        return SyntaxFault("PERCENT" if character == "%" else "CHARACTER", stop)
    if str.find(text, "%", start, end) < 0:
        # ASCII with no escape: the pointer's text is the fragment's.
        fault = _judge_pointer(text, start, end)
        return fault if fault is not None else part(text, start, end)
    fragment = part(text, start, end)
    octets = _unescape(fragment)
    refusal = utf8_refusal(octets)
    if refusal is not None:
        return SyntaxFault("ENCODING", start + _written_at(fragment, refusal.index))
    if octets and octets[0] != 0x2F:
        return SyntaxFault("START", start)
    bad = _BAD_ESCAPE_OCTETS.search(octets)
    if bad is not None:
        return SyntaxFault("ESCAPE", start + _written_at(fragment, bad.start()))
    # Judged as UTF-8 already: the host's decoder, which agrees with Table 3-7, raises nothing.
    return octets.decode("utf-8")


def fragment_of(text: str) -> str:
    """The fragment that writes the pointer's text: UTF-8, with the fewest encodings."""
    octets = text.encode("utf-8")
    return _UNSAFE.sub(_encoded, octets).decode("ascii")


def _encoded(match: re.Match[bytes]) -> bytes:
    return b"%%%02X" % match[0][0]


def part(text: str, start: int, end: int) -> str:
    """The range as a plain ``str``: the text itself where it is one and is all of it."""
    if start == 0 and end == str.__len__(text) and type(text) is str:
        return text
    return str.__getitem__(text, slice(start, end))


def _judge_pointer(text: str, start: int, end: int) -> SyntaxFault | None:
    # A text of ASCII alone, which ``str.isascii`` says at once, holds no surrogate to look for.
    if not str.isascii(text):
        lone = lone_surrogate_index(text, start, end)
        if lone is not None:
            return SyntaxFault("ENCODING", lone)
    if start < end and not str.startswith(text, "/", start, end):
        return SyntaxFault("START", start)
    bad = _BAD_ESCAPE.search(text, start, end)
    if bad is not None:
        return SyntaxFault("ESCAPE", bad.start())
    return None


def _unescape(fragment: str) -> bytes:
    """
    The octets a fragment stands for. Its grammar has been judged: it is ASCII, and each ``%`` is
    followed by two hexadecimal digits. ``binascii.a2b_qp`` reads ``=`` and two digits in C, and
    holds no piece of the text a ``str.split`` would. A ``=`` that the fragment holds is escaped
    first, and a ``%`` is written ``=``. The grammar admits no line end or space, which
    quoted-printable would read otherwise, and ``_`` is itself in it, as it is outside a header.
    """
    escaped = fragment.encode("ascii")
    if b"=" in escaped:
        escaped = escaped.replace(b"=", b"=3D")
    return binascii.a2b_qp(escaped.replace(b"%", b"="))


def _written_at(fragment: str, octet: int) -> int:
    """
    The index in the fragment of the character that begins the octet at an octet index. The octets
    before it are ``octet`` of them, each one character or a ``%`` and two digits, so the index is
    ``octet`` plus two for each escape among them. That number of escapes is the least ``count``
    for which the first ``octet + 2 * count`` characters hold no more than ``count`` of ``%``:
    fewer escapes leave the window short of the octet, and more only widen it. It is found by
    halving, each step a count that runs in C, and no step of Python for each escape.
    """
    low = 0
    high = min(octet, fragment.count("%"))
    while low < high:
        middle = (low + high) // 2
        if fragment.count("%", 0, octet + 2 * middle) <= middle:
            high = middle
        else:
            low = middle + 1
    return octet + 2 * low
