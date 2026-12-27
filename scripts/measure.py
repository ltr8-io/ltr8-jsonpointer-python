"""
Measures what a read costs at the greatest lengths the options admit, and what a refusal costs at
its worst: the time of one call, the best of five runs of many, and the peak of memory that Python
allocated (``tracemalloc``) beyond the text that is given. It prints a table and asserts nothing
about the clock: no test of the library holds one.

    python scripts/measure.py

The answer of each call is checked before its clock starts, the reason and the index of a refusal
among them, so that what is timed is the call that is named. It reads the library in ``src/`` of
this checkout.
"""

import contextlib
import gc
import sys
import time
import tracemalloc
from collections.abc import Callable
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ltr8.jsonpointer import (
    JsonPointerFormat,
    JsonPointerParserError,
    JsonPointerSyntaxError,
    array_index,
)

WIDE_POINTER = JsonPointerFormat(max_length=8192)
WIDE_FRAGMENT = JsonPointerFormat(form="fragment", max_length=65536)
STANDARD = JsonPointerFormat.STANDARD
FRAGMENT = JsonPointerFormat.FRAGMENT
LAST = chr(0xD800)


def _tokens(points: int, token: str) -> str:
    """A pointer of tokens of one text, of this many code points or the nearest below."""
    size = 1 + len(token)
    return ("/" + token) * (points // size)


def _result(call: Callable[[], Any]) -> tuple[str, Any]:
    """What a call answers, as the name of a kind and what is checked."""
    try:
        answer = call()
    except JsonPointerSyntaxError as error:
        return "refused", (error.reason, error.index)
    except JsonPointerParserError as error:
        return "constrained", getattr(error, "constraint", None)
    return "read", answer


def _time(call: Callable[[], Any], expected: tuple[str, Any], runs: int) -> float:
    """Seconds of one call. The answer is checked first, and the clock never sees a check."""
    got = _result(call)
    if got[0] != expected[0] or (expected[1] is not None and got[1] != expected[1]):
        raise SystemExit(f"the call answers {got}, and not {expected}")
    best = float("inf")
    for _ in range(5):
        gc.collect()
        gc.disable()
        try:
            started = time.perf_counter()
            for _ in range(runs):
                with contextlib.suppress(JsonPointerParserError):
                    call()
            elapsed = time.perf_counter() - started
        finally:
            gc.enable()
        best = min(best, elapsed / runs)
    return best


def _peak(call: Callable[[], Any]) -> int:
    """The bytes allocated at the most during one call, beyond what was held before it."""
    gc.collect()
    tracemalloc.start()
    try:
        base = tracemalloc.get_traced_memory()[0]
        kept = _result(call)
        peak = tracemalloc.get_traced_memory()[1] - base
        del kept
    finally:
        tracemalloc.stop()
    return peak


def _rows() -> list[tuple[str, Callable[[], Any], tuple[str, Any], int]]:
    # Every text is made here, and no call makes one: what is timed is the call alone.
    read = "read", None
    ascii_pointer = (_tokens(1024, "ab") + "/")[:1024]
    big_pointer = "/" + "a" * 8191
    tilde_last = "/" + "a" * 8190 + "~"
    surrogate_last = "/" + "a" * 8188 + LAST
    wide_pointer = "/" + "\U0001f600" * 8191
    wide_tilde = "/" + "\U0001f600" * 8190 + "~"
    fragment = "/" + "a" * 8191
    big_fragment = "/" + "a" * 65535
    character_last = "/" + "a" * 65534 + "#"
    percent_last = "/" + "a" * 65534 + "%"
    escaped = "/aaa" + "%C3%A9" * 10_922
    octet_last = "/aaa" + "%C3%A9" * 10_921 + "%C3%28"
    escape_last = "/aaaaaa" + "%C3%A9" * 10_921 + "%7E"
    tildes = "/" + "~0" * 4095 + "a"
    tildes_last = "/" + "~0" * 4095 + "~"
    wide_tildes = "/" + "\U000000e9~0" * 2730 + "a"
    wide_tildes_last = "/" + "\U000000e9~0" * 2730 + "~"
    equals = "/" + "=" * 65532 + "%41"
    interleaved = "/" + "a%41" * 16383 + "aa" + "#"
    interleaved_read = "/" + "a%41" * 16383 + "aa" + "a"
    interleaved_percent = "/" + "a%41" * 16383 + "aa" + "%"
    part = "x" * 1_000_000 + "/ab" + "x" * 1_000_000
    big_octets = big_pointer.encode()
    wide_octets = bytearray(wide_pointer.encode())
    fragment_octets = big_fragment.encode()
    escaped_octets = memoryview(escaped.encode())
    written = WIDE_POINTER.read_json_pointer(big_pointer)
    written_tokens = list(written.tokens)
    written_wide = WIDE_POINTER.read_json_pointer(wide_tildes)
    part_octets = part.encode()
    return [
        (
            "octets: pointer of 8,192 code points",
            lambda: WIDE_POINTER.read_json_pointer(big_octets),
            read,
            20000,
        ),
        (
            "octets: pointer of 8,192 code points, in characters of four",
            lambda: WIDE_POINTER.read_json_pointer(wide_octets),
            read,
            5000,
        ),
        (
            "octets: fragment of 65,536 code points",
            lambda: WIDE_FRAGMENT.read_json_pointer(fragment_octets),
            read,
            5000,
        ),
        (
            "octets: fragment of 65,536 code points, `%C3%A9` repeated",
            lambda: WIDE_FRAGMENT.read_json_pointer(escaped_octets),
            read,
            500,
        ),
        (
            "octets: a part of a document of two million octets",
            lambda: STANDARD.read_json_pointer(part_octets, 1_000_000, 1_000_003),
            read,
            100000,
        ),
        (
            "write: pointer of 8,192 code points",
            lambda: WIDE_POINTER.write_json_pointer(written),
            ("read", None),
            20000,
        ),
        (
            "write: tokens of a pointer of 8,192 code points",
            lambda: WIDE_POINTER.write_value(written_tokens),
            ("read", None),
            20000,
        ),
        (
            "write: fragment of `\u00e9~0` repeated, 8,192 code points of pointer",
            lambda: WIDE_FRAGMENT.write_json_pointer(written_wide),
            ("read", None),
            2000,
        ),
        (
            "pointer of 1,024 code points",
            lambda: STANDARD.read_json_pointer(ascii_pointer),
            read,
            20000,
        ),
        (
            "pointer of 8,192 code points",
            lambda: WIDE_POINTER.read_json_pointer(big_pointer),
            read,
            20000,
        ),
        (
            "pointer of 8,192 code points, in characters of four",
            lambda: WIDE_POINTER.read_json_pointer(wide_pointer),
            read,
            20000,
        ),
        (
            "fragment of 8,192 code points",
            lambda: FRAGMENT.read_json_pointer(fragment),
            read,
            20000,
        ),
        (
            "fragment of 65,536 code points",
            lambda: WIDE_FRAGMENT.read_json_pointer(big_fragment),
            read,
            5000,
        ),
        (
            "fragment of 65,536 code points, `%C3%A9` repeated",
            lambda: WIDE_FRAGMENT.read_json_pointer(escaped),
            read,
            500,
        ),
        (
            "pointer of 8,192 code points, `~0` repeated",
            lambda: WIDE_POINTER.read_json_pointer(tildes),
            read,
            20000,
        ),
        (
            "pointer of 8,192 code points, `\u00e9~0` repeated",
            lambda: WIDE_POINTER.read_json_pointer(wide_tildes),
            read,
            20000,
        ),
        (
            "fragment of 65,536 code points, `=` repeated, `%41` last",
            lambda: WIDE_FRAGMENT.read_json_pointer(equals),
            read,
            500,
        ),
        (
            "fragment of 65,536 code points, `a%41` repeated",
            lambda: WIDE_FRAGMENT.read_json_pointer(interleaved_read),
            read,
            500,
        ),
        (
            "a part of a document of two million characters",
            lambda: STANDARD.read_json_pointer(part, 1_000_000, 1_000_003),
            read,
            100000,
        ),
        (
            "refused: 8,192 code points, the `~` last",
            lambda: WIDE_POINTER.read_json_pointer(tilde_last),
            ("refused", ("ESCAPE", 8191)),
            20000,
        ),
        (
            "refused: 8,192 code points, `~0` repeated, the `~` last",
            lambda: WIDE_POINTER.read_json_pointer(tildes_last),
            ("refused", ("ESCAPE", 8191)),
            20000,
        ),
        (
            "refused: 8,192 code points, `\u00e9~0` repeated, the `~` last",
            lambda: WIDE_POINTER.read_json_pointer(wide_tildes_last),
            ("refused", ("ESCAPE", 8191)),
            20000,
        ),
        (
            "refused: fragment of 65,536 code points, `a%41` repeated, a `#` last",
            lambda: WIDE_FRAGMENT.read_json_pointer(interleaved),
            ("refused", ("CHARACTER", 65535)),
            500,
        ),
        (
            "refused: fragment of 65,536 code points, `a%41` repeated, a `%` last",
            lambda: WIDE_FRAGMENT.read_json_pointer(interleaved_percent),
            ("refused", ("PERCENT", 65535)),
            500,
        ),
        (
            "refused: 8,192 code points, a lone surrogate last",
            lambda: WIDE_POINTER.read_json_pointer(surrogate_last),
            ("refused", ("ENCODING", 8189)),
            20000,
        ),
        (
            "refused: 8,192 code points, in characters of four, the `~` last",
            lambda: WIDE_POINTER.read_json_pointer(wide_tilde),
            ("refused", ("ESCAPE", 8191)),
            20000,
        ),
        (
            "refused: fragment of 65,536 code points, a character last",
            lambda: WIDE_FRAGMENT.read_json_pointer(character_last),
            ("refused", ("CHARACTER", 65535)),
            5000,
        ),
        (
            "refused: fragment of 65,536 code points, a `%` last",
            lambda: WIDE_FRAGMENT.read_json_pointer(percent_last),
            ("refused", ("PERCENT", 65535)),
            5000,
        ),
        (
            "refused: fragment of 65,536 code points, `%C3%A9` repeated, a fault of UTF-8 last",
            lambda: WIDE_FRAGMENT.read_json_pointer(octet_last),
            ("refused", ("ENCODING", 65530)),
            500,
        ),
        (
            "refused: fragment of 65,536 code points, `%C3%A9` repeated, the `~` last",
            lambda: WIDE_FRAGMENT.read_json_pointer(escape_last),
            ("refused", ("ESCAPE", 65533)),
            500,
        ),
    ]


def main() -> None:
    print(f"Python {sys.version.split()[0]}")
    print(f"{'what':<82} {'time':>10} {'memory':>12}")
    for name, call, expected, runs in _rows():
        seconds = _time(call, expected, runs)
        peak = _peak(call)
        print(f"{name:<82} {seconds * 1e6:>7.1f} us {peak:>9} B")
    # A refusal for the length, of a text of any size, costs a comparison.
    for name, text in (
        ("refused for its length: 100,000,000 characters of ASCII", "a" * 100_000_000),
        ("refused for its length: 50,000,000 characters of two octets", "\U000000e9" * 50_000_000),
    ):
        seconds = _time(
            lambda text=text: WIDE_POINTER.read_json_pointer(text),
            ("constrained", "MAX_LENGTH"),
            100000,
        )
        peak = _peak(lambda text=text: WIDE_POINTER.read_json_pointer(text))
        print(f"{name:<82} {seconds * 1e6:>7.2f} us {peak:>9} B")
    # An array index of a million digits.
    digits = "9" * 1_000_000
    seconds = _time(lambda: array_index(digits), ("read", None), 200)
    print(f"{'array_index of 1,000,000 digits':<82} {seconds * 1e6:>7.1f} us")
    print(f"{'a JsonPointer, held beyond its text':<82} {_held():>20} B")


def _held() -> int:
    text = "/" + "a" * 1000
    return sys.getsizeof(STANDARD.read_json_pointer(text))


if __name__ == "__main__":
    main()
