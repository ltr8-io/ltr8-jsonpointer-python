"""
A second reading of the contract, written from the hub's ``conformance/cases/README.md`` and
RFC 6901, RFC 3986 and RFC 3629, and sharing nothing with the library: no regular expression, no
``str`` method that judges, no codec, no ``urllib``. It walks a text one code point at a time, and
decodes UTF-8 by Table 3-7 of the Unicode Standard. It is slow and plain on purpose.

A text is a list of code points (integers), so that a lone surrogate is held as any other.
"""

from __future__ import annotations

from typing import Literal

Verdict = tuple[Literal["read"], tuple[str, ...]] | tuple[Literal["refused"], str, int | None]
Outcome = Verdict | tuple[Literal["broken"], str]

UPPER = {"pointer": 8192, "fragment": 65536}
DEFAULT = {"pointer": 1024, "fragment": 8192}

SLASH, TILDE, ZERO, ONE, PERCENT = 0x2F, 0x7E, 0x30, 0x31, 0x25
# RFC 3986: unreserved, sub-delims, ":", "@", "/" and "?".
FRAGMENT_CHARACTERS = (
    set(range(0x41, 0x5B))
    | set(range(0x61, 0x7B))
    | set(range(0x30, 0x3A))
    | {ord(c) for c in "-._~!$&'()*+,;=:@/?"}
)
HEX = {ord(c): int(c, 16) for c in "0123456789abcdefABCDEF"}


def is_surrogate(code_point: int) -> bool:
    return 0xD800 <= code_point <= 0xDFFF


def utf8_size(code_point: int) -> int:
    """The octets of UTF-8 of a code point, a lone surrogate counting three."""
    if code_point < 0x80:
        return 1
    if code_point < 0x800:
        return 2
    if code_point < 0x10000:
        return 3
    return 4


def encode_utf8(code_point: int) -> list[int]:
    if code_point < 0x80:
        return [code_point]
    if code_point < 0x800:
        return [0xC0 | code_point >> 6, 0x80 | code_point & 0x3F]
    if code_point < 0x10000:
        return [0xE0 | code_point >> 12, 0x80 | code_point >> 6 & 0x3F, 0x80 | code_point & 0x3F]
    return [
        0xF0 | code_point >> 18,
        0x80 | code_point >> 12 & 0x3F,
        0x80 | code_point >> 6 & 0x3F,
        0x80 | code_point & 0x3F,
    ]


def utf8_fault(octets: list[int]) -> int | None:
    """
    The index of the first octet of the first sequence that is not well formed by Table 3-7, or
    None. The second octet's range depends on the first, and the rest are 80 to BF.
    """
    i = 0
    n = len(octets)
    while i < n:
        first = octets[i]
        if first <= 0x7F:
            i += 1
            continue
        if 0xC2 <= first <= 0xDF:
            length, low, high = 2, 0x80, 0xBF
        elif first == 0xE0:
            length, low, high = 3, 0xA0, 0xBF
        elif 0xE1 <= first <= 0xEC or first in (0xEE, 0xEF):
            length, low, high = 3, 0x80, 0xBF
        elif first == 0xED:
            length, low, high = 3, 0x80, 0x9F
        elif first == 0xF0:
            length, low, high = 4, 0x90, 0xBF
        elif 0xF1 <= first <= 0xF3:
            length, low, high = 4, 0x80, 0xBF
        elif first == 0xF4:
            length, low, high = 4, 0x80, 0x8F
        else:
            return i
        if i + length > n or not low <= octets[i + 1] <= high:
            return i
        if any(not 0x80 <= octet <= 0xBF for octet in octets[i + 2 : i + length]):
            return i
        i += length
    return None


def decode_utf8(octets: list[int]) -> list[int]:
    """The code points of well-formed UTF-8."""
    result = []
    i = 0
    while i < len(octets):
        first = octets[i]
        if first < 0x80:
            result.append(first)
            i += 1
        elif first < 0xE0:
            result.append((first & 0x1F) << 6 | octets[i + 1] & 0x3F)
            i += 2
        elif first < 0xF0:
            result.append((first & 0x0F) << 12 | (octets[i + 1] & 0x3F) << 6 | octets[i + 2] & 0x3F)
            i += 3
        else:
            result.append(
                (first & 0x07) << 18
                | (octets[i + 1] & 0x3F) << 12
                | (octets[i + 2] & 0x3F) << 6
                | octets[i + 3] & 0x3F
            )
            i += 4
    return result


def tokens_of(text: list[int]) -> tuple[str, ...] | tuple[str, int]:
    """
    The tokens of a text that is empty or begins with ``/``, read from the left, or ``("~", i)``
    where a ``~`` at ``i`` is followed by neither 0 nor 1.
    """
    tokens: list[str] = []
    current: list[int] = []
    i = 0
    while i < len(text):
        c = text[i]
        if c == SLASH:
            if i > 0:
                tokens.append("".join(map(chr, current)))
            current = []
        elif c == TILDE:
            after = text[i + 1] if i + 1 < len(text) else None
            if after == ZERO:
                current.append(TILDE)
            elif after == ONE:
                current.append(SLASH)
            else:
                return ("~", i)
            i += 1
        else:
            current.append(c)
        i += 1
    if text:
        tokens.append("".join(map(chr, current)))
    return tuple(tokens)


def _pointer_layers(text: list[int], positions: list[int]) -> Verdict:
    """The encoding, then the pointer. ``positions`` gives each code point's index to report."""
    for i, c in enumerate(text):
        if is_surrogate(c):
            return ("refused", "ENCODING", positions[i])
    if text and text[0] != SLASH:
        return ("refused", "START", positions[0])
    result = tokens_of(text)
    if len(result) == 2 and result[0] == "~" and isinstance(result[1], int):
        return ("refused", "ESCAPE", positions[result[1]])
    return ("read", tuple(str(token) for token in result))


def length_of(text: list[int]) -> int:
    return sum(utf8_size(c) for c in text)


def read_pointer(
    text: list[int], start: int = 0, min_length: int | None = None, max_length: int | None = None
) -> Outcome:
    """The reading of a text, whose first code point is at ``start`` in the larger text."""
    broken = _length(text, min_length, max_length, "pointer")
    if broken is not None:
        return broken
    return _pointer_layers(text, [start + i for i in range(len(text))])


def _length(
    text: list[int], least: int | None, most: int | None, form: str
) -> tuple[Literal["broken"], str] | None:
    size = length_of(text)
    if least is not None and size < least:
        return ("broken", "MIN_LENGTH")
    if size > (DEFAULT[form] if most is None else most):
        return ("broken", "MAX_LENGTH")
    return None


def read_fragment(  # noqa: PLR0911 -- a refusal for each layer of the contract
    text: list[int], start: int = 0, min_length: int | None = None, max_length: int | None = None
) -> Outcome:
    broken = _length(text, min_length, max_length, "fragment")
    if broken is not None:
        return broken
    octets: list[int] = []
    # Where each octet is written: the index of its first character.
    where: list[int] = []
    i = 0
    while i < len(text):
        c = text[i]
        if c == PERCENT:
            if i + 2 >= len(text):
                return ("refused", "PERCENT", start + i)
            if text[i + 1] not in HEX or text[i + 2] not in HEX:
                return ("refused", "PERCENT", start + i)
            octets.append(HEX[text[i + 1]] * 16 + HEX[text[i + 2]])
            where.append(start + i)
            i += 3
        elif c in FRAGMENT_CHARACTERS:
            octets.append(c)
            where.append(start + i)
            i += 1
        else:
            return ("refused", "CHARACTER", start + i)
    fault = utf8_fault(octets)
    if fault is not None:
        return ("refused", "ENCODING", where[fault])
    if octets and octets[0] != SLASH:
        return ("refused", "START", where[0])
    for k, octet in enumerate(octets):
        if octet == TILDE and (k + 1 == len(octets) or octets[k + 1] not in (ZERO, ONE)):
            return ("refused", "ESCAPE", where[k])
    pointer = decode_utf8(octets)
    result = tokens_of(pointer)
    return ("read", tuple(str(token) for token in result))


def write_pointer(tokens: tuple[str, ...]) -> str:
    out: list[str] = []
    for token in tokens:
        out.append("/")
        for c in token:
            out.append("~0" if c == "~" else "~1" if c == "/" else c)
    return "".join(out)


def write_fragment(tokens: tuple[str, ...]) -> str:
    out: list[str] = []
    for c in write_pointer(tokens):
        for octet in encode_utf8(ord(c)):
            out.append(chr(octet) if octet in FRAGMENT_CHARACTERS else f"%{octet:02X}")
    return "".join(out)


def array_index(token: str) -> tuple[bool, int | None]:
    """Whether ``token`` is RFC 6901's array-index, and its value where that is at most 2^53 - 1."""
    if token == "":
        return False, None
    for c in token:
        if not "0" <= c <= "9":
            return False, None
    if len(token) > 1 and token[0] == "0":
        return False, None
    value = 0
    for c in token:
        value = value * 10 + (ord(c) - 48)
        if value > 2**53 - 1:
            return True, None
    return True, value
