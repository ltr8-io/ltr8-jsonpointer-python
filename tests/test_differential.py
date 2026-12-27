"""
The library against ``tests/reference.py``, a second reading of the contract that shares no code
with it, over every short text of a small alphabet and over random texts, each with the faults of
every layer, with and without options, whole and as a part of a larger text. Each count of texts
is asserted, so that a loop that stops early is seen.
"""

import itertools
import random
from collections.abc import Iterator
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
from tests import FRAGMENT, LONE, STANDARD, reference
from tests.suite_reader import Accepted, Broken, Refused
from tests.test_conformance_suite import _cases

# What a text of a pointer is made of: the separators, the escapes, digits, ASCII and beyond it, a
# character of each length of UTF-8, and a lone surrogate.
POINTER_ALPHABET = ["/", "~", "0", "1", "a", "\U000000e9", "\U0001f600", LONE]
# What a fragment is made of: the separators, the percent and its digits in both cases, the
# octets that begin and continue a sequence of UTF-8, what the grammar does not admit.
FRAGMENT_ALPHABET = ["/", "~", "%", "7", "E", "3", "0", "C", "8", "a", "#", "\U000000e9"]
# Texts of percent-encoded octets, for long ones that are mostly well formed.
PIECES = [
    "/", "~0", "~1", "~", "%7E", "%7e", "%2F", "%30", "%31", "%C3%A9", "%E2%82%AC",
    "%F0%9F%98%80", "%ED%A0%80", "%C0%80", "%FF", "%80", "%F4%90%80%80", "%E3%81", "%", "%G0",
    "a", "A", "z", "0", "9", "-", "_", ".", "!", "'", "(", "?", "#", " ", "\U000000e9", LONE,
]  # fmt: skip


def _code_points(text: str) -> list[int]:
    return [ord(c) for c in text]


def _answer(read: Any, text: str, *arguments: int) -> reference.Outcome:
    try:
        pointer = read(text, *arguments)
    except JsonPointerSyntaxError as error:
        return ("refused", error.reason, error.index)
    except JsonPointerConstraintError as error:
        return ("broken", error.constraint)
    assert type(pointer) is JsonPointer
    return ("read", pointer.tokens)


def _texts(alphabet: list[str], longest: int) -> Iterator[str]:
    for length in range(longest + 1):
        for letters in itertools.product(alphabet, repeat=length):
            yield "".join(letters)


def _random_texts(pieces: list[str], count: int, seed: int) -> Iterator[str]:
    random_ = random.Random(seed)
    for _ in range(count):
        yield "".join(random_.choice(pieces) for _ in range(random_.randrange(1, 12)))


def _check_pointer(text: str) -> None:
    expected = reference.read_pointer(_code_points(text))
    assert _answer(STANDARD.read_json_pointer, text) == expected, repr(text)
    assert _answer(JsonPointerFormat().read_json_pointer, text) == expected, repr(text)
    assert STANDARD.is_valid(text) is (expected[0] == "read"), repr(text)
    if expected[0] == "read":
        pointer = STANDARD.read_json_pointer(text)
        assert str(pointer) == text == reference.write_pointer(expected[1])
        assert pointer.fragment() == reference.write_fragment(expected[1])


def _check_fragment(text: str) -> None:
    expected = reference.read_fragment(_code_points(text))
    assert _answer(FRAGMENT.read_json_pointer, text) == expected, repr(text)
    assert _answer(JsonPointerFormat(form="fragment").read_json_pointer, text) == expected, repr(
        text
    )
    assert FRAGMENT.is_valid(text) is (expected[0] == "read"), repr(text)
    if expected[0] == "read":
        assert JsonPointer(expected[1]).fragment() == reference.write_fragment(expected[1])
        assert FRAGMENT.read_json_pointer(JsonPointer(expected[1]).fragment()) == JsonPointer(
            expected[1]
        )


def test_every_text_of_the_pointer_alphabet_to_six_characters() -> None:
    count = 0
    for text in _texts(POINTER_ALPHABET, 6):
        _check_pointer(text)
        count += 1
    assert count == sum(8**n for n in range(7)) == 299_593


def test_every_text_of_the_fragment_alphabet_to_five_characters() -> None:
    count = 0
    for text in _texts(FRAGMENT_ALPHABET, 5):
        _check_fragment(text)
        count += 1
    assert count == sum(12**n for n in range(6)) == 271_453


def test_random_texts_of_pieces_of_a_pointer_and_a_fragment() -> None:
    count = 0
    for text in _random_texts(PIECES, 60_000, 1):
        _check_pointer(text)
        _check_fragment(text)
        count += 1
    # The same pieces are the faults of both: the verdicts are of each kind.
    kinds = {
        (reference.read_fragment(_code_points(text))[:2]) for text in _random_texts(PIECES, 2000, 1)
    }
    assert {kind[1] for kind in kinds if kind[0] == "refused"} == {
        "CHARACTER",
        "PERCENT",
        "ENCODING",
        "START",
        "ESCAPE",
    }
    assert count == 60_000


def test_random_texts_of_every_code_point() -> None:
    random_ = random.Random(2)
    count = 0
    for _ in range(40_000):
        size = random_.randrange(0, 10)
        points = [
            random_.choice([0x2F, 0x7E, 0x30, 0x31, 0x25, random_.randrange(0, 0x110000)])
            for _ in range(size)
        ]
        text = "".join(map(chr, points))
        _check_pointer(text)
        _check_fragment(text)
        count += 1
    assert count == 40_000


def test_a_part_of_a_larger_text_is_read_as_the_text_alone_is() -> None:
    random_ = random.Random(3)
    count = 0
    for text in itertools.chain(_texts(POINTER_ALPHABET[:5], 4), _random_texts(PIECES, 20_000, 4)):
        before = "".join(random_.choice(PIECES) for _ in range(random_.randrange(0, 3)))
        after = "".join(random_.choice(PIECES) for _ in range(random_.randrange(0, 3)))
        start = len(before)
        end = start + len(text)
        larger = before + text + after
        for read, form in (
            (STANDARD.read_json_pointer, reference.read_pointer),
            (FRAGMENT.read_json_pointer, reference.read_fragment),
        ):
            expected = form(_code_points(text), start)
            assert _answer(read, larger, start, end) == expected, (larger, start, end)
        count += 1
    assert count == sum(5**n for n in range(5)) + 20_000


def test_options_on_random_texts() -> None:
    random_ = random.Random(5)
    count = 0
    for _ in range(40_000):
        text = "".join(random_.choice(PIECES) for _ in range(random_.randrange(0, 8)))
        least = random_.choice([None, 0, 1, 3, 8, 20])
        most = random_.choice([None, 0, 1, 3, 8, 20, 1024, 8192])
        for fmt, made, form in (
            ("pointer", "text", reference.read_pointer),
            ("fragment", "fragment", reference.read_fragment),
        ):
            ceiling = reference.DEFAULT[fmt] if most is None else most
            if least is not None and least > ceiling:
                with pytest.raises(ValueError, match="min_length is above max_length"):
                    JsonPointerFormat(form=made, min_length=least, max_length=most)  # type: ignore[arg-type]
                continue
            options = {
                name: number
                for name, number in (("min_length", least), ("max_length", most))
                if number is not None
            }
            expected = form(_code_points(text), 0, least, most)
            parser = JsonPointerFormat(form=made, **options)  # type: ignore[arg-type]
            assert _answer(parser.read_json_pointer, text) == expected, (text, options)
            count += 1
    assert count == 63_356


def test_the_length_is_the_code_points_at_each_edge() -> None:
    for character in ("a", "\U000000e9", "\U000020ac", "\U0001f600", LONE):
        for count in range(1, 6):
            text = "/" + character * count
            size = 1 + count
            for most in (size - 1, size, size + 1):
                for least in (size - 1, size, size + 1):
                    if least > most:
                        continue
                    expected = reference.read_pointer(_code_points(text), 0, least, most)
                    got = _answer(
                        JsonPointerFormat(min_length=least, max_length=most).read_json_pointer, text
                    )
                    assert got == expected, (text, least, most)


def test_the_tokens_of_a_pointer_are_written_and_read_back() -> None:
    random_ = random.Random(6)
    letters = ["a", "~", "/", "0", "1", "\U000000e9", "\U0001f600", "%", "#", " ", ""]
    for _ in range(20_000):
        tokens = tuple(
            "".join(random_.choice(letters) for _ in range(random_.randrange(0, 4)))
            for _ in range(random_.randrange(0, 4))
        )
        pointer = JsonPointer(tokens)
        assert str(pointer) == reference.write_pointer(tokens)
        assert pointer.fragment() == reference.write_fragment(tokens)
        assert pointer.tokens == tokens
        assert STANDARD.read_json_pointer(str(pointer)) == pointer
        assert FRAGMENT.read_json_pointer(pointer.fragment()) == pointer
        if tokens:
            parent = pointer.parent
            assert parent is not None
            assert parent.tokens == tokens[:-1]
            assert parent.child(tokens[-1]) == pointer
        else:
            assert pointer.parent is None


def test_array_indexes_of_short_tokens_of_every_kind_of_digit() -> None:
    alphabet = ["0", "1", "9", "-", "+", " ", "a", "\U00000660", "\U000000b2", "\n", "\U0000ff11"]
    count = 0
    for token in _texts(alphabet, 4):
        count += 1
        is_index, value = reference.array_index(token)
        assert is_array_index(token) is is_index, repr(token)
        assert array_index(token) == value, repr(token)
        assert is_after_last(token) is (token == "-")
    assert count == sum(11**n for n in range(5))
    for digits in (
        "9007199254740990",
        "9007199254740991",
        "9007199254740992",
        "9999999999999999",
        "10000000000000000",
        "0" * 20,
        "1" + "0" * 40,
    ):
        assert (is_array_index(digits), array_index(digits)) == reference.array_index(digits)


def test_the_reference_answers_every_case_of_the_suite_as_the_suite_states_it() -> None:
    # The second reading is itself held to the contract: it answers each case of text, as the cases
    # state it, before the library is held to it.
    count = 0
    for case in _cases():
        if case.text is None or case.format == "array-index":
            continue
        read = reference.read_pointer if case.format == "pointer" else reference.read_fragment
        got = read(
            _code_points(case.text),
            0,
            case.options.get("min_length"),
            case.options.get("max_length"),
        )
        match case.outcome:
            case Refused(reason, index):
                assert got == ("refused", reason, index), case.id
            case Broken(constraint):
                assert got == ("broken", constraint.upper()), case.id
            case Accepted(value):
                assert got == ("read", tuple(value)), case.id
                written = (
                    reference.write_pointer
                    if case.format == "pointer"
                    else reference.write_fragment
                )(tuple(value))
                assert written == case.outcome.written, case.id
            case _:
                raise AssertionError(case.id)
        count += 1
    assert count == 2_687
    for case in _cases():
        if case.format == "array-index" and isinstance(case.outcome, Accepted):
            stated = case.outcome.value
            assert case.text is not None
            assert reference.array_index(case.text) == (stated["array_index"], stated.get("value"))


def test_a_fault_in_a_long_fragment_of_escapes_is_found_where_the_second_reading_finds_it() -> None:
    # The index of a fault is of the character that writes the octet, found by halving the number
    # of escapes before it: held to the second reading over long texts with a fault in each place.
    random_ = random.Random(7)
    good = ["a", "%41", "%C3%A9", "%E2%82%AC", "%F0%9F%98%80", "%7E0", "~1", "%2F", "-", "%25"]
    faults = ["%80", "%C3%28", "%ED%A0%80", "%7E", "~", "%E3%81", "%F4%90%80%80", "%FF"]
    count = 0
    for _ in range(4000):
        before = "".join(random_.choice(good) for _ in range(random_.randrange(0, 40)))
        after = "".join(random_.choice(good) for _ in range(random_.randrange(0, 10)))
        text = "/" + before + random_.choice(faults) + after
        _check_fragment(text)
        # And as a part of a larger text, whose index counts from its start.
        _check_fragment("/" + before + "%7E")
        count += 1
    assert count == 4000
