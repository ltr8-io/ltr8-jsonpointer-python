"""
The read of a pointer's text and of a fragment: the range, the length, the layers of the text, and
the refusal. Nothing here makes a ``JsonPointer``: each read answers the text of the pointer.
"""

import binascii
import re
import sys
from operator import index
from typing import NamedTuple

from ._errors import Constraint, JsonPointerConstraintError, JsonPointerSyntaxError, Reason
from ._length import is_longer_than, is_shorter_than

POINTER_MAX = 1024
POINTER_UPPER = 8 * POINTER_MAX
FRAGMENT_MAX = 8192
FRAGMENT_UPPER = 8 * FRAGMENT_MAX

# A lone surrogate, which a ``str`` can hold and no UTF-8 encodes.
_SURROGATE = re.compile(r"[\ud800-\udfff]")
# A ``~`` that no ``0`` or ``1`` follows, the end of the text included.
_BAD_ESCAPE = re.compile(r"~(?![01])")
_BAD_ESCAPE_OCTETS = re.compile(rb"~(?![01])")
# RFC 3986 section 3.5: pchar, "/" and "?", with each character written as an ASCII range. The run
# is possessive, so that no way back is kept for a character taken. The two digits of an escape are
# written out and not as ``{2}``: in a fault of CPython 3.11.0 to 3.11.4, a possessive group whose
# body fails part-way does not go back, and ``%//`` is read to its end. ``tests/test_host.py`` holds
# the pattern to a plain one over short texts.
_FRAGMENT = re.compile(r"(?:[A-Za-z0-9\-._~!$&'()*+,;=:@/?]++|%[0-9A-Fa-f][0-9A-Fa-f])*+")
_UNSAFE = re.compile(rb"[^A-Za-z0-9\-._~!$&'()*+,;=:@/?]")


class Limits(NamedTuple):
    """The length a read admits, in octets of UTF-8. They are already admitted."""

    least: int
    most: int


def span(text: str, pos: int, endpos: int) -> tuple[int, int]:
    """
    The range of ``text`` that ``pos`` and ``endpos`` give, each held to the text as ``re`` holds
    it. Where ``endpos`` is before ``pos`` the range is empty, at ``pos``.
    """
    if not isinstance(text, str):
        raise TypeError(f"the text must be a str, not {type(text).__name__}")
    # By ``str``'s own method, which a subclass cannot override.
    size = str.__len__(text)
    start = min(max(index(pos), 0), size)
    return start, max(min(index(endpos), size), start)


def read_pointer(text: str, limits: Limits, pos: int = 0, endpos: int = sys.maxsize) -> str:
    """The text of the pointer that the range of the text is, or the refusal of it."""
    start, end = span(text, pos, endpos)
    _judge_length(text, start, end, limits)
    _judge_pointer(text, start, end)
    return _part(text, start, end)


def read_fragment(text: str, limits: Limits, pos: int = 0, endpos: int = sys.maxsize) -> str:
    """The text of the pointer that the range of the text is a fragment of, or the refusal."""
    start, end = span(text, pos, endpos)
    _judge_length(text, start, end, limits)
    grammar = _FRAGMENT.match(text, start, end)
    if grammar is None:
        raise AssertionError("a run that may be empty did not match")
    stop = grammar.end()
    if stop != end:
        character = str.__getitem__(text, stop)
        raise _syntax("PERCENT" if character == "%" else "CHARACTER", stop)
    if str.find(text, "%", start, end) < 0:
        # ASCII with no escape: the pointer's text is the fragment's.
        _judge_pointer(text, start, end)
        return _part(text, start, end)
    fragment = _part(text, start, end)
    octets = _unescape(fragment)
    decoded = ""
    fault = -1
    try:
        decoded = octets.decode("utf-8")
    except UnicodeDecodeError as error:
        fault = error.start
    if fault >= 0:
        # Raised outside the ``except`` block, so that the error has no ``__context__``: that holds
        # the octets, which are the text.
        raise _syntax("ENCODING", start + _written_at(fragment, fault))
    if octets and octets[0] != 0x2F:
        raise _syntax("START", start)
    bad = _BAD_ESCAPE_OCTETS.search(octets)
    if bad is not None:
        raise _syntax("ESCAPE", start + _written_at(fragment, bad.start()))
    return decoded


def fragment_of(text: str) -> str:
    """The fragment that writes the pointer's text: UTF-8, with the fewest encodings."""
    octets = text.encode("utf-8")
    return _UNSAFE.sub(_encoded, octets).decode("ascii")


def _encoded(match: re.Match[bytes]) -> bytes:
    return b"%%%02X" % match[0][0]


def _part(text: str, start: int, end: int) -> str:
    """The range as a plain ``str``: the text itself where it is one and is all of it."""
    if start == 0 and end == str.__len__(text) and type(text) is str:
        return text
    return str.__getitem__(text, slice(start, end))


def _judge_length(text: str, start: int, end: int, limits: Limits) -> None:
    # The least is judged first, and before any character of the text is looked at.
    if is_shorter_than(text, start, end, limits.least):
        raise _constraint("MIN_LENGTH", limits.least)
    if is_longer_than(text, start, end, limits.most):
        raise _constraint("MAX_LENGTH", limits.most)


def _judge_pointer(text: str, start: int, end: int) -> None:
    # A text of ASCII alone, which ``str.isascii`` says at once, holds no surrogate to look for.
    if not str.isascii(text):
        lone = _SURROGATE.search(text, start, end)
        if lone is not None:
            raise _syntax("ENCODING", lone.start())
    if start < end and not str.startswith(text, "/", start, end):
        raise _syntax("START", start)
    bad = _BAD_ESCAPE.search(text, start, end)
    if bad is not None:
        raise _syntax("ESCAPE", bad.start())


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


def _syntax(reason: Reason, at: int) -> JsonPointerSyntaxError:
    # Raised where it is made and held by no name, so that the error, its traceback and the frame
    # are no cycle that waits for the collector.
    return JsonPointerSyntaxError(_MESSAGES[reason].format(at), reason, at)


_MESSAGES: dict[Reason, str] = {
    "CHARACTER": "the character at index {0} is not one that a fragment admits",
    "PERCENT": "the '%' at index {0} is not followed by two hexadecimal digits",
    "ENCODING": "the text is no UTF-8 at index {0}, a lone surrogate or an octet that is none",
    "START": "the text is not empty and its first character, at index {0}, is not '/'",
    "ESCAPE": "the '~' at index {0} is not followed by '0' or '1'",
}


def _constraint(name: Constraint, limit: int) -> JsonPointerConstraintError:
    if name == "MIN_LENGTH":
        message = f"the text is of fewer octets of UTF-8 than min_length {limit}"
    else:
        message = f"the text is of more octets of UTF-8 than max_length {limit}"
    return JsonPointerConstraintError(message, name)
