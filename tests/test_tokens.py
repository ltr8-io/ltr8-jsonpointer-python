"""The questions of a token: whether it is an array index, its value, and whether it is ``-``."""

import sys
import tracemalloc
from typing import Any

import pytest

from ltr8.jsonpointer import array_index, is_after_last, is_array_index
from tests import LONE

LARGEST = 9007199254740991


@pytest.mark.parametrize(
    ("token", "value"),
    [
        ("0", 0),
        ("1", 1),
        ("9", 9),
        ("10", 10),
        ("99", 99),
        ("123456789", 123456789),
        ("9007199254740990", LARGEST - 1),
        ("9007199254740991", LARGEST),
        ("9007199254740992", None),
        ("9007199254740999", None),
        ("9999999999999999", None),
        ("10000000000000000", None),
        ("1" + "0" * 400, None),
        ("9" * 5000, None),
    ],
)
def test_the_array_indexes_and_their_values(token: str, value: int | None) -> None:
    assert is_array_index(token) is True
    assert array_index(token) == value
    assert type(array_index(token)) is (int if value is not None else type(None))
    assert is_after_last(token) is False


@pytest.mark.parametrize(
    "token",
    [
        "",
        "-",
        "-1",
        "+1",
        "00",
        "01",
        "007",
        "0" * 400,
        "1.0",
        "1e3",
        "1_0",
        " 1",
        "1 ",
        "0\n",
        "1\n",
        "\n1",
        "1\r",
        "\t0",
        "a",
        "0x1",
        "~0",
        "/",
        "\U00000660",
        "1\U00000660",
        "\U00000661\U00000662",
        "\U0000ff11",
        "1\U0000ff11",
        "\U000000b2",
        "1\U000000b2",
        "\U00002460",
        "\U0001d7ce",
        "1\U0001d7ce",
        "\U00000967",
        f"1{LONE}",
    ],
)
def test_what_is_no_array_index_and_the_host_reads_as_one(token: str) -> None:
    assert is_array_index(token) is False
    assert array_index(token) is None
    assert is_after_last(token) is (token == "-")


def test_the_host_takes_what_an_array_index_is_not() -> None:
    # ``isdigit``, ``isdecimal`` and ``int`` take the digits of every script, and ``int`` a sign
    # and a space and an underscore. None is the grammar of RFC 6901.
    assert "\U00000660".isdigit()
    assert "\U000000b2".isdigit()
    assert "\U0000ff11".isdecimal()
    assert int("\U00000661") == 1
    assert int("+1") == 1
    assert int(" 1 ") == 1
    assert int("1_0") == 10
    assert "0\n".isdigit() is False
    assert "007".isdigit() is True
    for token in ("\U00000661", "+1", " 1 ", "1_0", "007"):
        assert is_array_index(token) is False


def test_is_after_last_is_exactly_one_hyphen() -> None:
    assert is_after_last("-") is True
    for token in ("", "--", "-0", "0", " -", "- ", "-\n", "\U00002212", "\U0000ff0d", "\U00002010"):
        assert is_after_last(token) is False
    assert is_after_last("-")
    assert not is_array_index("-")
    assert array_index("-") is None


@pytest.mark.parametrize("function", [is_array_index, array_index, is_after_last])
def test_a_token_is_a_str(function: Any) -> None:
    for token in (b"1", 1, None, ["1"], bytearray(b"1"), 1.0, True):
        with pytest.raises(TypeError) as caught:
            function(token)
        assert str(caught.value) == f"the token must be a str, not {type(token).__name__}"


class Odd(str):
    def isdigit(self) -> bool:
        raise AssertionError("isdigit")

    def isascii(self) -> bool:
        raise AssertionError("isascii")

    def __len__(self) -> int:
        return 99

    def __getitem__(self, key: Any) -> Any:
        return "x"

    def __int__(self) -> int:
        return 7

    def __eq__(self, other: object) -> bool:
        return False

    __hash__ = str.__hash__

    def __index__(self) -> int:
        return 5


def test_a_str_subclass_is_read_as_the_str_it_is() -> None:
    assert array_index(Odd("12")) == 12
    assert type(array_index(Odd("12"))) is int
    assert is_array_index(Odd("0"))
    assert not is_array_index(Odd("01"))
    assert is_after_last(Odd("-"))
    assert not is_after_last(Odd("a"))
    assert array_index(Odd("9007199254740992")) is None
    assert array_index(Odd("x")) is None


def test_a_token_of_a_million_digits_is_judged_and_never_made_an_int() -> None:
    previous = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(640)
    try:
        with pytest.raises(ValueError, match="digits"):
            int("9" * 1000)
        for token, answer in (
            ("9" * 1_000_000, (True, None)),
            ("1" + "0" * 1_000_000, (True, None)),
            ("0" * 1_000_000, (False, None)),
            ("1" * 639, (True, None)),
            ("1" * 641, (True, None)),
        ):
            assert (is_array_index(token), array_index(token)) == answer
    finally:
        sys.set_int_max_str_digits(previous)


def test_a_long_run_of_digits_holds_no_memory_though_an_int_of_it_would() -> None:
    # Python 3.14 and 3.15 keep the memory made for the digits of an ``int`` that comes to a small
    # number: 300 reads of 1 MiB of zeros held 200 MiB. No ``int`` is made of more than sixteen
    # digits, so none is made here, with an ``int`` kept after each read.
    tokens = ["1" + "0" * (1 << 20), "9" * (1 << 20), "0" * (1 << 20), "1" * 17, "1" * 16]
    kept: list[int | None] = []
    tracemalloc.start()
    try:
        for _ in range(300):
            for token in tokens:
                kept.append(array_index(token))
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < 200_000, peak
    assert kept.count(None) == 1500 - 300
    assert kept.count(1111111111111111) == 300
