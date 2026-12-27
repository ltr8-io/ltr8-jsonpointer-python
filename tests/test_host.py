"""
What the standard library answers that RFC 6901 does not, each shown so that the README's account of
it is true, and what the library takes from the host held against the contract on each Python.
"""

import itertools
import re
import urllib.parse

import pytest

from ltr8.jsonpointer import JsonPointer, JsonPointerSyntaxError
from ltr8.jsonpointer._read import _FRAGMENT, _unescape
from tests import FRAGMENT, STANDARD, reference

SAFE = "-._~!$&'()*+,;=:@/?"


def _percent(octets: list[int]) -> str:
    return "".join(f"%{octet:02X}" for octet in octets)


def _compare(octets: list[int]) -> None:
    """The library's answer to a fragment of these octets, and the second reading's."""
    text = "/" + _percent(octets)
    expected = reference.read_fragment([ord(c) for c in text])
    try:
        got: reference.Outcome = ("read", FRAGMENT.read_json_pointer(text).tokens)
    except JsonPointerSyntaxError as error:
        got = ("refused", error.reason, error.index)
    assert got == expected, text


def test_the_hosts_decoder_agrees_with_table_3_7_over_every_pair_of_octets() -> None:
    # Every leading octet from 00 to FF with every second octet, alone, after a whole character of
    # each length, and before a character, and at the end of the text.
    prefixes: tuple[list[int], ...] = (
        [],
        [0x61],
        [0xC3, 0xA9],
        [0xE2, 0x82, 0xAC],
        [0xF0, 0x9F, 0x98, 0x80],
    )
    count = 0
    for first, second in itertools.product(range(256), repeat=2):
        for prefix in prefixes:
            _compare([0x2F, *prefix, first, second])
            count += 1
        _compare([0x2F, first, second, 0x61])
        count += 1
    assert count == 256 * 256 * 6


def test_the_hosts_decoder_agrees_with_table_3_7_over_sequences_of_three_and_four() -> None:
    edges = [0x00, 0x2F, 0x7F, 0x80, 0x8F, 0x90, 0x9F, 0xA0, 0xBF, 0xC0, 0xC2, 0xE0, 0xF0, 0xFF]
    count = 0
    for first in range(0x80, 0x100):
        for second in edges:
            for third in range(256):
                _compare([0x2F, first, second, third])
                count += 1
            for third, fourth in itertools.product(edges, repeat=2):
                _compare([0x2F, first, second, third, fourth])
                count += 1
    assert count == 128 * 14 * (256 + 196)


def test_every_character_is_read_back_by_the_hosts_decoder_and_the_table_alike() -> None:
    for code_point in range(0x110000):
        if 0xD800 <= code_point < 0xE000:
            continue
        octets = list(chr(code_point).encode("utf-8"))
        text = "/" + _percent(octets)
        if chr(code_point) not in "/~":
            assert FRAGMENT.read_json_pointer(text).tokens == (chr(code_point),)
        assert reference.utf8_fault(octets) is None
        assert reference.decode_utf8(octets) == [code_point]
        assert reference.encode_utf8(code_point) == octets


def test_the_fragment_written_is_what_quote_writes_for_every_character() -> None:
    for code_point in range(0x110000):
        if 0xD800 <= code_point < 0xE000 or chr(code_point) in "/~":
            continue
        token = chr(code_point)
        assert JsonPointer([token]).fragment() == "/" + urllib.parse.quote(token, safe=SAFE)


def test_unquote_and_urlsplit_read_what_a_fragment_does_not_admit() -> None:
    assert urllib.parse.unquote("/a%zz b#[") == "/a%zz b#["
    assert urllib.parse.unquote("/%80") == "/\U0000fffd"
    assert urllib.parse.unquote_to_bytes("/%80") == b"/\x80"
    assert urllib.parse.urlsplit("#/a%2Fb").fragment == "/a%2Fb"
    assert urllib.parse.urlsplit("http://x/#/a[b").fragment == "/a[b"
    for text in ("/a%zz", "/a b", "/a[", "/%80", "/\U000000e9"):
        assert not FRAGMENT.is_valid(text)


def test_a_pattern_of_re_reads_a_line_end_after_a_token_that_the_grammar_does_not() -> None:
    # ``$`` matches before a trailing line feed, and ``\\d`` takes the digits of every script.
    assert re.match(r"^/[a-z]*$", "/a\n") is not None
    assert re.match(r"^/[a-z]*\Z", "/a\n") is None
    assert re.fullmatch(r"\d+", "\U00000661\U00000662") is not None
    assert STANDARD.read_json_pointer("/a\n").tokens == ("a\n",)
    assert FRAGMENT.try_read_json_pointer("/a\n") is None
    assert STANDARD.try_read_json_pointer("/~\n") is None
    for text in ("/a\n", "\n/a", "/a\n/b", "/\r", "/\U00002028", "/\x85"):
        assert STANDARD.is_valid(text) is (text[0] == "/"), repr(text)
    assert not FRAGMENT.is_valid("/a\n")


def test_the_hosts_ascii_methods_are_for_one_character_set() -> None:
    # What a fragment's characters are is written as ranges, and no method of ``str`` judges them.
    for code_point in range(0x110000):
        character = chr(code_point)
        admitted = code_point < 0x80 and (character.isalnum() or character in SAFE)
        text = "/" + character
        if 0xD800 <= code_point < 0xE000:
            assert FRAGMENT.try_read_json_pointer(text) is None
            continue
        read = FRAGMENT.is_valid(text)
        # ``~`` is admitted by the grammar and is no escape alone, and ``%`` is one with two digits.
        assert read is (admitted and character not in "~%"), hex(code_point)


def test_the_octets_of_a_fragment_are_those_that_unquote_to_bytes_gives() -> None:
    # The library takes them from ``binascii.a2b_qp``, which reads ``=`` and two digits: every
    # text of the grammar's characters that holds an escape is held to ``urllib``'s answer.
    alphabet = ["%", "=", "_", "a", "A", "F", "f", "0", "9", "-", "~", "/", "?"]
    count = 0
    for text in (t for n in range(7) for t in map("".join, itertools.product(alphabet, repeat=n))):
        if re.fullmatch(r"(?:[A-Za-z0-9\-._~!$&'()*+,;=:@/?]|%[0-9A-Fa-f]{2})*", text) is None:
            continue
        assert _unescape(text) == urllib.parse.unquote_to_bytes(text), text
        count += 1
    assert count > 40_000


def test_the_possessive_pattern_of_a_fragment_stops_where_a_plain_one_does() -> None:
    # CPython 3.11.0 to 3.11.4 has a fault in ``re``: a possessive group whose body fails part-way
    # does not go back, so ``(?:[a/]++|%[0-9A-F]{2})*+`` reads ``%//`` to its end. The library
    # writes the two digits out, and is held here to a pattern with no possessive group, on each
    # Python, so that a ``{2}`` put back is seen where the fault is.
    plain = re.compile(r"(?:[A-Za-z0-9\-._~!$&'()*+,;=:@/?]|%[0-9A-Fa-f][0-9A-Fa-f])*")
    alphabet = ["%", "/", "a", "F", "0", "g", "#", "~"]
    count = 0
    for length in range(7):
        for characters in itertools.product(alphabet, repeat=length):
            text = "".join(characters)
            matched = _FRAGMENT.match(text)
            assert matched is not None
            expected = plain.match(text)
            assert expected is not None
            assert matched.end() == expected.end(), text
            count += 1
    assert count == sum(8**n for n in range(7))
    # The pair that the fault gets wrong.
    assert FRAGMENT.try_read_json_pointer("%//") is None
    with pytest.raises(JsonPointerSyntaxError) as caught:
        FRAGMENT.read_json_pointer("%//")
    assert (caught.value.reason, caught.value.index) == ("PERCENT", 0)
    with pytest.raises(JsonPointerSyntaxError) as caught:
        FRAGMENT.read_json_pointer("/a%4/")
    assert (caught.value.reason, caught.value.index) == ("PERCENT", 2)


def test_split_and_replace_read_any_text_as_a_pointer() -> None:
    # The README's row: a reader of a pointer made of ``str`` methods answers for any text.
    def naive(text: str) -> list[str]:
        return [token.replace("~1", "/").replace("~0", "~") for token in text.split("/")[1:]]

    assert naive("a") == []
    assert naive("/~2") == ["~2"]
    for text in ("a", "/~2", "/~", "~"):
        assert STANDARD.try_read_json_pointer(text) is None
    assert STANDARD.read_json_pointer("/~01").tokens == ("~1",)
    # Replaced in the other order, ``~01`` is the token ``/``.
    assert "~01".replace("~0", "~").replace("~1", "/") == "/"
