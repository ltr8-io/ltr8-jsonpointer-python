"""
The format as a caller meets it: a refusal of its own and what it is handed, the quiet reads that
make no exception, the write rule, the reads of octets, and a binding made by shape alone.
"""

import inspect
import random
import sys
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path as Path_of
from types import FrameType
from typing import Any, get_type_hints

import pytest

from ltr8.jsonpointer import (
    JsonPointer,
    JsonPointerConstraintError,
    JsonPointerFormat,
    JsonPointerSyntaxError,
    JsonPointerTextError,
)
from tests import FRAGMENT, LONE, STANDARD

_LIBRARY = str(Path_of(JsonPointerFormat.__init__.__code__.co_filename).parent)


class Caught(Exception):
    """A caller's own refusal, which holds what it was handed."""

    def __init__(self, *handed: object) -> None:
        super().__init__(*handed)
        self.handed = handed


class Reader:
    """A read refusal of the caller's, which answers its own exception with all it is handed."""

    def __init__(self) -> None:
        self.calls = 0

    def syntax(self, *handed: object) -> Exception:
        self.calls += 1
        return Caught("syntax", *handed)

    def length(self, *handed: object) -> Exception:
        self.calls += 1
        return Caught("length", *handed)


class Writer:
    def __init__(self) -> None:
        self.calls = 0

    def syntax(self, *handed: object) -> Exception:
        self.calls += 1
        return Caught("syntax", *handed)

    def length(self, *handed: object) -> Exception:
        self.calls += 1
        return Caught("length", *handed)

    def unwritable(self, *handed: object) -> Exception:
        self.calls += 1
        return Caught("unwritable", *handed)


def _caught(call: Callable[[], object]) -> tuple[object, ...]:
    with pytest.raises(Caught) as caught:
        call()
    assert caught.value.__context__ is None
    assert caught.value.__cause__ is None
    return caught.value.handed


def _append(tokens: list[str], token: str) -> list[str]:
    return [*tokens, token]


def _none() -> list[str]:
    # An empty list typed, since a checker reads a bare ``[]`` as a list of nothing.
    return []


def _reads(fmt: JsonPointerFormat) -> list[Callable[..., object]]:
    return [
        fmt.read,
        fmt.read_str,
        lambda text, *rest: fmt.read_value(text, _append, _none(), *rest),
    ]


@pytest.mark.parametrize("form", ["text", "fragment"])
def test_a_read_refusal_is_handed_the_very_text_the_range_the_format_and_why(form: Any) -> None:
    reader = Reader()
    fmt = JsonPointerFormat(form=form, max_length=6, read_refusal=reader)
    text = "\U0001f600/a~2"
    octets = bytearray(text.encode())
    for read in _reads(fmt):
        handed = _caught(lambda read=read: read(text, 1))  # type: ignore[misc]
        assert handed[0] == "syntax"
        assert handed[1] is text
        assert handed[2:] == (1, 5, fmt, "ESCAPE", 3)
        handed = _caught(lambda read=read: read(octets, 4))  # type: ignore[misc]
        assert handed[1] is octets
        assert handed[2:] == (4, 8, fmt, "ESCAPE", 6)
        handed = _caught(lambda read=read: read("/aaaaaaa", 0, 99))  # type: ignore[misc]
        assert handed == ("length", "/aaaaaaa", 0, 8, fmt, "MAX_LENGTH", 8, 6)
        view = memoryview(b"/\xc3\xa9\xc3\xa9\xc3\xa9\xc3\xa9\xc3\xa9\xc3\xa9")
        handed = _caught(lambda read=read, view=view: read(view))  # type: ignore[misc]
        assert handed[1] is view
        assert handed[2:] == (0, 13, fmt, "MAX_LENGTH", 7, 6)
    assert reader.calls == 12


def test_a_read_refusal_of_a_minimum_is_handed_the_count_and_the_bound() -> None:
    fmt = JsonPointerFormat(min_length=4, read_refusal=Reader())
    assert _caught(lambda: fmt.read("/\U0001f600")) == (
        "length",
        "/\U0001f600",
        0,
        2,
        fmt,
        "MIN_LENGTH",
        2,
        4,
    )


def test_a_quiet_read_and_the_check_call_no_refusal_and_make_no_exception() -> None:
    reader, writer = Reader(), Writer()
    texts: list[str | bytes] = ["/a~2", "a", "/" + "a" * 9000, f"/{LONE}", "%zz", b"/a~2", b"x"]
    for form in ("text", "fragment"):
        fmt = JsonPointerFormat(form=form, read_refusal=reader, write_refusal=writer)
        for text in texts:
            with _no_exception_raised():
                assert fmt.try_read(text) is None
                assert fmt.try_read_str(text) is None
                assert fmt.try_read_value(text, lambda v, t: v, ()) is None
                assert fmt.is_valid(text) is False
                if isinstance(text, str):
                    assert fmt.is_writable_str(text) is False
            with _no_exception_raised():
                assert fmt.is_writable_value([LONE]) is False
                assert fmt.is_writable_value(["a" * 9000]) is False
                assert fmt.is_writable(JsonPointer(["a" * 9000])) is False
    assert (reader.calls, writer.calls) == (0, 0)


@contextmanager
def _no_exception_raised() -> Iterator[None]:
    # Every exception raised in a frame of Python is an event of the tracer, caught or not. The
    # frames held are this library's. Those of ltr8-unicode-units, which judges octets as UTF-8,
    # are not: its ``contextlib`` blocks end by a ``StopIteration``, and it finds the first fault
    # of ill-formed UTF-8 by a ``UnicodeDecodeError`` of the host that it catches.
    raised: list[str] = []

    def trace(frame: FrameType, event: str, argument: Any) -> Any:
        if event == "exception" and _LIBRARY in frame.f_code.co_filename:
            raised.append(f"{argument[0].__name__} in {frame.f_code.co_name}")
        return trace

    before = sys.gettrace()
    sys.settrace(trace)
    try:
        yield
    finally:
        sys.settrace(before)
    assert raised == []


def test_a_wrong_type_still_raises_from_a_quiet_read() -> None:
    for read in (STANDARD.try_read, STANDARD.try_read_str, STANDARD.is_valid):
        with pytest.raises(TypeError):
            read(["/a"])  # type: ignore[arg-type]
        with pytest.raises(TypeError):
            read("/a", 1.5)  # type: ignore[arg-type]


def test_a_write_refusal_is_handed_text_and_never_the_value() -> None:
    writer = Writer()
    fmt = JsonPointerFormat(max_length=4, write_refusal=writer)
    assert _caught(lambda: fmt.write_str("/a~2")) == ("syntax", "/a~2", fmt, "ESCAPE", 2)
    text = "/aaaa"
    assert _caught(lambda: fmt.write_str(text)) == ("length", fmt, "MAX_LENGTH", 5, 4)
    assert _caught(lambda: fmt.write(JsonPointer(["aaaa"]))) == (
        "length",
        fmt,
        "MAX_LENGTH",
        5,
        4,
    )
    assert _caught(lambda: fmt.write_value(["a", "bcd"])) == ("length", fmt, "MAX_LENGTH", 6, 4)
    # A lone surrogate is judged before the length, and is handed nothing of the tokens.
    assert _caught(lambda: fmt.write_value(["a" * 20, LONE])) == (
        "unwritable",
        fmt,
        "LONE_SURROGATE",
    )
    handed = _caught(lambda: fmt.write_str("/a~2"))
    assert handed[1] is not None
    fragment = JsonPointerFormat(form="fragment", min_length=8, write_refusal=writer)
    # The fragment's count is of the text it would write: the fewest escapes.
    assert _caught(lambda: fragment.write_value(["\U000000e9"])) == (
        "length",
        fragment,
        "MIN_LENGTH",
        7,
        8,
    )
    assert fragment.write_value(["\U000000e9" * 2]) == "/%C3%A9%C3%A9"


def test_the_librarys_refusals_hold_nothing_of_what_they_are_handed() -> None:
    secret = "/SECRET~2\U0001f600"
    short = JsonPointerFormat(max_length=3)
    short_fragment = JsonPointerFormat(form="fragment", max_length=3)
    # Each kind of text a caller gives, read and written, refused for each kind of refusal.
    for call in (
        lambda: STANDARD.read(secret),
        lambda: STANDARD.read(secret.encode()),
        lambda: STANDARD.read(bytearray(secret.encode())),
        lambda: STANDARD.read(memoryview(secret.encode())),
        lambda: STANDARD.read_str(secret),
        lambda: STANDARD.read_value(secret, _append, _none()),
        lambda: FRAGMENT.read("/SECRET ~"),
        lambda: FRAGMENT.read(b"/SECRET%7E2"),
        lambda: short.read(secret),
        lambda: short.read(secret.encode()),
        lambda: short_fragment.read("/SECRET"),
        lambda: STANDARD.write_str(secret),
        lambda: short.write_str("/SECRET"),
        lambda: short.write(JsonPointer(["SECRET"])),
        lambda: short.write_value(["SECRET"]),
        lambda: short_fragment.write(JsonPointer(["SECRET"])),
        lambda: short_fragment.write_value(["SECRET"]),
        lambda: STANDARD.write_value(["SECRET", LONE]),
        lambda: FRAGMENT.write_value(["SECRET", LONE]),
    ):
        with pytest.raises(
            (JsonPointerSyntaxError, JsonPointerConstraintError, JsonPointerTextError)
        ) as caught:
            call()
        error = caught.value
        assert type(error) in {
            JsonPointerSyntaxError,
            JsonPointerConstraintError,
            JsonPointerTextError,
        }
        assert "SECRET" not in str(error)
        assert "SECRET" not in repr(error.args)
        assert all(type(arg) in {str, int} for arg in error.args)
        assert error.__context__ is None
        assert error.__cause__ is None
        assert not hasattr(error, "__dict__") or "SECRET" not in repr(vars(error))
    # The library's refusal ignores what it is handed: the same error for any text.
    read = JsonPointerFormat.DEFAULT_READ_REFUSAL
    one = read.syntax("/a~2", 0, 4, STANDARD, "ESCAPE", 2)
    two = read.syntax(b"other", 1, 3, FRAGMENT, "ESCAPE", 2)
    assert one.args == two.args == ("the '~' at index 2 is not followed by '0' or '1'", "ESCAPE", 2)
    write = JsonPointerFormat.DEFAULT_WRITE_REFUSAL
    assert write.unwritable(STANDARD, "LONE_SURROGATE").args == (
        "a token holds a lone surrogate, which no UTF-8 encodes",
        "LONE_SURROGATE",
    )
    assert write.length(STANDARD, "MAX_LENGTH", 9, 4).args == (
        "the text is of more code points than max_length 4",
        "MAX_LENGTH",
        4,
        9,
    )


# Cases of the hub's suite at version 3, which the suite's run asks too, held here by their ids so
# that the library's own tests hold them without the suite: a write of tokens under options,
# refused for a length with the count of the text it would write, and a lone surrogate refused
# before any length. Each row is the case of that id, the tokens, the options and the answer: the
# text written, or the constraint and the count, or the reason.
_WRITES_OF_VERSION_3: list[tuple[str, str, dict[str, int], list[str], object]] = [
    ("pointer.write-set.3", "text", {"max_length": 12}, ["a" * 12], ("MAX_LENGTH", 13)),
    ("pointer.write-set.4", "text", {"min_length": 12}, ["a" * 10], ("MIN_LENGTH", 11)),
    (
        "pointer.write-set.7",
        "text",
        {"max_length": 12, "min_length": 12},
        ["a" * 10],
        ("MIN_LENGTH", 11),
    ),
    ("pointer.write-set.12", "text", {"max_length": 12}, [""] * 11 + ["a"], ("MAX_LENGTH", 13)),
    ("pointer.write-empty.2", "text", {"max_length": 0}, [""], ("MAX_LENGTH", 1)),
    ("pointer.write-empty.3", "text", {"min_length": 1}, [], ("MIN_LENGTH", 0)),
    ("pointer.write-empty.5", "text", {"max_length": 0, "min_length": 0}, [], ""),
    ("pointer.write-as-written.4", "text", {"min_length": 13}, ["~/~/~a"], ("MIN_LENGTH", 12)),
    ("pointer.write-as-written.6", "text", {"max_length": 3}, ["%", ""], "/%/"),
    ("fragment.write-as-written.6", "fragment", {"max_length": 3}, ["%", ""], ("MAX_LENGTH", 5)),
    ("fragment.write-as-written.9", "fragment", {"max_length": 4}, [" ~"], ("MAX_LENGTH", 6)),
    ("fragment.write-as-written.11", "fragment", {"min_length": 5}, [" ~"], "/%20~0"),
    ("pointer.write-wide.4", "text", {"max_length": 2}, ["\U0001f600"], "/\U0001f600"),
    ("fragment.write-wide.4", "fragment", {"max_length": 2}, ["\U0001f600"], ("MAX_LENGTH", 13)),
    ("pointer.write-wide.12", "text", {"min_length": 7}, ["\u00e9"], ("MIN_LENGTH", 2)),
    ("fragment.write-wide.12", "fragment", {"min_length": 7}, ["\u00e9"], "/%C3%A9"),
    (
        "pointer.write-wide.15",
        "text",
        {"max_length": 6, "min_length": 6},
        ["\u00e9", "\u20ac", "\U0001f600"],
        "/\u00e9/\u20ac/\U0001f600",
    ),
    (
        "fragment.write-wide.15",
        "fragment",
        {"max_length": 6, "min_length": 6},
        ["\u00e9", "\u20ac", "\U0001f600"],
        ("MAX_LENGTH", 30),
    ),
    ("pointer.write-wide.22", "text", {}, ["\U0001f600" * 1024], ("MAX_LENGTH", 1025)),
    ("fragment.write-wide.16", "fragment", {}, ["\U0001f600" * 700], ("MAX_LENGTH", 8401)),
    ("pointer-value-first.1", "text", {}, ["a" * 1024 + "\ud800"], "LONE_SURROGATE"),
    ("pointer-value-first.2", "text", {"max_length": 2}, ["ab\ud800"], "LONE_SURROGATE"),
    ("pointer-value-first.3", "text", {"max_length": 0}, ["\ud800"], "LONE_SURROGATE"),
    ("pointer-value-first.4", "text", {"min_length": 12}, ["\udc00"], "LONE_SURROGATE"),
    (
        "pointer-value-first.5",
        "text",
        {"max_length": 12, "min_length": 12},
        ["\udc00" * 20],
        "LONE_SURROGATE",
    ),
    (
        "pointer-value-first.6",
        "text",
        {"max_length": 5},
        ["\U0001f600" * 3, "\udfff"],
        "LONE_SURROGATE",
    ),
    ("pointer-value-first.7", "text", {"max_length": 12}, ["a\ud800"], "LONE_SURROGATE"),
    ("fragment-value-first.2", "fragment", {"max_length": 2}, ["ab\ud800"], "LONE_SURROGATE"),
    ("fragment-value-first.4", "fragment", {"min_length": 12}, ["\udc00"], "LONE_SURROGATE"),
    ("fragment-value-first.7", "fragment", {"max_length": 12}, ["a\ud800"], "LONE_SURROGATE"),
]


@pytest.mark.parametrize(
    ("form", "options", "tokens", "answer"),
    [row[1:] for row in _WRITES_OF_VERSION_3],
    ids=[row[0] for row in _WRITES_OF_VERSION_3],
)
def test_a_write_of_tokens_under_options_answers_as_version_3_of_the_suite_states(
    form: Any, options: dict[str, int], tokens: list[str], answer: object
) -> None:
    fmt = JsonPointerFormat(
        form=form, max_length=options.get("max_length"), min_length=options.get("min_length")
    )
    writes: list[Callable[[], str]] = [lambda: fmt.write_value(tokens)]
    checks = [fmt.is_writable_value(tokens)]
    if answer != "LONE_SURROGATE":
        pointer = JsonPointer(tokens)
        writes.append(lambda: fmt.write(pointer))
        checks.append(fmt.is_writable(pointer))
    assert checks == [isinstance(answer, str) and answer != "LONE_SURROGATE"] * len(checks)
    for write in writes:
        if answer == "LONE_SURROGATE":
            with pytest.raises(JsonPointerTextError) as unwritable:
                write()
            assert unwritable.value.reason == answer
        elif isinstance(answer, tuple):
            with pytest.raises(JsonPointerConstraintError) as length:
                write()
            bound = options.get(answer[0].lower(), 1024 if form == "text" else 8192)
            assert (length.value.constraint, length.value.count, length.value.bound) == (
                *answer,
                bound,
            )
        else:
            assert write() == answer
            assert fmt.read(answer).tokens == tuple(tokens)


def test_a_refused_write_answers_nothing_and_a_written_text_reads_back() -> None:
    random_ = random.Random(11)
    letters = ["a", "~", "/", "0", "1", "%", "#", " ", "\U000000e9", "\U0001f600", LONE, ""]
    checked = 0
    for _ in range(20_000):
        tokens = [
            "".join(random_.choice(letters) for _ in range(random_.randrange(0, 4)))
            for _ in range(random_.randrange(0, 4))
        ]
        form = random_.choice(["text", "fragment"])
        most = random_.choice([None, 0, 3, 8, 20])
        least = random_.choice([None, 0, 2, 5])
        if (least or 0) > (most if most is not None else 1024):
            continue
        fmt = JsonPointerFormat(form=form, max_length=most, min_length=least)  # type: ignore[arg-type]
        writable = fmt.is_writable_value(tokens)
        try:
            written = fmt.write_value(tokens)
        except (JsonPointerTextError, JsonPointerConstraintError):
            assert not writable
            continue
        assert writable
        checked += 1
        # What a format writes, it reads back to an equal value, through every read.
        pointer = fmt.read(written)
        assert pointer.tokens == tuple(tokens)
        assert fmt.write(pointer) == written
        assert fmt.is_writable(pointer)
        assert fmt.read_str(written) == fmt.write_str(written) == written
        assert fmt.read_value(written, _append, _none()) == tokens
        assert fmt.read(written.encode()) == pointer
    assert checked > 5_000


def test_what_a_format_reads_it_writes_but_where_a_bound_judges_the_spelling() -> None:
    random_ = random.Random(12)
    pieces = ["/", "a", "~0", "~1", "%41", "%2F", "%7E0", "%C3%A9", "\U000000e9", "-", "%25"]
    exceptions = 0
    for _ in range(20_000):
        text = "".join(random_.choice(pieces) for _ in range(random_.randrange(0, 6)))
        form = random_.choice(["text", "fragment"])
        least = random_.choice([None, 0, 3, 6, 10])
        fmt = JsonPointerFormat(form=form, min_length=least, max_length=30)  # type: ignore[arg-type]
        pointer = fmt.try_read(text)
        if pointer is None:
            assert not fmt.is_writable_str(text)
            continue
        # The text as read is written as given, under every option.
        assert fmt.write_str(text) == text
        if fmt.is_writable(pointer):
            assert fmt.read(fmt.write(pointer)) == pointer
            continue
        # The one exception: a fragment's fewest escapes, shorter than the minimum the text read
        # was within.
        exceptions += 1
        assert form == "fragment"
        shortest = pointer.fragment()
        assert len(shortest) < (least or 0) <= len(text)
        assert JsonPointerFormat(form="fragment").write(pointer) == shortest
    assert exceptions > 100


def test_the_text_form_has_one_text_so_no_bound_parts_a_read_and_its_write() -> None:
    for text in ("/a", "/~0~1", "", "/\U0001f600/", "/" + "a" * 9):
        for least in range(len(text) + 1):
            fmt = JsonPointerFormat(min_length=least, max_length=len(text))
            assert fmt.write(fmt.read(text)) == text


def test_a_fold_is_called_once_a_token_after_the_text_is_judged_and_never_answers_none() -> None:
    calls: list[str] = []

    def fold(value: int, token: str) -> int:
        calls.append(token)
        return value + 1

    assert STANDARD.read_value("/a/~1/", fold, 0) == 3
    assert calls == ["a", "/", ""]
    calls.clear()
    with pytest.raises(JsonPointerSyntaxError):
        STANDARD.read_value("/a/b~2", fold, 0)
    assert STANDARD.try_read_value("/a/b~2", fold, 0) is None
    assert calls == []
    # A ``%2F`` is a ``/``, which separates tokens, and ``~1`` is the ``/`` within one.
    assert FRAGMENT.read_value("/a~1b%2F%C3%A9", _append, _none()) == ["a/b", "\U000000e9"]
    assert STANDARD.read_value("", fold, 7) == 7
    # A fold that answers None breaks its type, and is held to it at run time.
    nothing: Any = lambda v, t: None  # noqa: E731
    reads: list[Callable[..., object]] = [STANDARD.read_value, STANDARD.try_read_value]
    for read in reads:
        with pytest.raises(TypeError, match=r"^the fold's last value is None"):
            read("", fold, None)
        with pytest.raises(TypeError, match=r"^the fold's last value is None"):
            read("/a", nothing, 0)
    # A None between is passed on: only the last value is the read's.
    between: Any = lambda v, t: None if v == 0 else 5  # noqa: E731
    assert STANDARD.read_value("/a/b", between, 0) == 5


def test_octets_are_read_in_place_and_a_bytearray_is_let_go() -> None:
    buffer = bytearray(b"xx/a/%C3%A9yy")
    assert FRAGMENT.read(buffer, 2, 11).tokens == ("a", "\U000000e9")
    assert FRAGMENT.read_str(memoryview(buffer), 2, 11) == "/a/%C3%A9"
    assert STANDARD.read(b"/caf\xc3\xa9").tokens == ("caf\U000000e9",)
    assert STANDARD.read_str(b"/caf\xc3\xa9") == "/caf\U000000e9"
    # No view of it is held after a read, a refused one among them.
    with pytest.raises(JsonPointerSyntaxError):
        STANDARD.read(buffer)
    buffer.extend(b"more")
    del buffer[:]
    # Nor after a read that raises from within, while its error and the error's frames are held.
    buffer.extend(b"/a/b")
    with pytest.raises(TypeError) as caught_type:
        STANDARD.read(buffer, 1.5)  # type: ignore[arg-type]
    held = caught_type.value
    buffer.extend(b"more")
    del buffer[:]
    assert held.__traceback__ is not None
    # A view of more than one dimension is read as the bytes it holds, and its range and its count
    # are of octets, and not of its first dimension.
    square = memoryview(b"/a/b").cast("B", (2, 2))
    assert len(square) == 2
    assert STANDARD.read(square).tokens == ("a", "b")
    assert STANDARD.read_str(square, 2) == "/b"
    assert STANDARD.try_read_str(square, 0, 2) == "/a"
    assert FRAGMENT.read(memoryview(b"/a%41").cast("B", (5, 1))).tokens == ("aA",)
    with pytest.raises(JsonPointerConstraintError) as length:
        JsonPointerFormat(max_length=3).read(square)
    assert (length.value.bound, length.value.count) == (3, 4)
    # An octet beyond ASCII is a character a fragment does not admit; in a pointer it is UTF-8.
    with pytest.raises(JsonPointerSyntaxError) as caught:
        FRAGMENT.read("/\U000000e9".encode())
    assert (caught.value.reason, caught.value.index) == ("CHARACTER", 1)
    with pytest.raises(JsonPointerSyntaxError) as caught:
        STANDARD.read(b"/a\xed\xa0\x80")
    assert (caught.value.reason, caught.value.index) == ("ENCODING", 2)
    with pytest.raises(JsonPointerSyntaxError) as caught:
        STANDARD.read("/\U0001f600~".encode())
    assert (caught.value.reason, caught.value.index) == ("ESCAPE", 5)


def test_the_text_as_given_is_the_range_read_quiet_or_not() -> None:
    # Of a range, the quiet read answers the range and not the text from its start, as the read
    # that raises does.
    for fmt, whole, pos, endpos, given in (
        (STANDARD, "xx/a/b~0yy", 2, 8, "/a/b~0"),
        (FRAGMENT, "#?/a%41#", 2, 7, "/a%41"),
        (STANDARD, "\U0001f600/\u00e9", 1, 3, "/\u00e9"),
    ):
        assert fmt.read_str(whole, pos, endpos) == given
        assert fmt.try_read_str(whole, pos, endpos) == given
        octets = whole.encode()
        start = len(whole[:pos].encode())
        stop = start + len(given.encode())
        assert fmt.read_str(octets, start, stop) == given
        assert fmt.try_read_str(bytearray(octets), start, stop) == given
        assert fmt.try_read_str(memoryview(octets), start, stop) == given


def test_a_format_is_shared_between_threads() -> None:
    fmt = JsonPointerFormat(form="fragment", max_length=64)
    texts = [f"/a{n}/%C3%A9" for n in range(200)]
    errors: list[BaseException] = []

    def work() -> None:
        try:
            for text in texts * 20:
                assert fmt.read(text).tokens[1] == "\U000000e9"
                assert fmt.write(fmt.read(text)) == text
        except BaseException as error:
            errors.append(error)

    threads = [threading.Thread(target=work) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert errors == []


# A caller that binds a field's type to one read and one write, by shape and with no table of
# names, as a serializer of a schema would.


def _bindings(fmt: JsonPointerFormat) -> dict[str, tuple[Callable[..., Any], Callable[..., Any]]]:
    """For each type a read answers, the one read of a text and the one write of that type."""
    reads: dict[Any, list[Callable[..., Any]]] = {}
    writes: dict[Any, list[Callable[..., Any]]] = {}
    for name, member in inspect.getmembers(fmt, inspect.ismethod):
        if name.startswith("_"):
            continue
        hints = get_type_hints(member)
        parameters = list(inspect.signature(member).parameters.values())
        answer = hints.get("return")
        # A quiet read answers a union with None, and the check a bool: neither is a read bound.
        shape = [p.name for p in parameters] == ["text", "pos", "endpos"]
        if shape and answer is not bool and not getattr(answer, "__args__", None):
            reads.setdefault(answer, []).append(member)
        if (
            len(parameters) == 1
            and answer is str
            and parameters[0].kind is parameters[0].POSITIONAL_ONLY
        ):
            written = hints[parameters[0].name]
            if inspect.isclass(written):
                writes.setdefault(written, []).append(member)
    assert all(len(found) == 1 for found in [*reads.values(), *writes.values()]), (reads, writes)
    return {answer.__name__: (found[0], writes[answer][0]) for answer, found in reads.items()}


class Path:
    """A type of the caller's own, which binds through the fold and the write by tokens."""

    def __init__(self, *steps: str) -> None:
        self.steps = steps

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Path) and other.steps == self.steps

    def __hash__(self) -> int:
        return hash(self.steps)


def test_a_caller_binds_each_type_by_shape() -> None:
    for fmt in (STANDARD, FRAGMENT, JsonPointerFormat(form="fragment", max_length=20)):
        bound = _bindings(fmt)
        assert sorted(bound) == ["JsonPointer", "str"]
        read, write = bound["JsonPointer"]
        pointer = read("/a/b")
        assert write(pointer) == "/a/b"
        read_str, write_str = bound["str"]
        assert write_str(read_str("/a/b")) == "/a/b"

        # The caller's own type, through the value function inserted when the binding is made.
        def read_path(text: str, fmt: JsonPointerFormat = fmt) -> Path:
            return fmt.read_value(text, lambda p, t: Path(*p.steps, t), Path())

        def write_path(path: Path, fmt: JsonPointerFormat = fmt) -> str:
            return fmt.write_value(path.steps)

        path = read_path("/x/~1y")
        assert path == Path("x", "/y")
        assert read_path(write_path(path)) == path
