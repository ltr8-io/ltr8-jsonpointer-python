"""
The project's conformance suite, the hub's ``conformance/cases/`` at the commit ``SUITE_PIN`` names,
which ``scripts/fetch-suite.sh`` brings into ``.suite/``.

``run_suite`` asks every case of a suite of the library and reports what it asked and what failed.
The test of the real suite and the tests that plant a wrong answer both go through it. A suite that
is not fetched, or is of another commit, fails. ``LTR8_HUB_JSONPOINTER`` names a checkout of the hub
to read in place of ``.suite/``, so that a change of the suite is tried before the pin moves, and a
copy with wrong answers planted in it is shown to fail.
"""

import ast
import os
import re
from collections import Counter
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field, replace
from functools import cache, partial
from pathlib import Path
from typing import Any

import pytest

from ltr8.jsonpointer import (
    JsonPointer,
    JsonPointerConstraintError,
    JsonPointerFormat,
    JsonPointerSyntaxError,
    JsonPointerTextError,
    array_index,
    is_after_last,
    is_array_index,
)
from tests import FRAGMENT, LONE, STANDARD
from tests.suite_reader import (
    Accepted,
    Broken,
    Case,
    Family,
    Format,
    NoParser,
    Refused,
    Shape,
    Written,
    read_suite,
)

ROOT = Path(__file__).resolve().parent.parent

# The cases of each file at the commit pinned, from the hub's table of the families, so that a
# moved pin shows what it brings.
FAMILIES = {
    "array-index.json": 167,
    "beyond-ascii.json": 508,
    "choice-array-index-bound.json": 16,
    "choice-fragment-input.json": 16,
    "choice-length-limit.json": 185,
    "choice-lone-surrogates.json": 60,
    "escapes.json": 156,
    "first-fault.json": 176,
    "fragment-escapes.json": 156,
    "fragment-grammar.json": 282,
    "fragment-spellings.json": 192,
    "grammar.json": 424,
    "host-patterns.json": 48,
    "module-tables.json": 141,
    "octets.json": 421,
    "percent-utf8.json": 283,
    "rfc-examples.json": 50,
    "sampled.json": 300,
    "writes.json": 322,
}
TOTAL = 3_903
SKIPPED = 0
# What the hub's README lists under The capabilities, by the number of cases that mark each.
CAPABILITIES = {"octets": 522, "lone_surrogates": 122, "ENCODING": 16}
# The port reads a ``str`` and octets, so it has ``octets``. A ``str`` holds a lone surrogate, so it
# has that, and a token to write that holds one is refused, so it has the writer's ``ENCODING``. It
# lacks nothing, and skips no case.
DECLARED: frozenset[str] = frozenset()
# The cases that state an option below 0, which an unsigned type could not hold. This port holds
# them, and refuses each.
BELOW_ZERO = 4
OPTIONS_REFUSED = 14
FORMATS_OF_THE_SUITE = {"pointer": 1_827, "fragment": 1_774, "array-index": 302}
# The greatest bound of each form, which writes a value whatever its length, and the default, which
# a case that sets no maximum is held to: the hub's README, The length of a text.
WIDEST = {"text": 8192, "fragment": 65536}
DEFAULT = {"text": 1024, "fragment": 8192}
# The cases read and accepted, which the writer is asked of, and the fragments among them.
ACCEPTED = 1_120
ACCEPTED_FRAGMENTS = 596

# What the hub's README says of the formats.

_LARGEST = 2**53 - 1


def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_token(value: Any) -> bool:
    # A token is a string, or the code points of one that holds a lone surrogate.
    if isinstance(value, str):
        return not any(0xD800 <= ord(c) < 0xE000 for c in value)
    return (
        isinstance(value, list)
        and all(type(c) is int and 0 <= c <= 0x10FFFF for c in value)
        and any(0xD800 <= c < 0xE000 for c in value)
    )


def _is_tokens(value: Any) -> bool:
    return isinstance(value, list) and all(map(_is_token, value))


def _is_answer(value: Any) -> bool:
    if not isinstance(value, dict) or not {"array_index", "after_last"} <= value.keys():
        return False
    if value.keys() - {"array_index", "after_last", "value"}:
        return False
    if type(value["array_index"]) is not bool or type(value["after_last"]) is not bool:
        return False
    if "value" not in value:
        return True
    return value["array_index"] and _is_int(value["value"]) and 0 <= value["value"] <= _LARGEST


_OPTIONS: dict[str, Shape] = {"min_length": _is_int, "max_length": _is_int}
_LENGTHS = frozenset(_OPTIONS)

FORMATS = {
    "pointer": Format(
        _is_tokens,
        _OPTIONS,
        {"ENCODING": True, "START": True, "ESCAPE": True},
        _LENGTHS,
        frozenset({"max_length"}),
        writes=True,
    ),
    "fragment": Format(
        _is_tokens,
        _OPTIONS,
        {"CHARACTER": True, "PERCENT": True, "ENCODING": True, "START": True, "ESCAPE": True},
        _LENGTHS,
        frozenset({"max_length"}),
        writes=True,
    ),
    "array-index": Format(_is_answer),
}

# What the library answers, as the suite states it.

Read = Callable[..., Any]
Text = str | bytes


def _form(case: Case) -> Any:
    return "fragment" if case.format == "fragment" else "text"


def _format(case: Case, options: Mapping[str, int] | None = None) -> JsonPointerFormat:
    """The format of the case's form, made with its options or with those given."""
    return JsonPointerFormat(form=_form(case), **(case.options if options is None else options))


Bounds = Mapping[str, int]


def _bounds(form: str, options: Mapping[str, int]) -> Bounds:
    """The bound a length refusal names, by its constraint: the option given, or the default."""
    return {
        "MIN_LENGTH": options.get("min_length", 0),
        "MAX_LENGTH": options.get("max_length", DEFAULT[form]),
    }


class _Told(Exception):
    """What ``_TELLING`` answers: all a read's refusal was handed, to be held to the read."""

    def __init__(self, *handed: Any) -> None:
        super().__init__()
        self.handed = handed


class _Telling:
    """A read refusal of the caller's, which answers all it is handed."""

    def syntax(self, *handed: Any) -> Exception:
        return _Told("syntax", *handed)

    def length(self, *handed: Any) -> Exception:
        return _Told("length", *handed)


_TELLING = _Telling()


_NO_TOKENS: tuple[str, ...] = ()


def _collect(tokens: tuple[str, ...], token: str) -> tuple[str, ...]:
    return (*tokens, token)


def _reads(case: Case) -> Iterator[tuple[str, Read, Read, Read]]:
    """
    Each read the library has for the case's format, made with its options: its name, the read that
    raises, the one that answers None, and the one that answers whether. A case that sets no option
    is asked of the format of no option and of one made with none. Each format is asked through
    every read it has: to a pointer, through a fold, and of the text as given, each of the last two
    made to answer a pointer so that one judgement holds them all.
    """
    made = [_format(case)]
    if not case.options:
        made.insert(0, FRAGMENT if _form(case) == "fragment" else STANDARD)
    for number, fmt in enumerate(made):
        name = "format" if number == len(made) - 1 else "constant"
        yield (
            f"{name}.read",
            fmt.read,
            fmt.try_read,
            fmt.is_valid,
        )
        yield f"{name}.read_value", *_through_fold(fmt)
        yield f"{name}.read_str", *_through_str(fmt)
    yield (
        "telling.read",
        *_through_telling(
            JsonPointerFormat(form=_form(case), read_refusal=_TELLING, **case.options)
        ),
    )


def _through_telling(fmt: JsonPointerFormat) -> tuple[Read, Read, Read]:
    """
    The read of a format whose refusal is the caller's: what it was handed is held to the read,
    the very text, the range held to it and the format, and made the library's refusal of the
    same figures, so that one judgement holds them all.
    """

    def read(text: Text | bytearray | memoryview, pos: int, endpos: int) -> JsonPointer:
        try:
            return fmt.read(text, pos, endpos)
        except _Told as told:
            kind, given, start, end, by, *why = told.handed
            size = len(text) if not isinstance(text, memoryview) else text.nbytes
            held = (min(max(pos, 0), size), max(min(endpos, size), min(max(pos, 0), size)))
            if given is not text or (start, end) != held or by is not fmt:
                raise AssertionError(f"the refusal was handed {start}, {end}, not {held}") from None
            if kind == "syntax":
                reason, index = why
                raise JsonPointerSyntaxError("told", reason, index) from None
            constraint, count, bound = why
            raise JsonPointerConstraintError("told", constraint, bound, count) from None

    return read, fmt.try_read, fmt.is_valid


def _through_fold(fmt: JsonPointerFormat) -> tuple[Read, Read, Read]:
    def read(text: Text, pos: int, endpos: int) -> JsonPointer:
        tokens = fmt.read_value(text, _collect, _NO_TOKENS, pos, endpos)
        return JsonPointer(tokens)

    def attempt(text: Text, pos: int, endpos: int) -> JsonPointer | None:
        tokens = fmt.try_read_value(text, _collect, _NO_TOKENS, pos, endpos)
        return None if tokens is None else JsonPointer(tokens)

    return read, attempt, fmt.is_valid


def _through_str(fmt: JsonPointerFormat) -> tuple[Read, Read, Read]:
    """The read of the text as given, which answers the range read, as a ``str``."""

    def given(text: Text, pos: int, endpos: int, read: str | None) -> JsonPointer | None:
        if read is None:
            return None
        part = text[max(pos, 0) : endpos]
        expected = (
            part
            if isinstance(part, str)
            else bytes(part).decode("ascii" if fmt.form == "fragment" else "utf-8")
        )
        if read != expected or type(read) is not str:
            raise AssertionError(f"read_str answered {read!a}, and not the text as given")
        return fmt.read(text, pos, endpos)

    def read(text: Text, pos: int, endpos: int) -> JsonPointer | None:
        return given(text, pos, endpos, fmt.read_str(text, pos, endpos))

    def attempt(text: Text, pos: int, endpos: int) -> JsonPointer | None:
        return given(text, pos, endpos, fmt.try_read_str(text, pos, endpos))

    return read, attempt, fmt.is_valid


# A case is asked of its text alone, and of its text in a larger one whose characters on either side
# would change the answer if they were read, and whose length in UTF-8 is not its length. Octets
# stand among octets of the same, and one that is no UTF-8 in place of the lone surrogate.
_BEFORE = {"pointer": "\U000000e9~/", "fragment": "\U000000e9#%"}
_AFTER = {"pointer": f"~\U0001f600{LONE}", "fragment": "%4\U0001f600#"}
_BEFORE_OCTETS = {name: text.encode() for name, text in _BEFORE.items()}
_AFTER_OCTETS = {
    "pointer": "~\U0001f600".encode() + b"\xff",
    "fragment": _AFTER["fragment"].encode(),
}

# How many cases were asked the writer, for the test that counts them.
WRITTEN: Counter[str] = Counter()


def _tokens(value: list[Any]) -> list[str]:
    return ["".join(map(chr, token)) if isinstance(token, list) else token for token in value]


def judge(case: Case) -> list[str]:
    """What the library answers that the case does not state, a line for each entry point."""
    failures = _judge_kind(case)
    if failures is not None:
        return failures
    text: Text
    if case.text is not None:
        text = case.text
    elif case.octets is not None:
        text = case.octets
    else:
        raise AssertionError(f"{case.id} has no text")
    failures = _judge_text(case, text)
    if isinstance(case.outcome, Accepted):
        failures += _judge_accepted(case, case.outcome)
    return failures


def _judge_kind(case: Case) -> list[str] | None:
    """What a case answers that asks no read of a text: the options, a token or a value."""
    if isinstance(case.outcome, NoParser):
        try:
            _format(case)
        except ValueError:
            return []
        except Exception as error:  # whatever else is raised fails the case, and not the run
            return [f"options: the options raise {error!r}, and not a ValueError"]
        return ["options: the options make a format"]
    if case.format == "array-index":
        return _judge_token(case)
    if isinstance(case.outcome, Written):
        return _judge_value(case)
    return None


def _judge_text(case: Case, text: Text) -> list[str]:  # noqa: PLR0912 -- each read of the text
    """
    Every read of the text, whole, in a larger one, quiet, the check, and of its UTF-8 whole and
    in larger octets, and the write of the text as given.
    """
    failures: list[str] = []
    wanted = _expected(case, 0)
    bounds = _bounds(_form(case), case.options)
    larger: Text
    if isinstance(text, str):
        before, after = _BEFORE[case.format], _AFTER[case.format]
        larger, start = before + text + after, len(before)
    else:
        octets_before, octets_after = _BEFORE_OCTETS[case.format], _AFTER_OCTETS[case.format]
        larger, start = octets_before + text + octets_after, len(octets_before)
    expected = _expected(case, start)
    quiet = wanted if wanted[0] == "read" else ("read", None)
    quiet_range = expected if expected[0] == "read" else ("read", None)
    for name, read, attempt, valid in _reads(case):
        answer = _answer(read, text, 0, len(text), bounds)
        if answer != wanted:
            failures.append(f"read: {name}: {answer}, and not {wanted}")
        answer = _answer(read, larger, start, start + len(text), bounds)
        if answer != expected:
            failures.append(f"range: {name} in a larger text: {answer}, and not {expected}")
        tried = _answer(attempt, text, 0, len(text), bounds, raising=False)
        if tried != quiet:
            failures.append(f"try: {name}, the read that answers None: {tried}")
        tried = _answer(attempt, larger, start, start + len(text), bounds, raising=False)
        if tried != quiet_range:
            failures.append(f"try: {name}, the read that answers None, of a range: {tried}")
        if valid(text, 0, len(text)) is not (wanted[0] == "read"):
            failures.append(f"valid: is_valid of {name}: {wanted[0] != 'read'}")
        if valid(larger, start, start + len(text)) is not (wanted[0] == "read"):
            failures.append(f"valid: is_valid of {name}, of a range: {wanted[0] != 'read'}")
        if isinstance(text, str) and not _holds_a_lone_surrogate(text):
            # The text's UTF-8 is read as the text is, an index counting its octets: whole, as a
            # ``bytearray``, and in larger octets, as a ``memoryview``.
            octets = text.encode()
            answer = _answer(read, bytearray(octets), 0, len(octets), bounds)
            converted = _in_octets(wanted, text)
            if answer != converted:
                failures.append(f"octets: {name} of the UTF-8: {answer}, and not {converted}")
            head, tail = _BEFORE_OCTETS[case.format], _AFTER_OCTETS[case.format]
            view = memoryview(head + octets + tail)
            answer = _answer(read, view, len(head), len(head) + len(octets), bounds)
            moved = _in_octets(wanted, text, len(head))
            if answer != moved:
                failures.append(
                    f"octets: {name} of the UTF-8 in larger octets: {answer}, not {moved}"
                )
    if isinstance(text, str):
        failures += _judge_given(case, text, wanted, bounds)
    return failures


def _judge_given(case: Case, text: str, wanted: tuple[object, ...], bounds: Bounds) -> list[str]:
    """
    The text written as given, under the case's options: the text itself where it is read, and
    otherwise refused as the read refuses it, a length's count of the text's code points and its
    bound exactly; by the library's refusal, and by a caller's, which is handed the same figures.
    """
    failures = []
    expected = ("given", text) if wanted[0] == "read" else wanted
    fmt = _format(case)
    handing = JsonPointerFormat(form=_form(case), write_refusal=_HANDING, **case.options)
    for name, writer in (("write_str", fmt), ("write_str, handing", handing)):
        answer = _write_answer(partial(writer.write_str, text), writer, len(text), bounds, text)
        if answer != expected:
            failures.append(f"given: {name}: {answer}, and not {expected}")
        if writer.is_writable_str(text) is not (wanted[0] == "read"):
            failures.append(f"given: is_writable_str is {wanted[0] != 'read'}")
    return failures


def _holds_a_lone_surrogate(text: str) -> bool:
    return any(0xD800 <= ord(c) < 0xE000 for c in text)


def _in_octets(answer: tuple[object, ...], text: str, start: int = 0) -> tuple[object, ...]:
    """
    An answer whose index counts code points, with that index counting the text's octets, from a
    start of octets before the text.
    """
    if answer[0] == "refused" and isinstance(answer[2], int):
        return (*answer[:2], start + len(text[: answer[2]].encode()))
    return answer


def _judge_accepted(case: Case, accepted: Accepted) -> list[str]:  # noqa: PLR0912 -- each write
    WRITTEN[case.id] += 1
    fragment = case.format == "fragment"
    tokens = _tokens(accepted.value)
    pointer = JsonPointer(tokens)
    failures = []
    if pointer.tokens != tuple(tokens):
        failures.append(f"tokens: {pointer.tokens}, and not {tokens}")
    written = pointer.fragment() if fragment else str(pointer)
    if written != accepted.written:
        failures.append(f"written: {written!a}, and not {accepted.written!a}")
    # The format writes, under the case's maximum and no minimum, which judges the text read and
    # not the one spelling a write chooses: the pointer and its tokens alike.
    limit = {"max_length": case.options["max_length"]} if "max_length" in case.options else {}
    writer = _format(case, limit)
    writes: list[tuple[str, Callable[[], str]]] = [
        ("write", lambda: writer.write(pointer)),
        ("write_value", lambda: writer.write_value(tokens)),
    ]
    for name, write in writes:
        try:
            by_format: object = write()
        except Exception as error:  # whatever else is raised fails the case, and not the run
            by_format = error
        if by_format != accepted.written:
            failures.append(f"written: {name}: {by_format!a}, and not {accepted.written!a}")
    # The text written is read again, under the case's maximum and no minimum.
    reread = writer.try_read(accepted.written or "")
    if reread != pointer:
        failures.append(f"again: the written text is read as {reread!r}")
    # And the format of all the case's options writes it, or refuses it as its read refuses the
    # text written, a length's count and bound exactly.
    failures += _held("held", _form(case), case.options, pointer, tokens, accepted.written or "")
    if case.text is not None:
        failures += _rule(case, accepted.written or "")
    if tokens:
        parent = pointer.parent
        if parent is None or parent.tokens != tuple(tokens[:-1]):
            failures.append(f"parent: {parent!r}")
        elif str(parent) != str(JsonPointer(tokens[:-1])) or parent.child(tokens[-1]) != pointer:
            failures.append("parent: the parent's child is not the pointer")
    if str(JsonPointer()) != "" or JsonPointer().tokens != ():
        failures.append("empty: the pointer of no token has text")
    if fragment:
        read = _format(case).try_read(case.text if case.text is not None else case.octets or b"")
        if read != pointer:
            failures.append(f"fragment: the read is {read!r}")
    return failures


def _judge_value(case: Case) -> list[str]:
    assert isinstance(case.outcome, Written)
    # A case of a value holds no options, and the suite's writer is held to no length: the format
    # of the greatest bound writes it. The format of no option writes it where its text is within
    # the default maximum, and refuses it otherwise, the count and the bound exactly, since a write
    # is held to the format's bounds.
    tokens = _tokens(case.value)
    widest = _format(case, {"max_length": WIDEST[_form(case)]})
    try:
        pointer = JsonPointer(tokens)
        written = {
            "write_value": widest.write_value(tokens),
            "write": widest.write(pointer),
            "the pointer's own": pointer.fragment() if _form(case) == "fragment" else str(pointer),
        }
        writable = widest.is_writable_value(tokens) and widest.is_writable(pointer)
    except Exception as error:  # whatever else is raised fails the case, and not the run
        return [f"value: raised {error!r}, and the case writes {case.outcome.text!a}"]
    failures = [
        f"value: {name}: {text!a}" for name, text in written.items() if text != case.outcome.text
    ]
    failures += _held("value", _form(case), {}, pointer, tokens, case.outcome.text)
    return failures if writable else [*failures, "value: is_writable answers False"]


class _Handed(Exception):
    """What ``_HANDING`` answers: all a write's refusal was handed."""

    def __init__(self, kind: str, *handed: Any) -> None:
        super().__init__()
        self.kind = kind
        self.handed = handed


class _Handing:
    """A write refusal of the caller's, which answers all it is handed."""

    def syntax(self, *handed: Any) -> Exception:
        return _Handed("syntax", *handed)

    def length(self, *handed: Any) -> Exception:
        return _Handed("length", *handed)

    def unwritable(self, *handed: Any) -> Exception:
        return _Handed("unwritable", *handed)


_HANDING = _Handing()


def _write_answer(  # noqa: PLR0911 -- an answer for each kind of thing a write can give
    write: Callable[[], object],
    fmt: JsonPointerFormat,
    count: int,
    bounds: Bounds,
    given: str | None = None,
) -> tuple[object, ...]:
    """
    What a write answers, made one with what a read answers: the text it wrote, a syntax refusal's
    reason and index, or a length's constraint, its count and its bound held exactly to ``count``
    and to ``bounds``. A caller's refusal is held to be handed the format that refused, and of a
    length no text, and of a syntax refusal the very text ``given``.
    """
    try:
        answer = write()
    except _Handed as handed:
        if handed.kind == "syntax":
            text, by, reason, index = handed.handed
            if text is not given or by is not fmt:
                return ("raised", "the refusal was handed another text or another format")
            return ("refused", reason, index)
        if handed.kind != "length" or len(handed.handed) != 4 or handed.handed[0] is not fmt:
            return ("raised", f"the refusal's {handed.kind} was handed {len(handed.handed)}")
        _, constraint, given, bound = handed.handed
        return _length_answer(constraint, given, bound, count, bounds)
    except JsonPointerSyntaxError as error:
        return ("refused", error.reason, error.index)
    except JsonPointerConstraintError as error:
        if type(error) is not JsonPointerConstraintError:
            return ("raised", repr(error))
        return _length_answer(error.constraint, error.count, error.bound, count, bounds)
    except Exception as error:  # whatever else is raised fails the case, and not the run
        return ("raised", repr(error))
    if type(answer) is not str:
        return ("raised", f"{type(answer).__name__} is no str")
    return ("given", answer)


def _length_answer(
    constraint: str, count: object, bound: object, wanted: int, bounds: Bounds
) -> tuple[object, ...]:
    if count != wanted or type(count) is not int:
        return ("raised", f"a count of {count!r}, where the text is of {wanted}")
    if bound != bounds[constraint] or type(bound) is not int:
        return ("raised", f"a bound of {bound!r}, where the {constraint} is {bounds[constraint]}")
    return ("broken", constraint)


def _held(  # noqa: PLR0913, PLR0917 -- what is written, of what, and how
    prefix: str,
    form: str,
    options: Mapping[str, int],
    pointer: JsonPointer,
    tokens: list[str],
    expected: str,
) -> list[str]:
    """
    The writes of the pointer, of its tokens and of the text written as given, by the format of
    ``options``: ``expected`` where its length is within them, and otherwise refused for the bound
    it breaks, the count its code points, by the library's refusal and by a caller's, and each
    check false. The bounds are the case's, or the default.
    """
    bounds = _bounds(form, options)
    count = len(expected)
    if count < bounds["MIN_LENGTH"]:
        wanted: tuple[object, ...] = ("broken", "MIN_LENGTH")
    elif count > bounds["MAX_LENGTH"]:
        wanted = ("broken", "MAX_LENGTH")
    else:
        wanted = ("given", expected)
    given: dict[str, Any] = {"form": form, **options}
    plain = JsonPointerFormat(**given) if options else FRAGMENT if form == "fragment" else STANDARD
    handing = JsonPointerFormat(**given, write_refusal=_HANDING)
    failures = []
    for fmt in (plain, handing):
        writes = {
            "write": (partial(fmt.write, pointer), partial(fmt.is_writable, pointer)),
            "write_value": (
                partial(fmt.write_value, tokens),
                partial(fmt.is_writable_value, tokens),
            ),
            "write_str": (partial(fmt.write_str, expected), partial(fmt.is_writable_str, expected)),
        }
        whose = "a caller's refusal" if fmt is handing else "the library's"
        for name, (write, check) in writes.items():
            answer = _write_answer(write, fmt, count, bounds, expected)
            if answer != wanted:
                failures.append(f"{prefix}: {name}, {whose}: {answer}, and not {wanted}")
            if check() is not (wanted[0] == "given"):
                failures.append(f"{prefix}: the check of {name} is {wanted[0] != 'given'}")
    return failures


def _rule(case: Case, written: str) -> list[str]:
    """
    The write rule: the pointer read of the text is one the format writes, save where a fragment's
    fewest escapes, ``written``, are fewer code points than the ``min_length`` given, though the
    text is not.
    """
    assert case.text is not None
    fmt = _format(case)
    read = fmt.try_read(case.text)
    if read is None or fmt.is_writable(read):
        return []
    least = case.options.get("min_length", 0)
    if case.format == "fragment" and len(written) < least <= len(case.text):
        return []
    return ["rule: the pointer read is not writable, and no fragment's min_length accounts for it"]


def _judge_value_refused(case: Case) -> list[str]:
    # A case of a token to write that is refused: the verdict alone. The format's write of the
    # tokens refuses them as unwritable, a ``JsonPointerTextError`` and no refusal of a text, and
    # the pointer's own making refuses them with a plain ``ValueError``.
    tokens = _tokens(case.value)
    fmt = _format(case)
    failures = []
    try:
        fmt.write_value(tokens)
    except JsonPointerTextError as error:
        # The type names one reason, and the error is held to it whatever the type says.
        reason: str = error.reason
        if reason != "LONE_SURROGATE":
            failures.append(f"value: write_value refused for {reason}")
    except Exception as error:  # whatever else is raised fails the case, and not the run
        failures.append(f"value: write_value raised {error!r}")
    else:
        failures.append("value: write_value wrote tokens that are refused")
    if fmt.is_writable_value(tokens):
        failures.append("value: is_writable_value answers True")
    try:
        JsonPointer(tokens)
    except ValueError as error:
        if type(error) is not ValueError:
            failures.append(f"value: {error!r}")
    except Exception as error:  # whatever else is raised fails the case, and not the run
        failures.append(f"value: raised {error!r}")
    else:
        failures.append("value: a pointer was made of tokens that are refused")
    return failures


def _judge_token(case: Case) -> list[str]:
    if case.text is None or not isinstance(case.outcome, Accepted):
        raise AssertionError(f"{case.id} is no question of a token")
    stated = case.outcome.value
    answers = {
        "array_index": is_array_index(case.text),
        "value": array_index(case.text),
        "after_last": is_after_last(case.text),
    }
    wanted = {
        "array_index": stated["array_index"],
        "value": stated.get("value"),
        "after_last": stated["after_last"],
    }
    # A value is an ``int`` and not a ``bool``, which would equal 0 and 1.
    return [
        f"token: {name} is {answers[name]!r}, and not {wanted[name]!r}"
        for name in wanted
        if answers[name] != wanted[name] or type(answers[name]) is not type(wanted[name])
    ]


def _expected(case: Case, start: int) -> tuple[object, ...]:
    match case.outcome:
        case Refused(reason, index):
            return ("refused", reason, None if index is None else index + start)
        case Broken(constraint):
            # The suite names the option as the port takes it, and the port names it as a reason is.
            return ("broken", constraint.upper())
        case Accepted(value):
            return ("read", tuple(_tokens(value)))
    raise AssertionError(f"{case.id} states no answer to a read")


def _code_points(text: Text | bytearray | memoryview, pos: int, endpos: int) -> int:
    """The code points of the range, as a length refusal counts them: of octets, each ill-formed
    part of the UTF-8 one, as Python's decoder replaces each with one U+FFFD."""
    whole = text if isinstance(text, str) else bytes(text)
    part = whole[max(pos, 0) : max(endpos, 0)]
    return len(part) if isinstance(part, str) else len(part.decode("utf-8", "replace"))


def _answer(  # noqa: PLR0911, PLR0913 -- an answer for each kind of thing a read can give
    read: Read,
    text: Text | bytearray | memoryview,
    pos: int,
    endpos: int,
    bounds: Bounds,
    *,
    raising: bool = True,
) -> tuple[object, ...]:
    """
    What a read answers: its tokens, a syntax refusal's reason and index, or a length's constraint,
    its count the code points of the range and its bound the case's, each held exactly.
    """
    try:
        answer = read(text, pos, endpos)
    except JsonPointerSyntaxError as error:
        return ("refused", error.reason, error.index)
    except JsonPointerConstraintError as error:
        count = _code_points(text, pos, endpos)
        return _length_answer(error.constraint, error.count, error.bound, count, bounds)
    except Exception as error:  # whatever else is raised fails the case, and not the run
        return ("raised", repr(error))
    if answer is None and not raising:
        return ("read", None)
    if isinstance(answer, bool):
        return ("read", None) if not answer else ("valid",)
    if type(answer) is not JsonPointer:
        return ("raised", f"{type(answer).__name__} is no JsonPointer")
    return ("read", answer.tokens)


# The suite, run once.


@dataclass
class Report:
    """What ``run_suite`` asked of a suite, and what it found."""

    files: int = 0
    cases: int = 0
    run: int = 0
    skipped: Counter[str] = field(default_factory=Counter)
    # The failures of each case that failed, by its id, and the faults of the suite.
    failed: dict[str, list[str]] = field(default_factory=dict)
    faults: list[str] = field(default_factory=list)
    by_file: dict[str, int] = field(default_factory=dict)

    @property
    def passed(self) -> int:
        return self.run - len(self.failed)


def run_suite(suite: Mapping[str, Family], declared: frozenset[str] = DECLARED) -> Report:
    """Asks every case of the suite that is not skipped, and reports. It raises nothing."""
    report = Report()
    for name, family in suite.items():
        report.faults += [f"{name or 'suite'}: {fault}" for fault in family.faults]
        if name:
            report.files += 1
            report.by_file[name] = len(family.cases)
        for case in family.cases:
            report.cases += 1
            marks = case.capabilities & declared
            if marks:
                report.skipped.update(marks)
                continue
            report.run += 1
            failures = _judge_case(case)
            if failures:
                report.failed[case.id] = failures
    return report


def _judge_case(case: Case) -> list[str]:
    try:
        if isinstance(case.outcome, Refused) and case.format != "array-index" and case.value:
            return _judge_value_refused(case)
        return judge(case)
    except Exception as error:  # a case that raises fails, and the others are asked
        return [f"raised {error!r}"]


def load_suite(root: Path) -> dict[str, Family]:
    """The suite of the checkout at ``root``: fetched, and fetched at the commit it pins."""
    other = os.environ.get("LTR8_HUB_JSONPOINTER")
    if other is not None:
        return read_suite(Path(other) / "conformance" / "cases", FORMATS)
    fetched = root / ".suite" / "PIN"
    pin = (root / "SUITE_PIN").read_text(encoding="ascii")
    if not fetched.is_file() or fetched.read_text(encoding="ascii") != pin:
        missing = "the suite is not fetched at the commit of SUITE_PIN: run scripts/fetch-suite.sh"
        return {"": Family(faults=[missing])}
    return read_suite(root / ".suite" / "cases", FORMATS)


@cache
def _suite() -> dict[str, Family]:
    return load_suite(ROOT)


def _cases() -> list[Case]:
    return [case for family in _suite().values() for case in family.cases]


@cache
def _report() -> Report:
    return run_suite(_suite())


@pytest.mark.parametrize("file", [*FAMILIES, ""], ids=lambda file: file or "suite")
def test_answers_every_case(file: str) -> None:
    family = _suite().get(file)
    assert family is not None, f"{file} is not in the suite"
    prefix = f"{file or 'suite'}: "
    failures = [fault for fault in _report().faults if fault.startswith(prefix)]
    for case in family.cases:
        if case.id in _report().failed:
            failures += [f"{case.id}: {failure}" for failure in _report().failed[case.id]]
    if failures:
        pytest.fail(f"{file}\n" + "\n".join(failures[:50]), pytrace=False)


def test_asks_every_case_there_is() -> None:
    report = _report()
    assert report.faults == []
    assert report.failed == {}
    assert report.by_file == FAMILIES
    assert report.files == len(FAMILIES) == 19
    assert report.cases == TOTAL == sum(FAMILIES.values())
    cases = _cases()
    assert Counter(case.format for case in cases) == FORMATS_OF_THE_SUITE
    marked = Counter(mark for case in cases for mark in case.capabilities)
    assert marked == CAPABILITIES
    assert marked.keys() >= DECLARED
    # The port lacks no capability, and skips no case.
    assert frozenset() == DECLARED
    assert report.skipped == Counter()
    assert sum(report.skipped.values()) == SKIPPED
    assert report.run == TOTAL - SKIPPED == 3_903
    assert report.passed == report.run
    # The cases of an option below 0 are run, and each is refused.
    below = [
        case
        for case in cases
        if any(number < 0 for number in case.options.values())
        and isinstance(case.outcome, NoParser)
    ]
    assert len(below) == BELOW_ZERO
    assert all(not case.capabilities & DECLARED for case in below)
    assert sum(isinstance(case.outcome, NoParser) for case in cases) == OPTIONS_REFUSED
    # Both kinds of a lone surrogate are run: a text of one, and a token to write.
    run = [case for case in cases if not case.capabilities & DECLARED]
    assert sum("lone_surrogates" in case.capabilities for case in run) == 122
    assert sum("ENCODING" in case.capabilities for case in run) == 16


def test_no_test_skips_and_one_that_does_fails(pytester: pytest.Pytester) -> None:
    # A check that the suite was fetched, made a skip, would pass where the suite is not there. The
    # conftest of the tests turns a skip into a failure, and this is seen in a run of its own.
    pytester.makeconftest((Path(__file__).parent / "conftest.py").read_text(encoding="utf-8"))
    pytester.makepyfile(
        """
        import pytest

        def test_skips():
            pytest.skip("not fetched")

        @pytest.mark.skip
        def test_is_marked():
            pass

        def test_passes():
            pass
        """
    )
    result = pytester.runpytest_inprocess()
    result.assert_outcomes(passed=1, failed=1, errors=1)
    assert "no test of this library is" in result.stdout.str()
    # And nothing in these tests asks for a skip.
    for path in sorted(Path(__file__).parent.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        asked = {
            node.attr if isinstance(node, ast.Attribute) else node.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Attribute | ast.Name)
        }
        assert not asked & {"skip", "skipif", "importorskip", "xfail"}, path.name


def test_asks_the_writer_of_every_accepted_case_of_text() -> None:
    cases = [case for case in _cases() if not case.capabilities & DECLARED]
    WRITTEN.clear()
    for case in cases:
        if isinstance(case.outcome, Accepted) and case.format != "array-index":
            assert _judge_accepted(case, case.outcome) == [], case.id
    accepted = [
        case
        for case in cases
        if isinstance(case.outcome, Accepted) and case.format != "array-index"
    ]
    assert len(WRITTEN) == len(accepted) == ACCEPTED
    assert sum(case.format == "fragment" for case in accepted) == ACCEPTED_FRAGMENTS
    assert sum(case.format == "pointer" for case in accepted) == ACCEPTED - ACCEPTED_FRAGMENTS


def test_the_pin_is_one_commit_and_the_suite_is_that_commit() -> None:
    pin = (ROOT / "SUITE_PIN").read_text(encoding="ascii")
    assert re.fullmatch("[0-9a-f]{40}\n", pin)
    if "LTR8_HUB_JSONPOINTER" not in os.environ:
        assert (ROOT / ".suite" / "PIN").read_text(encoding="ascii") == pin


def test_a_suite_that_is_not_fetched_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LTR8_HUB_JSONPOINTER", raising=False)
    pin = "0" * 40 + "\n"
    (tmp_path / "SUITE_PIN").write_text(pin, encoding="ascii")
    nothing = load_suite(tmp_path)
    report = run_suite(nothing)
    assert report.faults == [
        "suite: the suite is not fetched at the commit of SUITE_PIN: run scripts/fetch-suite.sh"
    ]
    assert report.cases == 0
    # A suite of another commit is no better than none, though its files are there.
    (tmp_path / ".suite").mkdir()
    (tmp_path / ".suite" / "PIN").write_text("1" * 40 + "\n", encoding="ascii")
    assert load_suite(tmp_path).keys() == {""}
    # A suite of no file asks nothing and has no fault of its own: what refuses it is the counts of
    # the real suite, which ``test_asks_every_case_there_is`` holds.
    assert run_suite({}).faults == []
    assert run_suite({}).cases == 0


# Wrong answers planted in the cases that the real suite holds, and asked through ``run_suite``.


def _planted(case: Case, **changes: Any) -> Report:
    """
    The one case changed, run as the real suite is. A case is judged alone, and every other case
    passes in the real report, so the cases beside it would add nothing but time.
    """
    return run_suite({"planted": Family(cases=[case])})


def _first_and_last(select: Callable[[Case], bool]) -> list[Case]:
    chosen = [case for case in _cases() if not case.capabilities & DECLARED and select(case)]
    assert chosen, "no case is of the kind"
    return [chosen[0], chosen[-1]]


# The checks of ``judge`` that a wrong answer fails, by what the wrong case is. A planted case
# fails exactly the checks it should, and no more or fewer: one that is gone is seen at once.
READ = frozenset({"read", "range"})
FLIPPED = READ | {"try", "valid"}
# A wrong token is a pointer whose write is not the case's text: by the format of the case's
# options too.
TOKENS = READ | {"try", "again", "written", "held"}
Checks = frozenset[str] | tuple[frozenset[str], ...]
VALUE = frozenset({"value"})
OPTIONS = frozenset({"options"})
TOKEN = frozenset({"token"})


def _also_fragment(case: Case, checks: frozenset[str]) -> frozenset[str]:
    """A case of a fragment that is stated read is read again as a fragment, a check of its own."""
    return checks | {"fragment"} if case.format == "fragment" else checks


def _also_given(case: Case, checks: frozenset[str]) -> frozenset[str]:
    """A case of a text is written as given, which a wrong verdict of the text fails as well."""
    return checks | {"given"} if case.text is not None else checks


def _fails(case: Case, wrong: Case, checks: Checks) -> None:
    """The wrong case alone fails, in exactly the checks named, and the true one passes."""
    assert _report().failed.get(case.id) is None
    report = _planted(wrong)
    assert list(report.failed) == [case.id], case.id
    failed = frozenset(line.split(":")[0] for line in report.failed[case.id])
    allowed = checks if isinstance(checks, tuple) else (checks,)
    # A text that UTF-8 encodes is read as its octets too, which a wrong read fails as well.
    if case.text is not None and not _holds_a_lone_surrogate(case.text):
        allowed = tuple(each | {"octets"} if "read" in each else each for each in allowed)
    assert failed in allowed, (case.id, sorted(failed), report.failed[case.id])


def _is(
    kind: type, fmt: str | None = None, *, options: bool | None = None
) -> Callable[[Case], bool]:
    def select(case: Case) -> bool:
        return (
            isinstance(case.outcome, kind)
            and (fmt is None or case.format == fmt)
            and (options is None or bool(case.options) is options)
        )

    return select


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_wrong_reason_and_a_wrong_index(fmt: str) -> None:
    for case in _first_and_last(_is(Refused, fmt)):
        assert isinstance(case.outcome, Refused)
        reasons = ("CHARACTER", "PERCENT", "ENCODING", "START", "ESCAPE")
        other = reasons[(reasons.index(case.outcome.reason) + 1) % 5]
        wrong = _also_given(case, READ)
        _fails(case, replace(case, outcome=Refused(other, case.outcome.index)), wrong)
        index = case.outcome.index
        assert index is not None
        _fails(case, replace(case, outcome=Refused(case.outcome.reason, index + 1)), wrong)
        if index:
            _fails(case, replace(case, outcome=Refused(case.outcome.reason, index - 1)), wrong)


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_refusal_that_is_a_read_and_a_read_that_is_a_refusal(fmt: str) -> None:
    for case in _first_and_last(_is(Refused, fmt, options=False)):
        # Read where the case refuses, the text is also written as given, which refuses.
        wrong = replace(case, outcome=Accepted([], ""))
        _fails(case, wrong, _also_fragment(case, FLIPPED | {"given"}))
    for case in _first_and_last(_is(Accepted, fmt)):
        _fails(case, replace(case, outcome=Refused("START", 0)), _also_given(case, FLIPPED))


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_wrong_token_first_or_last_and_one_too_many_or_few(fmt: str) -> None:
    wanted = _first_and_last(lambda case: _is(Accepted, fmt)(case) and len(_accepted(case)) >= 2)
    wanted += _first_and_last(_is(Accepted, fmt, options=True))
    for case in wanted:
        tokens = _accepted(case)
        for changed in (
            [tokens[0] + "x", *tokens[1:]],
            [*tokens[:-1], tokens[-1] + "x"],
            [*tokens, ""],
            tokens[:-1],
            tokens[::-1] if tokens[::-1] != tokens else [*tokens, "x"],
        ):
            assert isinstance(case.outcome, Accepted)
            wrong = replace(case, outcome=Accepted(changed, case.outcome.written))
            _fails(case, wrong, _also_fragment(case, TOKENS))


def _accepted(case: Case) -> list[str]:
    assert isinstance(case.outcome, Accepted)
    return list(case.outcome.value)


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_wrong_written_text(fmt: str) -> None:
    for case in _first_and_last(_is(Accepted, fmt)):
        assert isinstance(case.outcome, Accepted)
        for written in ((case.outcome.written or "") + "a", "", "/", "#", "x" * 3):
            if written == case.outcome.written:
                continue
            wrong = replace(case, outcome=Accepted(case.outcome.value, written))
            _fails(case, wrong, frozenset({"again", "written", "held"}))


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_wrong_written_value(fmt: str) -> None:
    for case in _first_and_last(_is(Written, fmt)):
        assert isinstance(case.outcome, Written)
        _fails(case, replace(case, outcome=Written(case.outcome.text + "a")), VALUE)
        _fails(
            case,
            replace(case, outcome=Written(""))
            if case.outcome.text
            else replace(case, outcome=Written("/")),
            VALUE,
        )


def test_finds_a_wrong_token_of_a_value_and_a_wrong_refusal_of_a_value() -> None:
    for case in _first_and_last(lambda c: _is(Written)(c) and len(c.value) >= 2):
        assert isinstance(case.outcome, Written)
        for value in (
            [*case.value[:-1], case.value[-1] + "x"],
            [case.value[0] + "x", *case.value[1:]],
        ):
            _fails(case, replace(case, value=value), VALUE)
    for case in _first_and_last(lambda c: _is(Refused)(c) and bool(c.value)):
        # A token to write that is refused is a case whose tokens are written: not refused.
        _fails(case, replace(case, value=["a"]), VALUE)


def test_finds_a_wrong_constraint() -> None:
    for fmt in ("pointer", "fragment"):
        for case in _first_and_last(_is(Broken, fmt)):
            assert isinstance(case.outcome, Broken)
            other = "max_length" if case.outcome.constraint == "min_length" else "min_length"
            _fails(case, replace(case, outcome=Broken(other)), _also_given(case, READ))
            wrong = replace(case, outcome=Accepted([], ""))
            _fails(case, wrong, _also_fragment(case, FLIPPED | {"given"}))
    # A constraint that is refused for the options, in place of one that is read.
    for case in _first_and_last(_is(Accepted, options=True)):
        _fails(case, replace(case, outcome=Broken("max_length")), _also_given(case, FLIPPED))


def _makes_a_format(fmt: str, options: dict[str, int]) -> bool:
    try:
        JsonPointerFormat(form="fragment" if fmt == "fragment" else "text", **options)  # type: ignore[arg-type]
    except ValueError:
        return False
    return True


def _after_options(case: Case, fmt: str) -> Checks:
    """What a change of the options fails: a read that is another answer than the case states."""
    match case.outcome:
        case Accepted():
            # The text written as given is judged by the planted options, and refused by them, and
            # a planted maximum holds the format's write of the pointer too. The writes under all
            # the options are judged by the planted ones, as the library makes them.
            read = (TOKENS | {"valid", "given"}) - {"written", "held"}
            return (_also_fragment(case, read), _also_fragment(case, read | {"written"}))
        case Broken():
            # The planted options read the text, or refuse it for the other constraint, and so
            # does the write of the text as given.
            return (_also_given(case, READ), _also_given(case, FLIPPED))
        case _:
            return _also_given(case, READ)


def test_finds_a_wrong_option() -> None:
    # The options a case states are what the parser is made of: others make another answer. A
    # plant is taken where the library, asked as the case asks, answers otherwise than the case.
    options = [{"max_length": 0}, {"min_length": 8192}, {"max_length": 8192}, {"min_length": 1}, {}]
    for fmt in ("pointer", "fragment"):
        for kind in (Accepted, Broken, Refused):
            plants = []
            for case in _cases():
                if not (_is(kind, fmt, options=True)(case) and not case.capabilities & DECLARED):
                    continue
                for chosen in options:
                    planted = replace(case, options=chosen)
                    if chosen != case.options and _makes_a_format(fmt, chosen) and judge(planted):
                        plants.append((case, planted))
                        break
            assert plants, (fmt, kind)
            for case, planted in [plants[0], plants[-1]]:
                _fails(case, planted, _after_options(case, fmt))


def test_finds_options_that_admit_something_and_a_format_that_is_made_of_none() -> None:
    for fmt in ("pointer", "fragment"):
        for case in _first_and_last(_is(NoParser, fmt)):
            _fails(case, replace(case, options={"max_length": 12}), OPTIONS)
            _fails(case, replace(case, options={"min_length": 0}), OPTIONS)
    # Where an option is below 0, and where a minimum is above the default maximum.
    below = [case for case in _cases() if case.options.get("max_length", 0) < 0]
    assert below
    _fails(below[0], replace(below[0], options={"max_length": 0}), OPTIONS)


def _token_answer(case: Case) -> dict[str, Any]:
    assert isinstance(case.outcome, Accepted)
    stated: dict[str, Any] = case.outcome.value
    return stated


def test_finds_a_wrong_answer_about_a_token() -> None:
    token = _is(Accepted, "array-index")
    cases = _first_and_last(token)
    cases += _first_and_last(
        lambda c: token(c) and _token_answer(c)["array_index"] and "value" in _token_answer(c)
    )
    cases += _first_and_last(lambda c: token(c) and _token_answer(c)["after_last"])
    cases += _first_and_last(
        lambda c: token(c) and _token_answer(c)["array_index"] and "value" not in _token_answer(c)
    )
    assert isinstance(cases[0].outcome, Accepted)
    for case in cases:
        assert isinstance(case.outcome, Accepted)
        stated = case.outcome.value
        changes: list[dict[str, Any]] = [
            stated | {"array_index": not stated["array_index"]},
            stated | {"after_last": not stated["after_last"]},
        ]
        if "value" in stated:
            changes += [
                stated | {"value": stated["value"] + 1},
                {k: v for k, v in stated.items() if k != "value"},
            ]
        else:
            changes += [stated | {"value": 0}]
        for answer in changes:
            _fails(case, replace(case, outcome=Accepted(answer, None)), TOKEN)


def _prefixes(failures: list[str]) -> frozenset[str]:
    return frozenset(line.split(":")[0] for line in failures)


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_library_that_is_wrong_in_the_checks_that_no_planted_case_reaches(
    fmt: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A planted case fails the checks of the read, the range, the writer and the read again. What
    # the pointer answers of its parts is wrong in the library and not in a case, so it is asked of
    # a library that is wrong, through the function that runs the suite.
    cases = _first_and_last(lambda c: _is(Accepted, fmt)(c) and len(_accepted(c)) >= 1)
    assert cases[0].id != cases[1].id
    writer = "fragment" if fmt == "fragment" else "__str__"
    wrong: dict[str, tuple[Any, frozenset[str]]] = {
        "parent": (property(lambda self: self), frozenset({"parent"})),
        "child": (lambda self, token, /: self, frozenset({"parent"})),
        "tokens": (property(lambda self: ()), frozenset({"tokens", "parent"})),
        writer: (lambda self: "", frozenset({"written", "held"})),
    }
    for case in cases:
        assert isinstance(case.outcome, Accepted)
        assert _judge_accepted(case, case.outcome) == []
        for name, (value, expected) in wrong.items():
            with monkeypatch.context() as patch:
                patch.setattr(JsonPointer, name, value)
                failed = _prefixes(_judge_accepted(case, case.outcome))
            if name == "tokens":
                assert "tokens" in failed <= expected, (case.id, failed)
            else:
                assert failed == expected, (case.id, name, failed)


def _plant_length(
    monkeypatch: pytest.MonkeyPatch, side: str, change: Callable[[int, int], tuple[int, int]]
) -> None:
    """
    The library's own refusal of a length, of a read (``READ``) or of a write (``WRITE``), handed
    the count and the bound that ``change`` makes of the right ones: a wrong answer planted in the
    library, which the runner must see.
    """
    if side == "READ":
        reading = type(JsonPointerFormat.DEFAULT_READ_REFUSAL)
        read: Callable[..., Exception] = reading.length

        def length(self: Any, *handed: Any) -> Exception:
            *given, count, bound = handed
            return read(self, *given, *change(count, bound))

        monkeypatch.setattr(reading, "length", length)
        return
    writing = type(JsonPointerFormat.DEFAULT_WRITE_REFUSAL)
    write = writing.length

    def written(self: Any, fmt: Any, constraint: Any, count: int, bound: int) -> Exception:
        return write(self, fmt, constraint, *change(count, bound))

    monkeypatch.setattr(writing, "length", written)


_WRONG_FIGURES: dict[str, Callable[[int, int], tuple[int, int]]] = {
    "a count one more": lambda count, bound: (count + 1, bound),
    "a count one less": lambda count, bound: (count - 1, bound),
    "a bound one more": lambda count, bound: (count, bound + 1),
    "a bound one less": lambda count, bound: (count, bound - 1),
}


def _refused_writes() -> list[Case]:
    """
    The cases whose write the runner holds to be refused for a length: a pointer read whose
    fewest escapes are short of the case's ``min_length``, and a value past the default maximum.
    """
    refused = []
    for case in _cases():
        if isinstance(case.outcome, Accepted) and case.format != "array-index":
            bounds = _bounds(_form(case), case.options)
            written = len(case.outcome.written or "")
            if not bounds["MIN_LENGTH"] <= written <= bounds["MAX_LENGTH"]:
                refused.append(case)
        elif isinstance(case.outcome, Written) and len(case.outcome.text) > DEFAULT[_form(case)]:
            refused.append(case)
    return refused


@pytest.mark.parametrize("wrong", _WRONG_FIGURES)
def test_finds_a_wrong_count_and_a_wrong_bound_of_a_length_read_and_written(
    wrong: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Each true case passes before the plant, and the report is made before it.
    report = _report()
    broken = [c for c in _cases() if isinstance(c.outcome, Broken)]
    chosen: list[Case] = []
    for fmt in ("pointer", "fragment"):
        for name in ("min_length", "max_length"):
            of = [c for c in broken if c.format == fmt and c.outcome == Broken(name)]
            assert of, (fmt, name)
            chosen += [of[0], of[-1]]
    octets = [c for c in broken if c.octets is not None]
    assert octets
    chosen += [octets[0], octets[-1]]
    writes = _refused_writes()
    assert sorted(c.id for c in writes) == [
        "choice-length-limit.fragment.as-written.6",
        "choice-length-limit.fragment.as-written.7",
        "choice-length-limit.fragment.written.1",
        "choice-length-limit.pointer.written.1",
    ]
    assert all(report.failed.get(c.id) is None for c in chosen + writes)

    with monkeypatch.context() as planted:
        _plant_length(planted, "READ", _WRONG_FIGURES[wrong])
        for case in chosen:
            lines = run_suite({"planted.json": Family(cases=[case])}).failed.get(case.id, [])
            # The read, the read of the range, and of the text's UTF-8.
            assert "read" in _prefixes(lines), (wrong, case.id, lines)
            assert _prefixes(lines) <= {"read", "range", "octets"}, (wrong, case.id, lines)
        for case in writes:
            assert run_suite({"planted.json": Family(cases=[case])}).failed == {}, case.id
    with monkeypatch.context() as planted:
        _plant_length(planted, "WRITE", _WRONG_FIGURES[wrong])
        for case in chosen + writes:
            lines = run_suite({"planted.json": Family(cases=[case])}).failed.get(case.id, [])
            # The write of the text as given, of a pointer read and of its tokens, and of a value.
            if isinstance(case.outcome, Written):
                expected = {"value"}
            elif isinstance(case.outcome, Accepted):
                expected = {"held"}
            else:
                expected = {"given"} if case.text is not None else set()
            assert _prefixes(lines) == expected, (wrong, case.id, lines)


def test_a_wrong_answer_in_a_copy_of_each_file_fails_that_case_alone() -> None:
    suite = _suite()
    for name in FAMILIES:
        run = [c for c in suite[name].cases if not c.capabilities & DECLARED]
        case = run[-1]
        wrong = _wrong(case)
        changed = {name: replace(suite[name], cases=[wrong if c.id == case.id else c for c in run])}
        assert list(run_suite(changed).failed) == [case.id], name


def _wrong(case: Case) -> Case:  # noqa: PLR0911 -- one for each outcome
    match case.outcome:
        case Refused(reason, index):
            if case.value:
                # A token to write that is refused: the verdict alone is held, so it is written.
                return replace(case, outcome=Written("/b"), value=["a"])
            return replace(case, outcome=Refused(reason, 0 if index is None else index + 1))
        case Broken(constraint):
            return replace(
                case, outcome=Broken("min_length" if constraint == "max_length" else "max_length")
            )
        case NoParser():
            return replace(case, options={})
        case Accepted(value, written):
            if case.format == "array-index":
                return replace(
                    case, outcome=Accepted(value | {"after_last": not value["after_last"]}, written)
                )
            return replace(case, outcome=Accepted([*value, "x"], written))
        case Written(text):
            return replace(case, outcome=Written(text + "a"))
    raise AssertionError("an outcome")
