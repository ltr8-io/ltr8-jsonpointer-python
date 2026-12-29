"""
A made-up library of the reader's own tests, and its adapter: it needs no port.

One file in every Python port, the same bytes in each (``__init__.py``). Its formats:

- ``count``: a run of ASCII digits, an optional ``+`` before it where ``allow_plus`` is set, read
  as ``Count``. A text is held to ``min_length`` and ``max_length`` (by default 8, at most 64), its
  digits to ``max_digits``, and its count to the limit ``RANGE``, 2^31 - 1, and to ``max``. A
  leading zero is read: the one answer of the library the made-up hub's suite states otherwise, an
  allowed difference.
- ``word``: a run of ASCII lower-case letters, read as ``Word``, and why and where a text is not,
  answered as data.
- ``digit-name``: reads no text, and names a digit, or answers why it cannot as data.

``BUGS`` names the faults planted in it, each a wrong answer of one kind, which a test turns on.
"""

import array
import collections
import functools
import sys
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar, Protocol, TypeVar

T = TypeVar("T")
BUGS: set[str] = set()
"""The faults planted in the library, by name, each read where the library would answer."""
RANGE = 2**31 - 1
DEFAULT_LENGTH = 8
CEILING = 64
_KEPT: list[Any] = []
_SHOWN: list[str] = [""]
_HIDDEN: dict[int, str] = {}
_GIVEN: list[Any] = [None]
_CAUSE: list[BaseException] = []


@contextmanager
def planted(*names: str) -> Iterator[None]:
    """The library with the faults ``names`` planted, and without them after."""
    BUGS.update(names)
    try:
        yield
    finally:
        BUGS.difference_update(names)
        _KEPT.clear()
        _HIDDEN.clear()
        _CAUSE.clear()


def bug(name: str) -> bool:
    return name in BUGS


# -- the refusals --------------------------------------------------------------------------------


class MadeError(ValueError):
    """The base of the made-up library's refusals of a read."""

    def __str__(self) -> str:
        return str(self.args[0])


class MadeSyntaxError(MadeError):
    def __init__(self, message: str, reason: str, index: int) -> None:
        super().__init__(message, reason, index)
        self.reason = reason
        self.index = index


class WordSyntaxError(MadeSyntaxError):
    """The syntax refusal of ``WordFormat``, which no other format raises."""

    def __str__(self) -> str:
        said = _SAID.get(id(self))
        return str(self.args[0]) + (said[1] if said is not None and said[0] is self else "")


# What a plant has a refusal say beyond its ``args``, by the refusal's id, the refusal kept with it
# so that no other takes its id.
_SAID: dict[int, tuple[BaseException, str]] = {}


class OtherSyntaxError(MadeSyntaxError):
    """A subclass, which no refusal of the library is."""


class MadeConstraintError(MadeError):
    def __init__(
        self,
        message: str,
        constraint: str,
        bound: int | None = None,
        count: int | None = None,
        inclusive: bool | None = None,
        found: int | None = None,
    ) -> None:
        super().__init__(message, constraint, bound, count)
        self.constraint = constraint
        self.bound = bound
        self.count = count
        # Of a ``max`` set as an object, whether the bound itself is admitted.
        self.inclusive = inclusive
        # Of ``parity``, the last digit of the count found, a figure of the value read or written.
        self.found = found


class IncoherentLengths(ValueError):
    """A refusal of options of a class of the library's own, a subclass of ``ValueError``, raised
    under the plant ``options-subclass``."""


class MadeLimitError(MadeError):
    def __init__(
        self, message: str, limit: str, bound: int, index: int, count: int | None = None
    ) -> None:
        super().__init__(message, limit, bound, index)
        self.limit = limit
        self.bound = bound
        self.index = index
        self.count = count


class MadeTextError(ValueError):
    """A value the form cannot spell."""

    def __init__(self, message: str, reason: str) -> None:
        super().__init__(message, reason)
        self.reason = reason

    def __str__(self) -> str:
        return str(self.args[0])


class Leaky(MadeSyntaxError):
    """A refusal that shows the text through a member: an attribute, a property or a method of
    no argument, each its own plant; it keeps the text where no member reads it."""

    def __init__(self, message: str, reason: str, index: int, text: str) -> None:
        super().__init__(message, reason, index)
        if bug("leak-attribute"):
            self.text = text
        _HIDDEN[id(self)] = text

    @property
    def shown(self) -> str:
        return _HIDDEN.get(id(self), "") if bug("leak-property") else ""

    def again(self) -> str:
        return _HIDDEN.get(id(self), "") if bug("leak-method") else ""


class Shown(MadeSyntaxError):
    """A refusal whose ``repr`` alone holds the text."""

    def __repr__(self) -> str:
        return f"Shown({_HIDDEN.get(id(self), '')!r})"


@dataclass(frozen=True)
class Count:
    n: int


@dataclass(frozen=True)
class Word:
    word: str


@dataclass(frozen=True)
class WordRefusal:
    """Why and where a text is no word, answered as data."""

    reason: str
    index: int


@dataclass(frozen=True)
class Unnamed:
    """Why a digit has no name, answered as data."""

    reason: str


# -- reading -------------------------------------------------------------------------------------


def _given(text: Any, pos: int, endpos: int) -> tuple[str | bytes, int, int, bool]:
    """The text as a ``str`` or ``bytes``, never through a method of a subclass, and the range
    clamped as ``re`` clamps it."""
    _SHOWN[0] = text if isinstance(text, str) else bytes(memoryview(text)).decode("latin-1")
    if isinstance(text, str):
        data: str | bytes = text if bug("str-methods") else str.__str__(text)
        data = data if not bug("uses-methods") else data.lower()
        octets = False
    else:
        if bug("keeps-view") and isinstance(text, bytearray):
            _KEPT.append(memoryview(text))
        data = (
            text.decode("latin-1").encode("latin-1")
            if bug("uses-methods") and isinstance(text, bytes)
            else bytes(memoryview(text))
        )
        octets = True
    size = len(data)
    pos = max(0, min(pos, size))
    endpos = max(pos, min(endpos, size))
    if bug("ignores-pos"):
        pos = 0
    if bug("past-end"):
        endpos = size
    # A scan that reads on into a digit about the range, which the plain surroundings hold none of.
    if bug("one-past-end") and endpos < size and _a_digit(data[endpos]):
        endpos += 1
    if bug("one-before-start") and pos > 0 and _a_digit(data[pos - 1]):
        pos -= 1
    # A scan that looks on for a lone surrogate past the range, or before it.
    if bug("lone-after") and not octets and endpos < size and _lone(data[endpos]):
        endpos += 1
    if bug("lone-before") and not octets and pos > 0 and _lone(data[pos - 1]):
        pos -= 1
    return data, pos, endpos, octets


def _lone(unit: str | int) -> bool:
    return isinstance(unit, str) and 0xD800 <= ord(unit) <= 0xDFFF


def _a_digit(unit: str | int) -> bool:
    return (unit if isinstance(unit, str) else chr(unit)) in "0123456789"


def _code_points(part: str | bytes) -> int:
    return len(part) if isinstance(part, str) else len(part.decode("utf-8", "replace"))


class _Refusals(Protocol):
    def syntax(self, *args: Any) -> Exception: ...


def _syntax_error(
    text: Any, reason: str, index: int, of: type[MadeSyntaxError] = MadeSyntaxError
) -> Exception:
    shown = text if isinstance(text, str) else bytes(memoryview(text)).decode("latin-1")
    if bug("index"):
        index += 1
    if bug("index-far"):
        index = 10**12
    if bug("reason"):
        reason = "EMPTY" if reason == "CHARACTER" else "CHARACTER"
    message = f"refused for {reason} at {index}"
    if bug("leak-message"):
        message += f": {shown}"
    if bug("leak-char"):
        message += "".join(c for c in shown if not c.isascii())[:1]
    if bug("leak-punctuation"):
        # The first run of three of the text's punctuation, which moving its letters keeps.
        message += "".join(
            f" after {shown[at : at + 3]}"
            for at in range(len(shown) - 2)
            if all(c in "~/%" for c in shown[at : at + 3])
        )[:10]
    if bug("own-punctuation"):
        message += " ('~/')"
    if bug("own-mixed") and shown.lower().find("ab~") >= 2:
        # The library's own words, of every text with this run in either case past the part the
        # adapter names.
        message += " (ab~ begins it)"
    if bug("held-mixed") and shown[2:5] == "~/%":
        # A run of the text past the part the adapter names, which moving that part keeps.
        message += f" near {shown[5:8]}"
    if bug("leak-lowered") and shown.startswith("~/"):
        # A run of the text in lower case, and another index where the text has upper case.
        message += f" after {shown.lower()[2:5]}"
        index += any(c.isupper() for c in shown)
    if bug("leak-octets-mixed") and not isinstance(text, str) and shown[2:5] == "~/%":
        # A run of the octets read alone, in a case whose read of a str the moved text holds.
        message += f" after {shown[:3]}"
    if bug("leak-straddle"):
        # The text's first three code points after a space, which runs into the copy.
        message += f" {shown[:3]}"
    if bug("leak-mixed"):
        # The first run of three of the text that mixes its punctuation with its letters.
        message += "".join(
            f" after {shown[at : at + 3]}"
            for at in range(len(shown) - 2)
            if any(c in "~/%" for c in shown[at : at + 3])
            and any(c.isalnum() for c in shown[at : at + 3])
            and all(" " <= c <= "~" for c in shown[at : at + 3])
        )[:10]
    octets = None if isinstance(text, str) else bytes(memoryview(text))
    if octets is not None and bug("leak-hex"):
        message += f" ({octets.hex()})"
    if octets is not None and bug("leak-hex-escaped"):
        message += " (" + "".join(f"\\x{o:02x}" for o in octets) + ")"
    if octets is not None and bug("leak-hex-repr"):
        message += f" (near {octets[1:4]!r})"
    if bug("message-varies"):
        message += f" ({sum(map(ord, shown)) % 7})"
    near = "".join(c for c in shown if c.isascii())[:2]
    if bug("leak-attribute") or bug("leak-property") or bug("leak-method"):
        return Leaky(message, reason, index, shown)
    if bug("leak-repr"):
        error: MadeSyntaxError = Shown(message, reason, index)
        _HIDDEN[id(error)] = shown
        return error
    if bug("leak-args"):
        error = MadeSyntaxError(message, reason, index)
        error.args = (*error.args, shown)
        return error
    held = _held_of(text)
    if held is not None:
        error = MadeSyntaxError(message, reason, index)
        error.args = (*error.args, held)
        return error
    runs = [shown[at : at + 3] for at in range(len(shown) - 2)]
    if bug("leak-punctuation-note") and any(all(c in "~/%" for c in r) for r in runs):
        error = of(message, reason, index)
        error.add_note(next(r for r in runs if all(c in "~/%" for c in r)))
        return error
    if bug("subclass"):
        return OtherSyntaxError(message, reason, index)
    if bug("foreign"):
        return ValueError(message)
    if bug("word-class-in-count") and of is MadeSyntaxError:
        of = WordSyntaxError
    if bug("count-class-in-word") and of is WordSyntaxError:
        of = MadeSyntaxError
    error = of(message, reason, index)
    if bug("leak-short") and of is WordSyntaxError:
        _SAID[id(error)] = (error, f" after {near}")
    if bug("leak-short-note") and of is WordSyntaxError:
        error.add_note(near)
    if bug("leak-short-member") and of is WordSyntaxError:
        error.shown = near  # type: ignore[attr-defined]
    if bug("leak-short-tuple") and of is WordSyntaxError:
        error.args = (*error.args, (near,))
    if bug("leak-short-list") and of is WordSyntaxError:
        error.args = (*error.args, [near])
    if bug("leak-note"):
        error.add_note(shown)
    if bug("leak-name"):
        error.label = shown  # type: ignore[attr-defined]
    if bug("leak-bound"):
        error.ceiling = (shown,)  # type: ignore[attr-defined]
    if bug("leak-octets") and not isinstance(text, str):
        error.add_note(shown)
    if bug("leak-octets-about") and not isinstance(text, str):
        error.add_note(bytes(memoryview(text)).decode("utf-8", "replace"))
    return error


class _Kept:
    """An object that keeps what it is given in a field."""

    def __init__(self, kept: Any) -> None:
        self.kept = kept

    def again(self) -> Any:
        return self.kept


class _Slotted:
    """An object that keeps what it is given in a slot."""

    __slots__ = ("kept",)

    def __init__(self, kept: Any) -> None:
        self.kept = kept


def _nested(value: Any, depth: int) -> Any:
    for _ in range(depth):
        value = [value]
    return value


def _held_of(text: Any) -> Any:
    """What a refusal planted to hold the caller's object, or a part of it, holds in its args:
    the object itself, a view of its octets, its octets or its code points as integers, each in
    one of the containers a refusal may hold."""
    octets = None if isinstance(text, str) else bytes(memoryview(text))
    planted: dict[str, Callable[[], Any]] = {
        "leak-object": lambda: {"given": [text]},
        "leak-memoryview": lambda: memoryview(bytes(octets or b"")),
        "leak-ints": lambda: tuple(octets or b""),
        "leak-deque": lambda: collections.deque(octets or b""),
        "leak-array-octets": lambda: array.array("B", octets or b""),
        "leak-bytearray": lambda: bytearray(octets or b""),
        "leak-octets-run": lambda: b"\x01\x02" + (octets or b"")[:3] + b"\x03",
    }
    for name, make in planted.items():
        if bug(name) and octets is not None:
            return make()
    if not isinstance(text, str):
        return None
    shown: dict[str, Callable[[], Any]] = {
        "leak-code-points": lambda: [ord(c) for c in text],
        "leak-array-code-points": lambda: array.array("I", map(ord, text)),
        "leak-characters": lambda: list(text),
        "leak-closure": lambda: lambda: text,
        "leak-partial": lambda: functools.partial(len, text),
        "leak-bound-method": lambda: _Kept(text).again,
        "leak-in-key": lambda: {text: 1},
        "leak-in-set": lambda: frozenset({text}),
        "leak-in-tuple": lambda: (0, text),
        "leak-slots": lambda: _Slotted(text),
        "leak-fields": lambda: _Kept(text),
        "leak-deep": lambda: _nested(text, 8),
    }
    for name, make in shown.items():
        if bug(name):
            return make()
    return None


def _raise(error: Exception) -> None:
    """Raises a refusal, outside any except block, with no cause, but where a bug says."""
    if bug("cause-caller") and _CAUSE and not isinstance(error, type(_CAUSE[0])):
        raise error from _CAUSE[0]
    if bug("cause-host"):
        raise error from KeyError("host")
    if bug("cause-library"):
        raise error from MadeSyntaxError("refused at 0", "CHARACTER", 0)
    if bug("cause-library-leak"):
        raise error from MadeSyntaxError(f"refused at 0: {_SHOWN[0]}", "CHARACTER", 0)
    if bug("context"):
        try:
            raise KeyError("host")
        except KeyError:
            raise error  # noqa: B904 - the planted fault
    raise error


@dataclass(frozen=True)
class _Read:
    text: Any
    pos: int
    endpos: int
    fmt: Any
    refusal: Any

    def syntax(self, reason: str, index: int) -> Exception:
        if self.refusal is None or bug("caller-ignored"):
            error = _syntax_error(self.text, reason, index)
            if bug("leak-standard") and self.fmt is type(self.fmt).STANDARD:
                error.add_note(_SHOWN[0])
            if bug("leak-hex-spaced") and not isinstance(self.text, str):
                error.add_note(bytes(memoryview(self.text)).hex(" ").upper())
            if bug("leak-surroundings") and isinstance(self.text, str) and self.pos > 0:
                error.add_note("before: " + self.text[max(0, self.pos - 4) : self.pos])
            return error
        given = self.text
        if bug("handed-copy"):
            given = bytes(memoryview(given)) if not isinstance(given, str) else "".join(list(given))
        pos, endpos = (0, sys.maxsize) if bug("handed-unclamped") else (self.pos, self.endpos)
        fmt = type(self.fmt).STANDARD if bug("handed-fmt") else self.fmt
        if bug("hand-no-text"):
            refused: Exception = self.refusal.syntax(pos, endpos, fmt, reason, index)
            return refused
        if bug("hand-no-range"):
            return self.refusal.syntax(given, fmt, reason, index)  # type: ignore[no-any-return]
        made = self.refusal.syntax(given, pos, endpos, fmt, reason, index)
        if bug("cause-caller"):
            _CAUSE[:] = [made]
        return made  # type: ignore[no-any-return]

    def length(self, constraint: str, count: int, bound: int) -> Exception:
        if bug("count-missing"):
            count = None  # type: ignore[assignment]
        elif bug("count-wrong"):
            count += 1
        if bug("bound-missing"):
            bound = None  # type: ignore[assignment]
        if self.refusal is None or bug("caller-ignored"):
            carried = bound + 1 if bug("length-bound-off") else bound
            return MadeConstraintError(
                f"{constraint} of {carried}: {count}", constraint, carried, count
            )
        return self.refusal.length(  # type: ignore[no-any-return]
            self.text, self.pos, self.endpos, self.fmt, constraint, count, bound
        )

    def bound(self, constraint: str, bound: int, inclusive: bool | None = None) -> Exception:
        if self.refusal is None or bug("caller-ignored"):
            if inclusive is None:
                return MadeConstraintError(f"{constraint}", constraint)
            carried = bound + 1 if bug("max-figure-bound") else bound
            inclusive = not inclusive if bug("max-figure-inclusive") else inclusive
            return MadeConstraintError(f"{constraint}", constraint, carried, None, inclusive)
        handed = -bound if bug("max-handed-bound") and inclusive is not None else bound
        handed = -bound if bug("max-handed-int-bound") and inclusive is None else handed
        return self.refusal.bound(  # type: ignore[no-any-return]
            self.text, self.pos, self.endpos, self.fmt, constraint, handed
        )

    def found(self, constraint: str, found: int) -> Exception:
        if self.refusal is None or bug("caller-ignored"):
            carried = found + 1 if bug("found-figure") else found
            return MadeConstraintError(constraint, constraint, found=carried)
        handed = found + 1 if bug("found-handed") else found
        return self.refusal.found(  # type: ignore[no-any-return]
            self.text, self.pos, self.endpos, self.fmt, constraint, handed
        )

    def limit(self, limit: str, bound: int, index: int) -> Exception:
        if self.refusal is None or bug("caller-ignored"):
            return MadeLimitError(f"{limit} of {bound} at {index}", limit, bound, index)
        return self.refusal.limit(  # type: ignore[no-any-return]
            self.text, self.pos, self.endpos, self.fmt, limit, bound, index
        )


def _octet_index(data: str | bytes, index: int) -> int:
    """An index of octets, or of code points where a bug says."""
    if isinstance(data, bytes) and bug("octet-index"):
        return len(data[:index].decode("utf-8", "replace"))
    return index


class CountFormat:
    """Reads and writes a count."""

    class ReadRefusal(Protocol):
        def syntax(
            self, text: Any, pos: int, endpos: int, fmt: "CountFormat", reason: str, index: int, /
        ) -> Exception: ...

        def length(
            self,
            text: Any,
            pos: int,
            endpos: int,
            fmt: "CountFormat",
            constraint: str,
            count: int,
            bound: int,
            /,
        ) -> Exception: ...

        def bound(
            self,
            text: Any,
            pos: int,
            endpos: int,
            fmt: "CountFormat",
            constraint: str,
            bound: int,
            /,
        ) -> Exception: ...

        def limit(
            self,
            text: Any,
            pos: int,
            endpos: int,
            fmt: "CountFormat",
            limit: str,
            bound: int,
            index: int,
            /,
        ) -> Exception: ...

        def found(
            self,
            text: Any,
            pos: int,
            endpos: int,
            fmt: "CountFormat",
            constraint: str,
            found: int,
            /,
        ) -> Exception: ...

    class WriteRefusal(Protocol):
        def syntax(
            self, text: str, fmt: "CountFormat", reason: str, index: int, /
        ) -> Exception: ...

        def length(
            self, fmt: "CountFormat", constraint: str, count: int, bound: int, /
        ) -> Exception: ...

        def bound(
            self, text: str, fmt: "CountFormat", constraint: str, bound: int, /
        ) -> Exception: ...

        def unwritable(self, fmt: "CountFormat", reason: str, /) -> Exception: ...

        def limit(
            self, text: str, fmt: "CountFormat", limit: str, bound: int, index: int, /
        ) -> Exception: ...

        def found(
            self, text: str, fmt: "CountFormat", constraint: str, found: int, /
        ) -> Exception: ...

    STANDARD: ClassVar["CountFormat"]

    def __init__(
        self,
        *,
        min_length: int | None = None,
        max_length: int | None = None,
        max_digits: int | None = None,
        max: int | Mapping[str, Any] | None = None,
        allow_plus: bool = False,
        parity: str | None = None,
        read_refusal: Any = None,
        write_refusal: Any = None,
    ) -> None:
        for name, value in (("min_length", min_length), ("max_length", max_length)):
            if value is not None and type(value) is not int:
                raise TypeError(f"{name} must be an int")
        longest = DEFAULT_LENGTH if max_length is None else max_length
        shortest = 0 if min_length is None else min_length
        skips = bug("caller-skips-options") and read_refusal is not None
        if not skips and (not 1 <= longest <= CEILING or shortest < 0 or shortest > longest):
            if bug("options-class"):
                raise MadeError("the lengths admit nothing")
            raise (IncoherentLengths if bug("options-subclass") else ValueError)(
                "the lengths admit nothing"
            )
        if max_digits is not None and max_digits < 1:
            raise ValueError("max_digits is below 1")
        inclusive = None
        most: int | None = None
        if isinstance(max, Mapping):
            most, inclusive = max["n"], max["inclusive"]
        else:
            most = max
        if most is not None and most < 0:
            raise ValueError("max is below 0")
        if parity not in (None, "even", "odd"):
            raise ValueError("parity is neither even nor odd")
        self.parity = parity
        self.min_length, self.max_length = shortest, longest
        self.max_digits, self.allow_plus = max_digits, allow_plus
        self.max: int | None = most
        self.max_inclusive: bool | None = inclusive
        self._read_refusal, self._write_refusal = read_refusal, write_refusal

    # A read.

    def _scan(self, text: Any, pos: int, endpos: int, refusal: Any) -> tuple[int, int] | Exception:
        data, pos, endpos, _ = _given(text, pos, endpos)
        read = _Read(text, pos, endpos, self, refusal)
        part = data[pos:endpos]
        count = _code_points(part)
        if count > self.max_length:
            return read.length("MAX_LENGTH", count, self.max_length)
        if count < self.min_length:
            return read.length("MIN_LENGTH", count, self.min_length)
        at = pos
        if self.allow_plus and at < endpos and data[at : at + 1] in ("+", b"+"):
            at += 1
        start = at
        while at < endpos:
            unit = data[at]
            if (unit if isinstance(unit, int) else ord(unit)) not in range(0x30, 0x3A):
                return read.syntax("CHARACTER", _octet_index(data, at))
            if self.max_digits is not None and at - start == self.max_digits:
                return read.syntax("CHARACTER", at)
            at += 1
        if at == start:
            return read.syntax("EMPTY", endpos)
        if bug("no-difference") and endpos - start > 1 and data[start : start + 1] in ("0", b"0"):
            return read.syntax("CHARACTER", start + 1)
        digits = data[start:endpos]
        n = int(digits)
        if n > RANGE:
            return read.limit("RANGE", RANGE + (1 if bug("limit-bound") else 0), start)
        if self.max is not None and (
            n > self.max or (n == self.max and self.max_inclusive is False)
        ):
            return read.bound("MAX", self.max, self.max_inclusive)
        if self.parity is not None and n % 2 != (self.parity == "odd"):
            return read.found("PARITY", n % 10)
        return n, start

    def _read(self, text: Any, pos: int, endpos: int, quiet: bool = False) -> int | None:
        refusal = None if quiet and not bug("quiet-calls-refusal") else self._read_refusal
        scanned = self._scan(text, pos, endpos, refusal)
        if isinstance(scanned, Exception):
            if quiet and not bug("try-raises"):
                return None
            _raise(scanned)
            return None
        n = scanned[0]
        return n + 1 if bug("value") else n

    def read(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> Count:
        n = self._read(text, pos, endpos)
        assert n is not None
        return Count(False if bug("bool-for-zero") and n == 0 else n)

    def read_count(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> Count:
        """The same as ``read``, for an adapter that asks no entry named ``read``."""
        return self.read(text, pos, endpos)

    def try_read(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> Count | None:
        n = self._read(text, pos, endpos, quiet=True)
        return None if n is None else Count(n)

    def read_int(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> int:
        n = self._read(text, pos, endpos)
        assert n is not None
        return n

    def read_through(
        self, text: Any, value: Callable[..., T], /, pos: int = 0, endpos: int = sys.maxsize
    ) -> T:
        """A read whose value function is handed the text given, its range, and the count."""
        n = self._read(text, pos, endpos)
        assert n is not None
        _, start, end, _ = _given(text, pos, endpos)
        if bug("handed-copy"):
            return value(_given(text, pos, endpos)[0][start:end], 0, end - start, n)
        if bug("handed-range"):
            return value(text, 0, end - start, n)
        return value(text, start, end, n)

    def read_value(
        self, text: Any, value: Callable[[int], T], /, pos: int = 0, endpos: int = sys.maxsize
    ) -> T:
        try:
            n = self._read(text, pos, endpos)
        except MadeError:
            if bug("value-fn-refused"):
                value(0)
            raise
        assert n is not None
        if bug("value-fn-twice"):
            value(n)
        if bug("value-fn-more"):
            more: Callable[..., T] = value
            return more(n, text)
        return value(n)

    def read_end(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> int:
        """The index the count read ends at, in what it was given: from the start of the larger
        text of a range, in octets of octets."""
        self._read(text, pos, endpos)
        _, pos, endpos, _ = _given(text, pos, endpos)
        return endpos - pos if bug("end-from-the-range") else endpos

    def read_places(
        self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize
    ) -> list[dict[str, int]]:
        """Where the count read starts and ends, in what it was given, as a list of places."""
        self._read(text, pos, endpos)
        _, pos, endpos, _ = _given(text, pos, endpos)
        return [{"at": pos}, {"at": endpos + (1 if bug("place-item") else 0)}]

    def read_str(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> str:
        self._read(text, pos, endpos)
        data, pos, endpos, _ = _given(text, pos, endpos)
        part = data[pos:endpos]
        return part if isinstance(part, str) else part.decode("ascii")

    def is_valid(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> bool:
        n = self._read(text, pos, endpos, quiet=True)
        if bug("valid-int"):
            return int(n is not None)  # type: ignore[return-value]
        return n is not None if not bug("valid-lies") else True

    # A write.

    def _refuse_write(
        self, text: str, made: Callable[[Any], Exception], fallback: Exception
    ) -> None:
        refusal = self._write_refusal
        if bug("leak-value-object") and _GIVEN[0] is not None:
            fallback.args = (*fallback.args, _GIVEN[0])
        _raise(fallback if refusal is None or bug("caller-ignored") else made(refusal))

    @property
    def _handed_fmt(self) -> Any:
        """The format a write hands the caller's refusal: itself, or another where a bug says."""
        return type(self).STANDARD if bug("handed-fmt-write") else self

    def _write(self, n: int, check: bool = False) -> str | None:
        if n < 0 or n > RANGE:
            reason = "NEGATIVE" if n < 0 else "RANGE"
            if check:
                return None
            if bug("write-kind"):
                _raise(MadeSyntaxError(f"refused for {reason}", reason, 0))
            as_limit = bug("write-range-as-limit") or bug("write-limit-bound")
            if reason == "RANGE" and (as_limit or bug("write-limit-count")):
                bound = RANGE + (1 if bug("write-limit-bound") else 0)
                count = len(str(n)) if bug("write-limit-count") else None
                self._refuse_write(
                    str(n),
                    lambda r: r.limit(str(n), self._handed_fmt, "RANGE", bound, None),
                    MadeLimitError(
                        "past the limit RANGE",
                        "RANGE",
                        bound,
                        None,  # type: ignore[arg-type]
                        count,
                    ),
                )
            self._refuse_write(
                "",
                lambda r: r.unwritable(self._handed_fmt, reason),
                MadeTextError(f"unwritable for {reason}", reason),
            )
        wrong = bug("write-wrong") or (
            bug("caller-write-wrong") and self._write_refusal is not None
        )
        text = str(n) + ("0" if wrong else "")
        count = len(text)
        broken = (
            ("MAX_LENGTH", self.max_length)
            if count > self.max_length
            else ("MIN_LENGTH", self.min_length)
            if count < self.min_length
            else None
        )
        if broken is not None and not bug("write-no-length"):
            if check:
                return None
            name, bound = broken
            message = f"{name} of {bound}: {count}" + (f" {text}" if bug("write-leak") else "")
            self._refuse_write(
                text,
                lambda r: r.length(self._handed_fmt, name, count, bound),
                MadeConstraintError(message, name, bound, count),
            )
        if self.max_digits is not None and count > self.max_digits:
            if check:
                return None
            index = self.max_digits
            self._refuse_write(
                text,
                lambda r: (
                    r.syntax(text, "CHARACTER", index)
                    if bug("hand-no-fmt")
                    else r.syntax(text, self._handed_fmt, "CHARACTER", index)
                ),
                MadeSyntaxError(f"refused for CHARACTER at {index}", "CHARACTER", index),
            )
        if self.max is not None and n > self.max:
            if check:
                return None
            bound_ = self.max
            self._refuse_write(
                text,
                lambda r: r.bound(text, self._handed_fmt, "MAX", bound_),
                MadeConstraintError("MAX", "MAX"),
            )
        if self.parity is not None and n % 2 != (self.parity == "odd"):
            if check:
                return None
            found = n % 10
            carried = found + 1 if bug("found-figure-write") else found
            handed = found + 1 if bug("found-handed-write") else found
            self._refuse_write(
                text,
                lambda r: r.found(text, self._handed_fmt, "PARITY", handed),
                MadeConstraintError("PARITY", "PARITY", found=carried),
            )
        if bug("str-subclass"):
            return _Str(text)
        return text

    def write(self, count: Count, /) -> str:
        _GIVEN[0] = count
        try:
            written = self._write(count.n)
        finally:
            _GIVEN[0] = None
        assert written is not None
        return written

    def write_value(self, n: int, /) -> str:
        written = self._write(n)
        assert written is not None
        return written

    def is_writable(self, count: Count, /) -> bool:
        return True if bug("writable-lies") else self._write(count.n, check=True) is not None

    def is_writable_value(self, n: int, /) -> bool:
        if bug("writable-lies"):
            return True
        writable = self._write(n, check=True) is not None
        if bug("check-calls-refusal") and not writable and self._write_refusal is not None:
            self._write_refusal.unwritable(self, "RANGE")
        return writable

    def write_str(self, text: str, /, pos: int = 0, endpos: int = sys.maxsize) -> str:
        if bug("write-str-ignores-pos"):
            pos = 0
        scanned = self._scan(text, pos, endpos, self._write_text_refusal())
        if isinstance(scanned, Exception):
            if bug("write-str-leak"):
                scanned.add_note(text)
            if bug("write-str-first") and scanned.args:
                scanned.args = (f"{scanned.args[0]} {str.__str__(text)[:1]}", *scanned.args[1:])
            _raise(scanned)
        _, start, end, _ = _given(text, pos, endpos)
        part = text[start:end]
        return part.strip("0") if bug("write-str-wrong") else part

    def is_writable_str(self, text: str, /, pos: int = 0, endpos: int = sys.maxsize) -> bool:
        refusal = self._write_text_refusal() if bug("check-text-calls-refusal") else None
        if bug("check-range-ignored"):
            pos, endpos = 0, sys.maxsize
        return not isinstance(self._scan(text, pos, endpos, refusal), Exception)

    def write_whole(self, text: str, /) -> str:
        """The write of a text that takes no range, beside a check that takes one."""
        return self.write_str(text)

    def _write_text_refusal(self) -> Any:
        refusal = self._write_refusal
        if refusal is None:
            return None
        fmt = self

        class Handed:
            def syntax(
                self, text: str, pos: int, endpos: int, f: Any, reason: str, index: int
            ) -> Exception:
                return refusal.syntax(text, fmt, reason, index)  # type: ignore[no-any-return]

            def length(
                self, text: str, pos: int, endpos: int, f: Any, c: str, n: int, b: int
            ) -> Exception:
                return refusal.length(fmt, c, n, b)  # type: ignore[no-any-return]

            def bound(self, text: str, pos: int, endpos: int, f: Any, c: str, b: int) -> Exception:
                return refusal.bound(text, fmt, c, b)  # type: ignore[no-any-return]

            def limit(
                self, text: str, pos: int, endpos: int, f: Any, c: str, b: int, i: int
            ) -> Exception:
                return refusal.limit(text, fmt, c, b, i)  # type: ignore[no-any-return]

            def found(self, text: str, pos: int, endpos: int, f: Any, c: str, n: int) -> Exception:
                return refusal.found(text, fmt, c, n)  # type: ignore[no-any-return]

        return Handed()


class DigitReader:
    """Reads the digits of a count as written: a second reader of the library, beside the format,
    as a grammar is beside a format of the value."""

    def read_digits(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> str:
        try:
            return CountFormat.STANDARD.read_str(text, pos, endpos)
        except MadeError as error:
            if bug("leak-second-reader") and isinstance(text, str):
                error.add_note(text)
            raise


class _Str(str):
    """A subclass of ``str``, which no write answers."""


class ReadRefusalNoText(Protocol):
    """A protocol of a read's refusal that names no text, which ``hand-no-text`` calls."""

    def syntax(
        self, pos: int, endpos: int, fmt: CountFormat, reason: str, index: int, /
    ) -> Exception: ...


class ReadRefusalNoRange(Protocol):
    """A protocol of a read's refusal that names no range, which ``hand-no-range`` calls."""

    def syntax(self, text: Any, fmt: CountFormat, reason: str, index: int, /) -> Exception: ...


class WriteRefusalNoFormat(Protocol):
    """A protocol of a write's refusal whose ``syntax`` names no format, which ``hand-no-fmt``
    calls."""

    def syntax(self, text: str, reason: str, index: int, /) -> Exception: ...

    def length(self, fmt: CountFormat, constraint: str, count: int, bound: int, /) -> Exception: ...

    def bound(self, text: str, fmt: CountFormat, constraint: str, bound: int, /) -> Exception: ...

    def unwritable(self, fmt: CountFormat, reason: str, /) -> Exception: ...


CountFormat.STANDARD = CountFormat()


class WordFormat:
    """Reads and writes a word of ASCII lower-case letters."""

    STANDARD: ClassVar["WordFormat"]

    def _why(self, text: Any, pos: int, endpos: int) -> WordRefusal | None:
        data, pos, endpos, _ = _given(text, pos, endpos)
        if pos == endpos:
            return WordRefusal("EMPTY", endpos)
        for at in range(pos, endpos):
            unit = data[at]
            code = unit if isinstance(unit, int) else ord(unit)
            if not 0x61 <= code <= 0x7A:
                return WordRefusal("CHARACTER", at)
        return None

    def read(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> Word:
        why = self._why(text, pos, endpos)
        if why is not None:
            _raise(_syntax_error(text, why.reason, why.index, WordSyntaxError))
        data, pos, endpos, _ = _given(text, pos, endpos)
        part = data[pos:endpos]
        return Word(part if isinstance(part, str) else part.decode("ascii"))

    def why(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> WordRefusal | None:
        found = self._why(text, pos, endpos)
        if bug("why-accepted") and found is None:
            return WordRefusal("EMPTY", 0)
        if bug("why-raises") and found is None:
            raise MadeSyntaxError("refused for EMPTY at 0", "EMPTY", 0)
        if bug("why-index") and found is not None:
            return WordRefusal(found.reason, found.index + 1)
        if bug("why-mutable") and found is not None:
            return _Mutable(found.reason, found.index)  # type: ignore[return-value]
        return found

    def is_valid(self, text: Any, /, pos: int = 0, endpos: int = sys.maxsize) -> bool:
        return self._why(text, pos, endpos) is None

    def write_value(self, word: str, /) -> str:
        why = self._why(word, 0, sys.maxsize)
        if why is not None:
            message = f"refused for {why.reason}" + (f": {word}" if bug("leak-value") else "")
            message += " of a word" if bug("leak-key") else ""
            error = WordSyntaxError(message, why.reason, why.index)
            if bug("leak-value-note"):
                error.add_note(word)
            _raise(error)
        return word

    def is_writable_value(self, word: str, /) -> bool:
        return self._why(word, 0, sys.maxsize) is None


class _Mutable:
    def __init__(self, reason: str, index: int) -> None:
        self.reason, self.index = reason, index


WordFormat.STANDARD = WordFormat()


def digit_name(digit: int) -> str | Unnamed:
    """The English name of a digit, or why it has none, answered as data."""
    names = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
    if not 0 <= digit <= 9:
        if bug("unnamed-mutable"):
            return _Mutable("RANGE", 0)  # type: ignore[return-value]
        return Unnamed("RANGE")
    if bug("name-of-five") and digit == 5:
        return "fiv"
    return names[digit] + ("s" if bug("name") else "")


__all__ = [
    "Count",
    "CountFormat",
    "DigitReader",
    "MadeConstraintError",
    "MadeError",
    "MadeLimitError",
    "MadeSyntaxError",
    "MadeTextError",
    "Unnamed",
    "Word",
    "WordFormat",
    "WordRefusal",
    "digit_name",
]


# -- the made-up hub -----------------------------------------------------------------------------

from .suite import (  # noqa: E402 - the library above is no part of the reader
    BEGIN,
    END,
    Adapter,
    Calls,
    Case,
    Counts,
    Difference,
    FormatAdapter,
    Handed,
    Json,
    Listing,
    Options,
    PortRefusal,
    Read,
    Write,
    WriteText,
    file_text,
    recorded,
)

PIN = "1" * 40
CASES: dict[str, list[dict[str, Any]]] = {
    "count-reads": [
        {
            "id": "count-reads.a.1",
            "format": "count",
            "input": "12",
            "accepted": {"n": 12},
            "written": "12",
        },
        {
            "id": "count-reads.a.2",
            "format": "count",
            "input": "0",
            "accepted": {"n": 0},
            "written": "0",
        },
        {
            "id": "count-reads.r.1",
            "format": "count",
            "input": "1x",
            "refused": {"reason": "CHARACTER", "index": 1},
        },
        {
            "id": "count-reads.r.2",
            "format": "count",
            "input": "",
            "refused": {"reason": "EMPTY", "index": 0},
        },
        {
            "id": "count-reads.r.3",
            "format": "count",
            "input": "+1",
            "refused": {"reason": "CHARACTER", "index": 0},
        },
        {
            "id": "count-reads.r.4",
            "format": "count",
            "input": "4\u00e9",
            "refused": {"reason": "CHARACTER", "index": 1},
        },
        {
            "id": "count-reads.r.5",
            "format": "count",
            "input": "2\U0001f600x",
            "refused": {"reason": "CHARACTER", "index": 1},
        },
        {
            "id": "count-reads.lone.1",
            "format": "count",
            "input": [55, 0xD800, 56],
            "refused": {"reason": "CHARACTER", "index": 1},
        },
        {
            "id": "count-reads.octets.1",
            "format": "count",
            "octets": "31ff32",
            "refused": {"reason": "CHARACTER", "index": 1},
        },
        {
            "id": "count-reads.octets.2",
            "format": "count",
            "octets": "c3",
            "refused": {"reason": "CHARACTER", "index": 0},
        },
        {
            "id": "count-reads.limit.1",
            "format": "count",
            "input": "2147483648",
            "options": {"max_length": 10},
            "refused": {"reason": "RANGE", "index": 0},
        },
        {
            "id": "count-reads.differs.1",
            "format": "count",
            "input": "007",
            "refused": {"reason": "CHARACTER", "index": 1},
        },
    ],
    "count-options": [
        {
            "id": "count-options.plus.1",
            "format": "count",
            "input": "+7",
            "options": {"allow_plus": True},
            "accepted": {"n": 7},
            "written": "7",
        },
        {
            "id": "count-options.long.1",
            "format": "count",
            "input": "123456789",
            "refused": {"constraint": "max_length", "count": 9},
        },
        {
            "id": "count-options.long.2",
            "format": "count",
            "input": "12345",
            "options": {"max_length": 4},
            "refused": {"constraint": "max_length", "count": 5},
        },
        {
            "id": "count-options.short.1",
            "format": "count",
            "input": "12",
            "options": {"min_length": 3},
            "refused": {"constraint": "min_length", "count": 2},
        },
        {
            "id": "count-options.max.1",
            "format": "count",
            "input": "42",
            "options": {"max": {"n": 41, "inclusive": True}},
            "refused": {"constraint": "max"},
        },
        {
            "id": "count-options.max.2",
            "format": "count",
            "input": "41",
            "options": {"max": 41},
            "accepted": {"n": 41},
            "written": "41",
        },
        {
            "id": "count-options.digits.1",
            "format": "count",
            "input": "123",
            "options": {"max_digits": 2},
            "refused": {"reason": "CHARACTER", "index": 2},
        },
        {
            "id": "count-options.long.3",
            "format": "count",
            "input": "123456789",
            "options": {"max_length": 9},
            "accepted": {"n": 123456789},
            "written": "123456789",
        },
        {
            "id": "count-options.again.1",
            "format": "count",
            "input": "+42",
            "options": {"allow_plus": True, "min_length": 3, "max": 41},
            "refused": {"constraint": "max"},
        },
        {
            "id": "count-options.bad.1",
            "format": "count",
            "options": {"max_length": 65},
            "refused": {"options": True},
        },
        {
            "id": "count-options.bad.2",
            "format": "count",
            "options": {"min_length": 5, "max_length": 4},
            "refused": {"options": True},
        },
        {
            "id": "count-options.spelt.1",
            "format": "count",
            "input": "+1234",
            "options": {"allow_plus": True, "max_length": 5, "min_length": 5},
            "accepted": {"n": 1234},
            "written": "1234",
        },
        {
            "id": "count-options.spelt.2",
            "format": "count",
            "input": "+12345678",
            "options": {"allow_plus": True, "max_length": 9},
            "accepted": {"n": 12345678},
            "written": "12345678",
        },
    ],
    "count-writes": [
        {"id": "count-writes.w.1", "format": "count", "value": {"n": 5}, "written": "5"},
        {
            "id": "count-writes.w.2",
            "format": "count",
            "value": {"n": -1},
            "refused": {"reason": "NEGATIVE"},
        },
        {
            "id": "count-writes.w.3",
            "format": "count",
            "value": {"n": 123456789},
            "refused": {"constraint": "max_length", "count": 9},
        },
        {
            "id": "count-writes.w.4",
            "format": "count",
            "value": {"n": 50},
            "options": {"max": 49},
            "refused": {"constraint": "max"},
        },
        {
            "id": "count-writes.w.5",
            "format": "count",
            "value": {"n": 123},
            "options": {"max_digits": 2},
            "refused": {"reason": "CHARACTER"},
        },
        {
            "id": "count-writes.w.6",
            "format": "count",
            "value": {"n": 2147483648},
            "refused": {"reason": "RANGE"},
        },
    ],
    "words": [
        {
            "id": "words.a.1",
            "format": "word",
            "input": "abc",
            "accepted": {"word": "abc"},
            "written": "abc",
        },
        {
            "id": "words.r.1",
            "format": "word",
            "input": "abC",
            "refused": {"reason": "CHARACTER", "index": 2},
        },
        {
            "id": "words.r.2",
            "format": "word",
            "input": "",
            "refused": {"reason": "EMPTY", "index": 0},
        },
        {
            "id": "words.r.3",
            "format": "word",
            "input": "secret\u00e9",
            "refused": {"reason": "CHARACTER", "index": 6},
        },
        {"id": "words.v.1", "format": "word", "value": {"word": "hello"}, "written": "hello"},
        {
            "id": "words.v.2",
            "format": "word",
            "value": {"word": "Hidden"},
            "refused": {"reason": "CHARACTER"},
        },
    ],
    "digit-names": [
        {
            "id": "digit-names.n.1",
            "format": "digit-name",
            "options": {"digit": 3},
            "input": "",
            "accepted": "three",
        },
        {
            "id": "digit-names.n.2",
            "format": "digit-name",
            "options": {"digit": 10},
            "input": "",
            "refused": {"reason": "RANGE"},
        },
    ],
}


def _caps(cases: Mapping[str, list[dict[str, Any]]]) -> dict[str, int]:
    every = [c for family in cases.values() for c in family]
    return {
        "octets": sum("octets" in c for c in every),
        "lone_surrogates": sum(isinstance(c.get("input"), list) for c in every),
        "NEGATIVE": sum(
            "value" in c and c.get("refused", {}).get("reason") == "NEGATIVE" for c in every
        ),
        "RANGE": sum("value" in c and c.get("refused", {}).get("reason") == "RANGE" for c in every),
        "write_options": sum("value" in c and "options" in c for c in every),
        "write_reasons": sum("value" in c and "refused" in c for c in every),
        "count": sum("count" in c.get("refused", {}) for c in every),
        "words": sum(c["format"] == "word" for c in every),
    }


def readme_text(cases: Mapping[str, list[dict[str, Any]]], version: int = 3) -> str:
    """The made-up hub's README: the version, the contract's markers, and its tables."""
    caps = _caps(cases)
    families = "\n".join(
        f"| [`{name}`]({name}.json) | {len(rows)} | made up |" for name, rows in cases.items()
    )
    total = sum(len(rows) for rows in cases.values())
    capabilities = "\n".join(f"| `{name}` | {figure} | made up |" for name, figure in caps.items())
    return f"""# The made-up suite

The cases are written to version {version} of the case format.

{BEGIN}
The contract, which this made-up hub does not restate.
{END}

## The formats

| Format | Reads | `accepted` holds |
|---|---|---|
| `count` | ASCII digits | `n` |
| `word` | ASCII lower-case letters | `word` |
| `digit-name` | no text | the name |

## The writer's reasons

| Reason | Of | What is wrong |
|---|---|---|
| `NEGATIVE` | `count` | a count below zero |
| `RANGE` | `count` | a count past 2^31 - 1 |

## The writer's options

| Option | Of |
|---|---|
| `allow_plus` | `count` |

## The bounds of a run of digits

| Option | Of | Reason |
|---|---|---|
| `max_digits` | `count` | `CHARACTER` |

## The reasons

| Reason | Format | `index` |
|---|---|---|
| `CHARACTER` | `count`, `word` | that character |
| `EMPTY` | `count`, `word` | the text's length |
| `RANGE` | `count`, `digit-name` | the first digit, or none |

## The options

| Option | Of | Admits |
|---|---|---|
| `min_length`, `max_length` | `count` | a length |
| `max_digits` | `count` | digits |
| `max` | `count` | a count |
| `allow_plus` | `count` | a `+` |
| `digit` | `digit-name` | a digit |

## The names of digits

A case of `digit-name` asks the name of the digit its option `digit` sets.

## The capabilities

`words` is the hub's own: a case of the format `word` marks it.

| Capability | Cases | A port lacks it where |
|---|---:|---|
{capabilities}

## The families

| Family | Cases | What it aims at |
|---|---:|---|
{families}
| Total | {total} | |

## The limits

| Refusal | Reads | What it holds | Bound |
|---|---|---|---|
| `RANGE` | `count` | a count | 2^31 - 1 |

| `max_length` of | Default | Ceiling |
|---|---:|---:|
| `count` | 8 | 64 |
"""


def write_hub(
    root: Path, cases: Mapping[str, list[dict[str, Any]]] | None = None, pin: str = PIN
) -> Path:
    """The made-up hub, its README and its files, as a fetch leaves one under ``root``."""
    cases = CASES if cases is None else cases
    directory = root / "conformance" / "cases"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "README.md").write_text(readme_text(cases), encoding="utf-8")
    for name, rows in cases.items():
        text = file_text(name, f"The made-up {name}.", rows)
        (directory / f"{name}.json").write_text(text, encoding="ascii")
    (root / "PIN").write_text(pin + "\n", encoding="ascii")
    return root


# -- the adapter ---------------------------------------------------------------------------------


def _int(value: Any) -> bool:
    return type(value) is int


def _answered(calls: Calls) -> tuple[Any, ...]:
    def value(*parts: Any) -> tuple[str, Any]:
        calls.append(parts)
        return ("answered", parts[0])

    return (value,)


def _through(result: Any, calls: Calls) -> Json:
    if result != ("answered", calls[0][0] if calls else None) or len(calls) != 1:
        raise AssertionError(f"the value function was called {len(calls)} times")
    return {"n": calls[0][0]}


def _count_of(result: Any) -> Json:
    if type(result) is not Count:
        raise AssertionError(f"a {type(result).__name__}")
    return {"n": result.n}


def _make_count(options: Options | None, callers: Any) -> CountFormat:
    given = dict(options or {})
    if callers is not None:
        given |= {"read_refusal": callers.read, "write_refusal": callers.write}
    return CountFormat(**given)


def _handed(side: str, method: str, handed: Mapping[str, Any]) -> PortRefusal:
    if method == "syntax":
        return PortRefusal("syntax", handed["reason"], index=handed["index"])
    if method == "length":
        return PortRefusal(
            "constraint", handed["constraint"], count=handed["count"], bound=handed["bound"]
        )
    if method == "bound":
        return PortRefusal("constraint", handed["constraint"], bound=handed["bound"])
    if method == "limit":
        return PortRefusal("limit", handed["limit"], index=handed["index"], bound=handed["bound"])
    if method == "found":
        return PortRefusal("constraint", handed["constraint"], figures={"found": handed["found"]})
    return PortRefusal("unwritable", handed["reason"])


def _refusal(thrown: BaseException) -> PortRefusal | None:
    if isinstance(thrown, MadeSyntaxError):
        return PortRefusal("syntax", thrown.reason, index=thrown.index)
    if isinstance(thrown, MadeConstraintError):
        figures: dict[str, Any] = (
            {} if thrown.inclusive is None else {"inclusive": thrown.inclusive}
        )
        figures |= {} if thrown.found is None else {"found": thrown.found}
        return PortRefusal(
            "constraint", thrown.constraint, count=thrown.count, bound=thrown.bound, figures=figures
        )
    if isinstance(thrown, MadeLimitError):
        return PortRefusal(
            "limit", thrown.limit, index=thrown.index, count=thrown.count, bound=thrown.bound
        )
    if isinstance(thrown, MadeTextError):
        return PortRefusal("unwritable", thrown.reason)
    return None


def _digit_name(case: Case) -> list[str]:
    digit = (case.options or {}).get("digit")
    answer = recorded(digit_name, digit)
    if case.refused is not None:
        if type(answer) is not Unnamed:
            return [f"digit_name answered {answer!a}, expected a refusal as data"]
        if answer.reason != case.refused.get("reason"):
            return [f"digit_name answered the reason {answer.reason}"]
        return []
    if answer != case.accepted:
        return [f"digit_name answered {answer!a}, expected {case.accepted!a}"]
    return []


def _bound_of(value: Any) -> bool:
    """Whether an option is ``max`` as an object: its figure and whether it is admitted."""
    return (
        isinstance(value, dict)
        and value.keys() == {"n", "inclusive"}
        and _int(value["n"])
        and type(value["inclusive"]) is bool
    )


def parity_figures(case: Case, side: str, caller: bool) -> dict[str, Any]:
    """The figure a refusal for ``parity`` carries, alike on each side and to the caller's: the
    last digit of the count the case's text or value holds, which no figure of the option gives."""
    if isinstance(case.value, Mapping):
        return {"found": case.value["n"] % 10}
    text = case.input if case.input is not None else (case.octets or b"").decode("ascii")
    return {"found": int(text) % 10}


def _max_figures(value: Any, side: str, caller: bool) -> dict[str, Any]:
    """The figures a refusal for ``max`` set as an object carries: the caller's is handed the
    bound; the library's read carries the bound and whether it is admitted, and its write none."""
    if caller:
        return {"bound": value["n"]}
    return {"bound": value["n"], "inclusive": value["inclusive"]} if side == "read" else {}


COUNT_LISTING = Listing(
    options={
        "min_length": _int,
        "max_length": _int,
        "max_digits": _int,
        "max": lambda v: _int(v) or _bound_of(v),
        "allow_plus": lambda v: type(v) is bool,
    },
    reasons={"CHARACTER": True, "EMPTY": True, "RANGE": True},
    constraints=frozenset({"min_length", "max_length", "max"}),
    value=lambda v: isinstance(v, dict) and v.keys() == {"n"} and _int(v["n"]),
    defaults=frozenset({"max_length"}),
    writes=True,
    writes_value=True,
    text_constraints=frozenset({"min_length", "max_length"}),
    writer_reasons=frozenset({"NEGATIVE", "RANGE"}),
    writer_options=frozenset({"allow_plus"}),
    limits=frozenset({"RANGE"}),
    digit_bounds={"max_digits": "CHARACTER"},
)


def _digit_reader(case: Case) -> DigitReader | None:
    """The second reader, of the cases of no option alone, which it reads as the standard does."""
    return DigitReader() if case.options is None else None


def count_format(**changes: Any) -> FormatAdapter:
    """The adapter's format ``count``, with ``changes`` in place of some of its statements."""
    made = FormatAdapter(
        listing=COUNT_LISTING,
        factory="CountFormat",
        make=_make_count,
        reads=(
            Read("read", "raising", answer=lambda v, c: _count_of(v)),
            Read("try_read", "quiet", answer=lambda v, c: _count_of(v)),
            Read("is_valid", "whether"),
            Read("read_value", "raising", _answered, answer=_through, handed=Handed(1)),
            Read(
                "read_int",
                "raising",
                answer=lambda v, c: {"n": v} if type(v) is int else {"n": None},
            ),
            Read(
                "read_str",
                "raising",
                answer=lambda v, c: v if type(v) is str else None,
                expected=lambda a, t: t,
            ),
            Read(
                "read_end",
                "raising",
                answer=lambda v, c: {"n": v},
                expected=lambda a, t: {"n": len(t)},
                indexes=("n",),
            ),
            Read(
                "read_digits",
                "raising",
                answer=lambda v, c: v if type(v) is str else None,
                expected=lambda a, t: t,
                reader=("DigitReader", _digit_reader),
            ),
        ),
        writes=(
            Write("write", lambda f, h: None if h is None else (h,), "is_writable"),
            Write("write_value", lambda f, h: (f["n"],), "is_writable_value"),
        ),
        write_text=WriteText("write_str", "is_writable_str", ranged=True),
        standard=("STANDARD", CountFormat.STANDARD),
        protocols=(CountFormat.ReadRefusal, CountFormat.WriteRefusal),
        handed=_handed,
        options_refusal=(ValueError, TypeError),
        value=lambda f: Count(f["n"]) if 0 <= f["n"] <= RANGE else None,
        fields=_count_of,
        digit_run=lambda option, text, options: len(text) if option == "max_digits" else None,
        option_figures={"max": _max_figures},
        refusal_class={
            "syntax": MadeSyntaxError,
            "constraint": MadeConstraintError,
            "limit": MadeLimitError,
            "unwritable": MadeTextError,
        },
        value_texts=lambda case, fields: [],
        spelling=lambda case, fields: str(fields["n"]) if fields["n"] >= 0 else None,
        unasked={
            "ReadRefusal": "the protocol of the reader's caller refusal",
            "WriteRefusal": "the same",
            "STANDARD": "asked as the format of no option",
            "read_count": "the same as read, asked in its place by a test of a format with none",
            "read_places": "asked by a test of an answer that is a list of places",
            "write_whole": "asked by a test of a write that takes no range",
            "read_through": "asked by a test of what a value function is handed",
        },
    )
    return FormatAdapter(**{**made.__dict__, **changes})


def word_format(**changes: Any) -> FormatAdapter:
    def word_of(result: Any) -> Json:
        if type(result) is not Word:
            raise AssertionError(f"a {type(result).__name__}")
        return {"word": result.word}

    def why(answer: Any) -> PortRefusal | None:
        return PortRefusal("syntax", answer.reason, index=answer.index)

    made = FormatAdapter(
        listing=Listing(
            options={},
            reasons={"CHARACTER": True, "EMPTY": True},
            constraints=frozenset(),
            value=lambda v: (
                isinstance(v, dict) and v.keys() == {"word"} and isinstance(v["word"], str)
            ),
            writes=True,
            writes_value=True,
        ),
        factory="WordFormat",
        make=lambda options, callers: WordFormat(),
        refusal_class={"syntax": WordSyntaxError},
        hidden_parts=lambda case: [(case.input or "")[:2]],
        reads=(
            Read("read", "raising", answer=lambda v, c: word_of(v)),
            Read("why", "refusal", refusal=why),
            Read("is_valid", "whether"),
        ),
        writes=(Write("write_value", lambda f, h: (f["word"],), "is_writable_value"),),
        standard=("STANDARD", WordFormat.STANDARD),
        fields=word_of,
        value_read="read",
        unasked={"STANDARD": "asked as the format of no option"},
    )
    return FormatAdapter(**{**made.__dict__, **changes})


def name_format(**changes: Any) -> FormatAdapter:
    made = FormatAdapter(
        listing=Listing(
            options={"digit": _int},
            reasons={"RANGE": False},
            constraints=frozenset(),
            value=lambda v: isinstance(v, str),
            reads_text=False,
        ),
        factory="digit_name",
        make=lambda options, callers: digit_name,
        refusal_class={},
        reads=(),
        reads_octets=False,
        more=_digit_name,
        more_required=lambda case: ["digit_name"],
    )
    return FormatAdapter(**{**made.__dict__, **changes})


def adapter(root: Path, **changes: Any) -> Adapter:
    """The made-up library's adapter, its hub at ``root``, with ``changes`` in place of some of
    its statements."""
    made = Adapter(
        hub="ltr8-made-up",
        pin=PIN,
        root=root,
        formats={"count": count_format(), "word": word_format(), "digit-name": name_format()},
        counts=Counts(run=0, skipped={}, asked={}),
        package=sys.modules[__name__],
        set_aside={
            "Count": "a value",
            "Word": "a value",
            "WordRefusal": "a refusal as data",
            "Unnamed": "a refusal as data",
            "MadeError": "the base of the refusals",
        },
        refusal_classes={
            "syntax": (MadeSyntaxError, WordSyntaxError, Leaky, Shown),
            "constraint": (MadeConstraintError,),
            "limit": (MadeLimitError,),
            "unwritable": (MadeTextError,),
        },
        refusal=_refusal,
        refusal_fields={
            "reason": "name",
            "index": "figure",
            "constraint": "name",
            "bound": "bound",
            "count": "figure",
            "limit": "name",
            "shown": "words",
            "again": "words",
            "label": "name",
            "ceiling": "bound",
            "inclusive": "figure",
            "found": "figure",
        },
        own={"words": lambda case: case.format == "word"},
        differences={
            "count-reads.differs.1": Difference(
                "the made-up library reads a leading zero", {"accepted": {"n": 7}, "written": "7"}
            )
        },
        untabled={},
        uncased={"word": {}},
        sections={
            "The formats": "its table of the formats, read for their names",
            "The reasons": "its table of the reasons, read and held to the listing",
            "The options": "its table of the options, read and held to the listing",
            "The names of digits": {"digit_name": 2},
        },
    )
    return Adapter(**{**made.__dict__, **changes})
