"""
ltr8-jsonpointer's adapter to the reader of its hub's suite (``tests/hub/``): the one place the
library's names meet the suite's. ``tests/test_hub_suite.py`` runs the shared tests through it.
"""

from collections.abc import Callable, Mapping
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from urllib.parse import quote

import ltr8.jsonpointer as package
from ltr8.jsonpointer import (
    Form,
    JsonPointer,
    JsonPointerConstraintError,
    JsonPointerFormat,
    JsonPointerSyntaxError,
    JsonPointerTextError,
    array_index,
    is_after_last,
    is_array_index,
)
from tests.hub.suite import (
    ABSENT,
    Adapter,
    Calls,
    Case,
    Counts,
    FormatAdapter,
    Handed,
    Json,
    Listing,
    Options,
    PortRefusal,
    Read,
    RefusalKind,
    Shape,
    Write,
    WriteText,
    holds_lone_surrogate,
    recorded,
)

ROOT = Path(__file__).resolve().parent.parent
PIN = (ROOT / "SUITE_PIN").read_text(encoding="ascii").strip()
_LARGEST = 2**53 - 1
# What RFC 3986's fragment production admits as itself, beside ASCII's letters and digits.
_FRAGMENT_SAFE = "-._~!$&'()*+,;=:@/?"


# ── the shapes of the README ─────────────────────────────────────────────────────────────────


def _int(value: Any) -> bool:
    return type(value) is int and abs(value) <= _LARGEST


def _bool(value: Any) -> bool:
    return type(value) is bool


def _tokens(value: Any) -> bool:
    """A pointer's value: its reference tokens, decoded, in order."""
    return type(value) is list and all(type(token) is str for token in value)


def _index_answer(value: Any) -> bool:
    """What ``array-index`` answers of a token (The array index)."""
    if type(value) is not dict:
        return False
    keys = set(value)
    if not {"array_index", "after_last"} <= keys <= {"array_index", "after_last", "value"}:
        return False
    if not (_bool(value["array_index"]) and _bool(value["after_last"])):
        return False
    return "value" not in value or (value["array_index"] is True and _int(value["value"]))


_LENGTHS: dict[str, Shape] = {"min_length": _int, "max_length": _int}
_POINTER_REASONS = dict.fromkeys(("ENCODING", "START", "ESCAPE"), True)
_FRAGMENT_REASONS = dict.fromkeys(("CHARACTER", "PERCENT"), True) | _POINTER_REASONS


def _listing(reasons: Mapping[str, bool]) -> Listing:
    return Listing(
        options=_LENGTHS,
        reasons=reasons,
        constraints=frozenset(_LENGTHS),
        value=_tokens,
        defaults=frozenset({"max_length"}),
        writes=True,
        writes_value=True,
        text_constraints=frozenset(_LENGTHS),
        writer_reasons=frozenset({"LONE_SURROGATE"}),
    )


LISTINGS = {
    "pointer": _listing(_POINTER_REASONS),
    "fragment": _listing(_FRAGMENT_REASONS),
    "array-index": Listing(options={}, reasons={}, constraints=frozenset(), value=_index_answer),
}


# ── the values ───────────────────────────────────────────────────────────────────────────────


def _fields(value: Any) -> Json:
    """The tokens of the library's pointer, as a case states them; an ``AssertionError`` of what
    is no pointer."""
    if type(value) is not JsonPointer:
        raise AssertionError(f"a {type(value).__name__}, and not a JsonPointer")
    return list(value.tokens)


def _value(tokens: Json) -> Any:
    """The library's pointer of a case's tokens: None where a token holds a lone surrogate, which
    a ``JsonPointer`` cannot hold, and which ``write_value`` alone is then asked of. Any other
    refusal to make the pointer is the library's fault, and raises, so that it fails the case and
    is not counted as a write declined."""
    if _tokens(tokens) and any(holds_lone_surrogate(token) for token in tokens):
        return None
    return JsonPointer(tokens)


def _pointer_text(tokens: list[str]) -> str:
    """The one text of the tokens, by section 3 and 4: ``~`` as ``~0`` and ``/`` as ``~1``."""
    return "".join("/" + token.replace("~", "~0").replace("/", "~1") for token in tokens)


def _spelling(form: Form) -> Callable[[Case, Json], str | None]:
    """The text a write of the tokens would write where the library refuses: a pointer's text,
    or its fragment with the fewest escapes. A fragment of a lone surrogate has none."""

    def spell(case: Case, tokens: Json) -> str | None:
        if not _tokens(tokens):
            return None
        text = _pointer_text(list(tokens))
        if form == "text":
            return text
        try:
            return quote(text.encode("utf-8"), safe=_FRAGMENT_SAFE)
        except UnicodeEncodeError:
            return None

    return spell


# ── the reads ────────────────────────────────────────────────────────────────────────────────

_START = ()
# The getters of the pointer's tokens and its parent, by their own names: ``recorded`` tallies a
# function by its ``__qualname__``, ``JsonPointer.tokens`` and ``JsonPointer.parent``.
_TOKENS: Callable[[JsonPointer], tuple[str, ...]] = vars(JsonPointer)["tokens"].fget
_PARENT: Callable[[JsonPointer], JsonPointer | None] = vars(JsonPointer)["parent"].fget


def _fold(calls: Calls) -> tuple[Any, ...]:
    """A fold that keeps each token it is handed, and the start it began from."""

    def fold(made: tuple[str, ...], token: str) -> tuple[str, ...]:
        calls.append((token,))
        return (*made, token)

    return (fold, _START)


def _through_fold(result: Any, calls: Calls) -> Json:
    tokens = [token for (token,) in calls]
    if type(result) is not tuple or list(result) != tokens:
        raise AssertionError(f"read_value answered {result!a}, of the tokens {tokens!a}")
    if any(type(token) is not str for token in tokens):
        raise AssertionError("the fold was handed a token that is no str")
    return tokens


def _through_str(result: Any, calls: Calls) -> Json:
    if type(result) is not str:
        raise AssertionError(f"read_str answered a {type(result).__name__}")
    return result


def _as_given(accepted: Json, text: str) -> Json:
    return text


_READS = (
    Read("read", "raising"),
    Read("try_read", "quiet"),
    Read("is_valid", "whether"),
    # The fold is handed what it made so far and one token, and none of the text.
    Read("read_value", "raising", _fold, answer=_through_fold, handed=Handed(2)),
    Read("try_read_value", "quiet", _fold, answer=_through_fold, handed=Handed(2)),
    Read("read_str", "raising", answer=_through_str, expected=_as_given),
    Read("try_read_str", "quiet", answer=_through_str, expected=_as_given),
)


# ── the writes ───────────────────────────────────────────────────────────────────────────────


def _held(tokens: Json, value: Any) -> tuple[Any, ...] | None:
    return None if value is None else (value,)


def _tokens_of(tokens: Json, value: Any) -> tuple[Any, ...] | None:
    return (list(tokens),) if _tokens(tokens) else (list(value.tokens),)


_WRITES = (
    Write("write", _held, "is_writable"),
    Write("write_value", _tokens_of, "is_writable_value"),
)


# ── what every accepted case asks (The questions every accepted case asks) ───────────────────


def _accepted(case: Case) -> bool:
    return case.refused is None and case.value is ABSENT and case.accepted is not ABSENT


def _questions(case: Case) -> list[str]:
    """
    Of an accepted case: the pointer made of its tokens answers them; where there is a token, its
    parent's text is that of all its tokens but the last, and the parent's child of the last is the
    pointer; the pointer of no tokens has the empty text; and a fragment read is the pointer made
    of its tokens.

    The count of the case files tallies each name once a case, so each is asked once. The empty
    text is asked of the parent where there is one token, and of the pointer itself where there is
    none. Of a fragment, the child is compared with the pointer read, which the reader holds to the
    same tokens, and the pointer read with the pointer made where there is no token.
    """
    if not _accepted(case) or not _tokens(case.accepted):
        return []
    out = []
    tokens = list(case.accepted)
    made = recorded(JsonPointer, tokens)
    if list(recorded(_TOKENS, made)) != tokens:
        out.append(f"the pointer of {tokens!a} answers other tokens")
    read = None
    if case.format == "fragment":
        text = case.input if case.input is not None else case.octets
        read = recorded(JsonPointerFormat(form="fragment", **dict(case.options or {})).read, text)
    if not tokens:
        if recorded(JsonPointer.__str__, made) != "":
            out.append("the pointer of no tokens has a text that is not empty")
        if read is not None and not recorded(JsonPointer.__eq__, read, made):
            out.append("the pointer read is not the pointer of its accepted tokens")
        return out
    parent = recorded(_PARENT, made)
    if recorded(JsonPointer.__str__, parent) != _pointer_text(tokens[:-1]):
        out.append("the parent's text is not that of all the tokens but the last")
    child = recorded(JsonPointer.child, parent, tokens[-1])
    if not recorded(JsonPointer.__eq__, child, made if read is None else read):
        out.append("the parent's child of the last token is not the pointer")
    return out


def _questions_asked(case: Case) -> list[str]:
    if not _accepted(case) or not _tokens(case.accepted):
        return []
    names = ["JsonPointer", "JsonPointer.tokens", "JsonPointer.__str__"]
    if case.accepted:
        names += ["JsonPointer.parent", "JsonPointer.child", "JsonPointer.__eq__"]
    if case.format == "fragment":
        names += ["JsonPointerFormat.read", "JsonPointer.__eq__"]
    return sorted(set(names))


def _whole_text(case: Case) -> list[str]:
    """Every part of a text is the caller's, and a refusal holds none of it: the whole text is
    named, so that a text of one or two code points is held as a longer one is."""
    return [case.input] if case.input else []


# ── the formats ──────────────────────────────────────────────────────────────────────────────

_CLASSES: dict[RefusalKind, type[BaseException]] = {
    "syntax": JsonPointerSyntaxError,
    "constraint": JsonPointerConstraintError,
    "unwritable": JsonPointerTextError,
}


def _maker(form: Form) -> Callable[[Options | None, Any], Any]:
    def make(options: Options | None, callers: Any) -> Any:
        given: dict[str, Any] = dict(options or {})
        if callers is not None:
            given |= {"read_refusal": callers.read, "write_refusal": callers.write}
        return JsonPointerFormat(form=form, **given)

    return make


def _handed(side: str, method: str, handed: Mapping[str, Any]) -> PortRefusal:
    """What the library handed the reader's caller refusal, as the reader holds a refusal."""
    if method == "syntax":
        return PortRefusal("syntax", handed["reason"], index=handed["index"])
    if method == "length":
        return PortRefusal(
            "constraint", handed["constraint"], count=handed["count"], bound=handed["bound"]
        )
    if method == "unwritable":
        return PortRefusal("unwritable", handed["reason"])
    raise AssertionError(f"no refusal of the library is handed to {method}")


def _format(form: Form, standard: str) -> FormatAdapter:
    return FormatAdapter(
        listing=LISTINGS["pointer" if form == "text" else "fragment"],
        factory="JsonPointerFormat",
        make=_maker(form),
        refusal_class=_CLASSES,
        reads=_READS,
        writes=_WRITES,
        write_text=WriteText("write_str", "is_writable_str"),
        standard=(standard, getattr(JsonPointerFormat, standard)),
        protocols=(JsonPointerFormat.ReadRefusal, JsonPointerFormat.WriteRefusal),
        handed=_handed,
        options_refusal=(ValueError, TypeError),
        value=_value,
        fields=_fields,
        value_read="read",
        more=_questions,
        more_required=_questions_asked,
        spelling=_spelling(form),
        held_length=lambda fmt: fmt.max_length,
        hidden_parts=_whole_text,
        unasked={
            "form": "an option, held through the format the case's options make",
            "max_length": "an option, as form; read by held_length",
            "min_length": "an option, as form",
            "STANDARD": "asked as the text form's format of no option, beside the one made of none",
            "FRAGMENT": "asked as the fragment form's format of no option, as STANDARD",
            "DEFAULT_READ_REFUSAL": "the refusal a format of no refusal raises, which is asked",
            "DEFAULT_WRITE_REFUSAL": "the same, of a write",
            "ReadRefusal": "the protocol of the reader's caller refusal of a read",
            "WriteRefusal": "the protocol of the reader's caller refusal of a write",
        },
    )


def _index_of(case: Case) -> list[str]:
    """A token asked whether it is an array index, its value, and whether it is ``-``."""
    token = case.input
    answered: dict[str, Any] = {
        "array_index": recorded(is_array_index, token),
        "after_last": recorded(is_after_last, token),
    }
    value = recorded(array_index, token)
    if value is not None:
        answered["value"] = value
    # ``==`` takes ``1`` for ``True`` and ``5.0`` for ``5``, so each answer is held to its type as
    # well: the case's JSON gives a ``bool`` of ``array_index`` and ``after_last``, and an ``int``
    # of ``value``, which is what each function answers.
    stated = case.accepted
    if answered != stated or any(type(answered[key]) is not type(stated[key]) for key in stated):
        return [f"the token is answered {answered!a}, and not {stated!a}"]
    return []


_INDEX_NAMES = ["array_index", "is_after_last", "is_array_index"]

ARRAY_INDEX = FormatAdapter(
    listing=LISTINGS["array-index"],
    factory="array_index",
    # No format reads a token: the module's functions are asked of it, through ``more``.
    make=lambda options, callers: SimpleNamespace(),
    refusal_class={},
    reads=(),
    reads_octets=False,
    more=_index_of,
    more_required=lambda case: list(_INDEX_NAMES),
)


def _refusal(thrown: BaseException) -> PortRefusal | None:
    """The library's refusal as the reader holds it."""
    if type(thrown) is JsonPointerSyntaxError:
        return PortRefusal("syntax", thrown.reason, index=thrown.index)
    if type(thrown) is JsonPointerConstraintError:
        return PortRefusal("constraint", thrown.constraint, count=thrown.count, bound=thrown.bound)
    if type(thrown) is JsonPointerTextError:
        return PortRefusal("unwritable", thrown.reason)
    return None


ADAPTER = Adapter(
    hub="ltr8-jsonpointer",
    pin=PIN,
    root=ROOT,
    formats={
        "pointer": _format("text", "STANDARD"),
        "fragment": _format("fragment", "FRAGMENT"),
        "array-index": ARRAY_INDEX,
    },
    # The figures at the pin: the cases judged, and each entry point's questions over them.
    counts=Counts(
        run=4031,
        skipped={},
        asked={
            "JsonPointer": 1_120,
            "JsonPointer.__eq__": 1_093,
            "JsonPointer.__str__": 1_120,
            "JsonPointer.child": 1_077,
            "JsonPointer.parent": 1_077,
            "JsonPointer.tokens": 1_120,
            "JsonPointerFormat": 14,
            "JsonPointerFormat with the reader's refusals": 14,
            "JsonPointerFormat.read": 596,
            "array_index": 302,
            "by FRAGMENT": 152_929,
            "by JsonPointerFormat": 300_919,
            "by JsonPointerFormat with the reader's refusals": 300_919,
            "by STANDARD": 138_236,
            "is_after_last": 302,
            "is_array_index": 302,
            "is_valid(a bytes whose methods lie)": 9_218,
            "is_valid(a memoryview of a part)": 9_218,
            "is_valid(a range of a bytearray)": 9_218,
            "is_valid(a range of a memoryview)": 9_218,
            "is_valid(a range of a str in its own characters)": 7_852,
            "is_valid(a range of a str)": 7_979,
            "is_valid(a range of a str beside lone surrogates)": 7_979,
            "is_valid(a range of bytes in its own characters)": 9_091,
            "is_valid(a range of bytes)": 9_218,
            "is_valid(bytearray)": 9_218,
            "is_valid(bytes)": 9_218,
            "is_valid(memoryview)": 9_218,
            "is_valid(str)": 7_979,
            "is_valid(a str whose methods lie)": 7_979,
            "is_writable": 4_667,
            "is_writable_str": 7_979,
            "is_writable_value": 4_745,
            "read back": 1_120,
            "read(a bytes whose methods lie)": 9_218,
            "read(a memoryview of a part)": 9_218,
            "read(a range of a bytearray)": 9_218,
            "read(a range of a memoryview)": 9_218,
            "read(a range of a str in its own characters)": 7_852,
            "read(a range of a str)": 7_979,
            "read(a range of a str beside lone surrogates)": 7_979,
            "read(a range of bytes in its own characters)": 9_091,
            "read(a range of bytes)": 9_218,
            "read(bytearray)": 9_218,
            "read(bytes)": 9_218,
            "read(memoryview)": 9_218,
            "read(str)": 7_979,
            "read(a str whose methods lie)": 7_979,
            "read_str(a bytes whose methods lie)": 9_218,
            "read_str(a memoryview of a part)": 9_218,
            "read_str(a range of a bytearray)": 9_218,
            "read_str(a range of a memoryview)": 9_218,
            "read_str(a range of a str in its own characters)": 7_852,
            "read_str(a range of a str)": 7_979,
            "read_str(a range of a str beside lone surrogates)": 7_979,
            "read_str(a range of bytes in its own characters)": 9_091,
            "read_str(a range of bytes)": 9_218,
            "read_str(bytearray)": 9_218,
            "read_str(bytes)": 9_218,
            "read_str(memoryview)": 9_218,
            "read_str(str)": 7_979,
            "read_str(a str whose methods lie)": 7_979,
            "read_value(a bytes whose methods lie)": 9_218,
            "read_value(a memoryview of a part)": 9_218,
            "read_value(a range of a bytearray)": 9_218,
            "read_value(a range of a memoryview)": 9_218,
            "read_value(a range of a str in its own characters)": 7_852,
            "read_value(a range of a str)": 7_979,
            "read_value(a range of a str beside lone surrogates)": 7_979,
            "read_value(a range of bytes in its own characters)": 9_091,
            "read_value(a range of bytes)": 9_218,
            "read_value(bytearray)": 9_218,
            "read_value(bytes)": 9_218,
            "read_value(memoryview)": 9_218,
            "read_value(str)": 7_979,
            "read_value(a str whose methods lie)": 7_979,
            "try_read(a bytes whose methods lie)": 9_218,
            "try_read(a memoryview of a part)": 9_218,
            "try_read(a range of a bytearray)": 9_218,
            "try_read(a range of a memoryview)": 9_218,
            "try_read(a range of a str in its own characters)": 7_852,
            "try_read(a range of a str)": 7_979,
            "try_read(a range of a str beside lone surrogates)": 7_979,
            "try_read(a range of bytes in its own characters)": 9_091,
            "try_read(a range of bytes)": 9_218,
            "try_read(bytearray)": 9_218,
            "try_read(bytes)": 9_218,
            "try_read(memoryview)": 9_218,
            "try_read(str)": 7_979,
            "try_read(a str whose methods lie)": 7_979,
            "try_read_str(a bytes whose methods lie)": 9_218,
            "try_read_str(a memoryview of a part)": 9_218,
            "try_read_str(a range of a bytearray)": 9_218,
            "try_read_str(a range of a memoryview)": 9_218,
            "try_read_str(a range of a str in its own characters)": 7_852,
            "try_read_str(a range of a str)": 7_979,
            "try_read_str(a range of a str beside lone surrogates)": 7_979,
            "try_read_str(a range of bytes in its own characters)": 9_091,
            "try_read_str(a range of bytes)": 9_218,
            "try_read_str(bytearray)": 9_218,
            "try_read_str(bytes)": 9_218,
            "try_read_str(memoryview)": 9_218,
            "try_read_str(str)": 7_979,
            "try_read_str(a str whose methods lie)": 7_979,
            "try_read_value(a bytes whose methods lie)": 9_218,
            "try_read_value(a memoryview of a part)": 9_218,
            "try_read_value(a range of a bytearray)": 9_218,
            "try_read_value(a range of a memoryview)": 9_218,
            "try_read_value(a range of a str in its own characters)": 7_852,
            "try_read_value(a range of a str)": 7_979,
            "try_read_value(a range of a str beside lone surrogates)": 7_979,
            "try_read_value(a range of bytes in its own characters)": 9_091,
            "try_read_value(a range of bytes)": 9_218,
            "try_read_value(bytearray)": 9_218,
            "try_read_value(bytes)": 9_218,
            "try_read_value(memoryview)": 9_218,
            "try_read_value(str)": 7_979,
            "try_read_value(a str whose methods lie)": 7_979,
            "write": 4_667,
            "write_str": 7_979,
            "write_value": 4_745,
        },
    ),
    package=package,
    set_aside={
        "Constraint": "a type of the names a constraint refusal holds",
        "Reason": "a type of the names a syntax refusal holds",
        "TextReason": "a type of the names an unwritable refusal holds",
        "Form": "a type of the names the option form holds",
        "Octets": "a type of the octets a read takes, each of which the reader gives",
        "JsonPointerParserError": "the base of a read's refusals",
    },
    refusal_classes={
        "syntax": (JsonPointerSyntaxError,),
        "constraint": (JsonPointerConstraintError,),
        "unwritable": (JsonPointerTextError,),
    },
    refusal=_refusal,
    refusal_fields={
        "reason": "name",
        "constraint": "name",
        "index": "figure",
        "count": "figure",
        "bound": "bound",
    },
    # The README's sections the reader does not read by their headings: what each asks.
    sections={
        "The formats": {"is_array_index": 302, "is_after_last": 302, "array_index": 302},
        "The questions every accepted case asks": {
            "JsonPointer": 1_120,
            "JsonPointer.tokens": 1_120,
            "JsonPointer.parent": 1_077,
            "JsonPointer.child": 1_077,
            "JsonPointer.__str__": 1_120,
            "JsonPointer.__eq__": 1_093,
            "JsonPointerFormat.read": 596,
        },
        "The layers, and the refusal given": (
            "the order of the layers, asked through the reason and index of each case refused"
        ),
        "The reasons": "the reasons, read and held to the listing",
        "The choices": "the choices within families, asked through their cases",
        "Disputed cases": "no case is disputed, and the reader reads none",
        "The tools": "the hub's tools, of which the shared tests run the plants",
    },
)
