"""The reads: the reasons and indexes the contract gives, the types they take, and the layers."""

import array
import inspect
from typing import Any

import pytest

from ltr8.jsonpointer import (
    JsonPointer,
    JsonPointerFormat,
    JsonPointerSyntaxError,
)
from tests import FRAGMENT, LONE, LONE_LOW, STANDARD

READS = [
    STANDARD.read_json_pointer,
    STANDARD.try_read_json_pointer,
    STANDARD.is_valid,
    FRAGMENT.read_json_pointer,
    FRAGMENT.try_read_json_pointer,
    FRAGMENT.is_valid,
    JsonPointerFormat().read_json_pointer,
    JsonPointerFormat().try_read_json_pointer,
    JsonPointerFormat().is_valid,
    JsonPointerFormat(form="fragment").read_json_pointer,
    JsonPointerFormat(form="fragment").try_read_json_pointer,
    JsonPointerFormat(form="fragment").is_valid,
]


def _refusal(read: Any, text: str, *arguments: int) -> tuple[str, int | None]:
    with pytest.raises(JsonPointerSyntaxError) as caught:
        read(text, *arguments)
    return caught.value.reason, caught.value.index


@pytest.mark.parametrize(
    ("text", "refusal"),
    [
        ("a", ("START", 0)),
        (" /a", ("START", 0)),
        ("\U000000e9", ("START", 0)),
        ("#/a", ("START", 0)),
        ("/~", ("ESCAPE", 1)),
        ("/a~2", ("ESCAPE", 2)),
        ("/~x/~y", ("ESCAPE", 1)),
        ("/a/b~", ("ESCAPE", 4)),
        ("/\U0001f600~", ("ESCAPE", 2)),
        ("/\U0001f600\U0001f600/~~", ("ESCAPE", 4)),
        (f"/{LONE}", ("ENCODING", 1)),
        (LONE, ("ENCODING", 0)),
        (f"a{LONE_LOW}", ("ENCODING", 1)),
        (f"/~x{LONE}", ("ENCODING", 3)),
        (f"/{LONE}~x", ("ENCODING", 1)),
        (f"x/~{LONE}", ("ENCODING", 3)),
        ("/" + chr(0xD800) + chr(0xDC00), ("ENCODING", 1)),
    ],
)
def test_a_pointer_is_refused_for_the_reason_and_the_index_the_contract_gives(
    text: str, refusal: tuple[str, int]
) -> None:
    # An index counts code points: a character beyond U+FFFF before it is one. A lone surrogate,
    # which is the encoding's, is judged before the pointer's own start and escape, so ``x/~`` and a
    # surrogate is refused for the surrogate, though ``x`` is no start.
    assert _refusal(STANDARD.read_json_pointer, text) == refusal
    assert _refusal(JsonPointerFormat().read_json_pointer, text) == refusal
    assert STANDARD.try_read_json_pointer(text) is None
    assert STANDARD.is_valid(text) is False


@pytest.mark.parametrize(
    ("text", "refusal"),
    [
        ("#/a", ("CHARACTER", 0)),
        ("/a b", ("CHARACTER", 2)),
        ("/\U000000e9", ("CHARACTER", 1)),
        ("/[", ("CHARACTER", 1)),
        ("/a\\", ("CHARACTER", 2)),
        ('/"', ("CHARACTER", 1)),
        (f"/{LONE}", ("CHARACTER", 1)),
        ("/%", ("PERCENT", 1)),
        ("/%4", ("PERCENT", 1)),
        ("/%4g", ("PERCENT", 1)),
        ("/%%41", ("PERCENT", 1)),
        ("/a%\U000000e9", ("PERCENT", 2)),
        ("/%C3%A9%", ("PERCENT", 7)),
        ("/%41 %", ("CHARACTER", 4)),
        ("/% a", ("PERCENT", 1)),
        ("/%80", ("ENCODING", 1)),
        ("/a%C3", ("ENCODING", 2)),
        ("/%C3%28", ("ENCODING", 1)),
        ("/%ED%A0%80", ("ENCODING", 1)),
        ("/%F4%90%80%80", ("ENCODING", 1)),
        ("/%C0%80", ("ENCODING", 1)),
        ("/%E3%81", ("ENCODING", 1)),
        ("/%E3%81x", ("ENCODING", 1)),
        ("/%C3%A9%FF", ("ENCODING", 7)),
        ("%41", ("START", 0)),
        ("a", ("START", 0)),
        ("/~", ("ESCAPE", 1)),
        ("/%7E", ("ESCAPE", 1)),
        ("/%7E2", ("ESCAPE", 1)),
        ("/a%7E9b", ("ESCAPE", 2)),
        ("/%7Ex", ("ESCAPE", 1)),
        ("/%7e2", ("ESCAPE", 1)),
        ("/~%32", ("ESCAPE", 1)),
        ("/a/%7E%7E0", ("ESCAPE", 3)),
        ("/%C3%A9/%7E", ("ESCAPE", 8)),
        ("%80", ("ENCODING", 0)),
        ("%C3%A9", ("START", 0)),
        ("%C3%A9~", ("START", 0)),
        ("/~%80", ("ENCODING", 2)),
        ("/%80~", ("ENCODING", 1)),
    ],
)
def test_a_fragment_is_refused_for_the_reason_and_the_index_the_contract_gives(
    text: str, refusal: tuple[str, int]
) -> None:
    # The grammar first, then the encoding of the octets the fragment stands for, then the pointer.
    # The index is of the character that writes the octet, the ``%`` where it is encoded.
    assert _refusal(FRAGMENT.read_json_pointer, text) == refusal
    assert _refusal(JsonPointerFormat(form="fragment").read_json_pointer, text) == refusal
    assert FRAGMENT.try_read_json_pointer(text) is None
    assert FRAGMENT.is_valid(text) is False


@pytest.mark.parametrize(
    ("text", "tokens"),
    [
        ("", ()),
        ("/", ("",)),
        ("//", ("", "")),
        ("/a/b", ("a", "b")),
        ("/~0", ("~",)),
        ("/~1", ("/",)),
        ("/~01", ("~1",)),
        ("/~10", ("/0",)),
        ("/a~1b/m~0n", ("a/b", "m~n")),
        (
            '/ /%/#/\\/"/\U000000e9/\U0001f600',
            (" ", "%", "#", "\\", '"', "\U000000e9", "\U0001f600"),
        ),
        ("/\n/\x00/\x7f", ("\n", "\x00", "\x7f")),
        ("/\U00002028/\U0000feff", ("\U00002028", "\U0000feff")),
    ],
)
def test_reads_the_tokens_of_a_pointer(text: str, tokens: tuple[str, ...]) -> None:
    pointer = STANDARD.read_json_pointer(text)
    assert pointer.tokens == tokens
    assert str(pointer) == text
    assert STANDARD.try_read_json_pointer(text) == pointer
    assert JsonPointerFormat().read_json_pointer(text) == pointer


@pytest.mark.parametrize(
    ("text", "tokens", "written"),
    [
        ("", (), ""),
        ("/", ("",), "/"),
        ("/%2F", ("", ""), "//"),
        ("%2Fa", ("a",), "/a"),
        ("%2F", ("",), "/"),
        ("/a%2Fb", ("a", "b"), "/a/b"),
        ("/~01", ("~1",), "/~01"),
        ("/%7E01", ("~1",), "/~01"),
        ("/%7e30", None, None),
        ("/~%30", ("~",), "/~0"),
        ("/%41", ("A",), "/A"),
        ("/%c3%a9", ("\U000000e9",), "/%C3%A9"),
        ("/%C3%A9", ("\U000000e9",), "/%C3%A9"),
        ("/%F0%9F%98%80", ("\U0001f600",), "/%F0%9F%98%80"),
        ("/%25", ("%",), "/%25"),
        ("/%23", ("#",), "/%23"),
        ("/%20", (" ",), "/%20"),
        ("/%22%5C", ('"\\',), "/%22%5C"),
        ("/a~1b/m~0n", ("a/b", "m~n"), "/a~1b/m~0n"),
        ("/'()*+,;=:@?", ("'()*+,;=:@?",), "/'()*+,;=:@?"),
    ],
)
def test_reads_and_writes_a_fragment(
    text: str, tokens: tuple[str, ...] | None, written: str | None
) -> None:
    if tokens is None:
        # ``%7e30`` is ``~30``: ``~3`` is no escape.
        assert _refusal(FRAGMENT.read_json_pointer, text) == ("ESCAPE", 1)
        return
    pointer = FRAGMENT.read_json_pointer(text)
    assert pointer.tokens == tokens
    assert pointer.fragment() == written
    assert FRAGMENT.read_json_pointer(pointer.fragment()) == pointer


def test_every_code_point_is_written_in_a_fragment_and_read_back() -> None:
    # The octets of UTF-8, each the character the production admits or ``%`` and two upper-case
    # digits, for every code point that is not a surrogate.
    for code_point in range(0x110000):
        if 0xD800 <= code_point < 0xE000:
            continue
        pointer = JsonPointer((chr(code_point),))
        fragment = pointer.fragment()
        assert FRAGMENT.read_json_pointer(fragment) == pointer, hex(code_point)
        assert STANDARD.read_json_pointer(str(pointer)) == pointer, hex(code_point)


@pytest.mark.parametrize("read", READS)
def test_a_text_is_a_str_or_octets(read: Any) -> None:
    for text in (1, None, ["/a"], ("/a",), [47, 97], array.array("B", b"/a")):
        with pytest.raises(TypeError, match=r"^the text must be a str, bytes, a bytearray or a "):
            read(text)
    # The message says the type, and nothing of the value.
    with pytest.raises(TypeError) as caught:
        read(["/SECRET"])
    assert str(caught.value) == (
        "the text must be a str, bytes, a bytearray or a memoryview, not list"
    )
    # Octets are one run of bytes.
    with pytest.raises(TypeError, match=r"^the octets must be one run of bytes$"):
        read(memoryview(b"/a/b")[::2])
    with pytest.raises(TypeError, match=r"^the octets must be a run of bytes, not of wider items$"):
        read(memoryview(array.array("H", [47, 97])))
    # Each kind of octets is read, and a view of another format of bytes too.
    for octets in (b"/a", bytearray(b"/a"), memoryview(b"/a"), memoryview(b"/a").cast("c")):
        assert read(octets) == read("/a")


@pytest.mark.parametrize("read", READS)
def test_the_text_is_positional_only_and_an_index_is_an_integer(read: Any) -> None:
    parameters = inspect.signature(read).parameters
    assert (
        next((p.name, p.kind) for p in parameters.values())[1] is inspect.Parameter.POSITIONAL_ONLY
    )
    for bad in (1.0, "1", None, 1.5):
        with pytest.raises(TypeError):
            read("/a", bad)
        with pytest.raises(TypeError):
            read("/a", 0, bad)
    assert read("/a", pos=0, endpos=2) == read("/a")


def test_a_str_is_no_list_of_tokens() -> None:
    for tokens in ("abc", "", "/a", b"abc", bytearray(b"a"), memoryview(b"a")):
        with pytest.raises(TypeError, match=r"^tokens must be an iterable of str"):
            JsonPointer(tokens)  # type: ignore[arg-type]
    for number in (1, None, 1.5):
        with pytest.raises(TypeError):
            JsonPointer(number)  # type: ignore[arg-type]
    for bad in ([1], [b"a"], ["a", None], ("a", ["b"])):
        with pytest.raises(TypeError, match=r"^token [0-9] must be a str, not "):
            JsonPointer(bad)  # type: ignore[arg-type]
    # Any other iterable of str is a list of tokens.
    assert JsonPointer(iter(["a", "b"])).tokens == ("a", "b")
    assert JsonPointer({"a": 1}).tokens == ("a",)
    assert JsonPointer(t for t in ["a"]).tokens == ("a",)
    assert JsonPointer().tokens == () == JsonPointer(()).tokens


def test_a_token_with_a_lone_surrogate_is_a_value_error_that_names_its_place() -> None:
    # No text is read, so there is no reason and no index, and no refusal of a text: a typed caller
    # of ``JsonPointerSyntaxError`` meets an ``index`` that is an ``int`` always.
    for tokens, number in (
        ([LONE], 0),
        (["a", f"b{LONE_LOW}"], 1),
        (["a", "b", "c" + chr(0xD800) + chr(0xDC00)], 2),
    ):
        with pytest.raises(ValueError, match="lone surrogate") as caught:
            JsonPointer(tokens)
        assert type(caught.value) is ValueError
        assert str(caught.value) == (
            f"the token {number} holds a lone surrogate, which no UTF-8 encodes"
        )
    # From ``child`` there is the one token, and its place is no news.
    with pytest.raises(ValueError, match="lone surrogate") as caught:
        JsonPointer(["a"]).child(LONE)
    assert type(caught.value) is ValueError
    assert str(caught.value) == "the token holds a lone surrogate, which no UTF-8 encodes"
    with pytest.raises(TypeError):
        JsonPointer().child(1)  # type: ignore[arg-type]


class Lying(str):
    """A ``str`` that overrides everything a read could ask of it, so that any call is seen."""

    def __getattribute__(self, name: str) -> Any:
        if name in {"__class__", "__dict__"}:
            return super().__getattribute__(name)
        raise AssertionError(f"{name} was asked of a str subclass")

    def __len__(self) -> int:
        raise AssertionError("__len__")

    def __iter__(self) -> Any:
        raise AssertionError("__iter__")


class Wrong(str):
    """A ``str`` whose own answers are wrong and whose ``__str__`` and ``__repr__`` give text."""

    def __len__(self) -> int:
        return 0

    def __getitem__(self, key: Any) -> Any:
        return "x"

    def isascii(self) -> bool:
        return False

    def __eq__(self, other: object) -> bool:
        return True

    __hash__ = str.__hash__

    def __str__(self) -> str:
        return "SECRET"

    def __repr__(self) -> str:
        return "SECRET"

    def startswith(self, *arguments: Any) -> bool:
        return False

    def find(self, *arguments: Any) -> int:
        return -1

    def replace(self, *arguments: Any) -> str:
        return "SECRET"

    def split(self, *arguments: Any) -> list[str]:
        return ["SECRET"]

    def encode(self, *arguments: Any, **keywords: Any) -> bytes:
        return b"SECRET"

    def isdigit(self) -> bool:
        return False

    def __int__(self) -> int:
        return 7


@pytest.mark.parametrize("kind", [Lying, Wrong])
def test_a_str_subclass_is_read_as_the_str_it_is(kind: type[str]) -> None:
    # What only a subclass needs is behind ``type(text) is not str``: the methods that are its own
    # are not run, and the value holds a plain ``str``.
    for text, tokens in (("/a~1b/\U000000e9", ("a/b", "\U000000e9")), ("", ())):
        pointer = STANDARD.read_json_pointer(kind(text))
        assert pointer.tokens == tokens
        assert type(str(pointer)) is str
        assert str(pointer) == text
        assert STANDARD.read_json_pointer(kind("x" + text), 1) == pointer
        assert JsonPointerFormat(max_length=1024).read_json_pointer(kind(text)) == pointer
    # A text near the limit is one whose size does not say whether it is over, so it is asked.
    near = "/" + "a" * 300
    assert STANDARD.read_json_pointer(kind(near)).tokens == ("a" * 300,)
    assert JsonPointerFormat(min_length=1000).try_read_json_pointer(kind(near)) is None
    assert STANDARD.try_read_json_pointer(kind("/" + "\U000000e9" * 300)) is not None
    pointer = FRAGMENT.read_json_pointer(kind("/a%2Fb/%C3%A9"))
    assert pointer.tokens == ("a", "b", "\U000000e9")
    assert type(str(pointer)) is str
    assert FRAGMENT.read_json_pointer(kind("/a")) == JsonPointer(["a"])
    assert FRAGMENT.read_json_pointer(kind("/a b"), 0, 2) == JsonPointer(["a"])
    assert STANDARD.is_valid(kind("/a"))
    assert not STANDARD.is_valid(kind("a"))
    assert STANDARD.try_read_json_pointer(kind("/~")) is None
    assert JsonPointer(kind(t) for t in ("a", "~"))
    assert JsonPointer([kind("a/b"), kind("~")]).tokens == ("a/b", "~")
    assert str(JsonPointer([kind("a/b")])) == "/a~1b"
    assert JsonPointer().child(kind("a/b")).tokens == ("a/b",)
    assert type(JsonPointer([kind("a")]).tokens[0]) is str


@pytest.mark.parametrize("kind", [Lying, Wrong])
def test_the_refusal_of_a_str_subclass_shows_nothing_of_its_own(kind: type[str]) -> None:
    for read, text, refusal in (
        (STANDARD.read_json_pointer, "/\U000000e9~x", ("ESCAPE", 2)),
        (STANDARD.read_json_pointer, "a", ("START", 0)),
        (STANDARD.read_json_pointer, f"/{LONE}", ("ENCODING", 1)),
        (FRAGMENT.read_json_pointer, "/a b", ("CHARACTER", 2)),
        (FRAGMENT.read_json_pointer, "/%", ("PERCENT", 1)),
        (FRAGMENT.read_json_pointer, "/%80", ("ENCODING", 1)),
        (FRAGMENT.read_json_pointer, "/%7E", ("ESCAPE", 1)),
    ):
        with pytest.raises(JsonPointerSyntaxError) as caught:
            read(kind(text))
        assert (caught.value.reason, caught.value.index) == refusal
        assert "SECRET" not in str(caught.value) + repr(caught.value.args)


def test_the_value_holds_a_plain_str_and_the_text_itself_where_it_is_one() -> None:
    text = "/a/b" * 100
    assert str(STANDARD.read_json_pointer(text)) is text
    assert str(STANDARD.read_json_pointer(Wrong(text))) is not text
    assert type(str(STANDARD.read_json_pointer(Wrong(text)))) is str
    assert str(STANDARD.read_json_pointer(Wrong(text))) == text
    part = STANDARD.read_json_pointer("x" + text, 1)
    assert str(part) == text
    assert type(str(part)) is str


def test_the_layers_are_judged_in_the_order_of_the_contract() -> None:
    # A fragment's characters, then the octets' UTF-8, then the pointer: the lowest layer that
    # refuses, and in it the first fault in the text.
    assert _refusal(FRAGMENT.read_json_pointer, "a%80 ") == ("CHARACTER", 4)
    assert _refusal(FRAGMENT.read_json_pointer, "a%80%") == ("PERCENT", 4)
    assert _refusal(FRAGMENT.read_json_pointer, "a%80") == ("ENCODING", 1)
    assert _refusal(FRAGMENT.read_json_pointer, "a/~") == ("START", 0)
    assert _refusal(FRAGMENT.read_json_pointer, "/~%80") == ("ENCODING", 2)
    # In a pointer, the lone surrogate is the encoding's and is looked for first.
    assert _refusal(STANDARD.read_json_pointer, f"a~{LONE}") == ("ENCODING", 2)
    assert _refusal(STANDARD.read_json_pointer, "a~") == ("START", 0)
    # The empty text is a pointer, and START is at the first character.
    assert STANDARD.read_json_pointer("") == JsonPointer()
    assert FRAGMENT.read_json_pointer("") == JsonPointer()


def test_a_fault_last_in_a_long_fragment_is_found_where_it_stands() -> None:
    # The index of a fault is the number of octets before it and two for each escape among them,
    # found by halving the escapes. A walk that gave out past 5,000 octets would pass the short
    # texts, so each fault is at the end of a fragment of 65,536 characters or near it.
    parser = JsonPointerFormat(form="fragment", max_length=65536)
    bad = {"%FF": "ENCODING", "%C3%28": "ENCODING", "%7E": "ESCAPE", "%ED%A0%80": "ENCODING"}
    for escapes in (0, 1, 7, 100, 4999, 5000, 5001, 10_000, 20_000, 21_000):
        for fault, reason in bad.items():
            plain = 65536 - 1 - 3 * escapes - len(fault)
            if plain < 0:
                continue
            text = "/" + "%41" * escapes + "a" * plain + fault
            assert len(text) == 65536
            at = 1 + 3 * escapes + plain
            with pytest.raises(JsonPointerSyntaxError) as caught:
                parser.read_json_pointer(text)
            assert (caught.value.reason, caught.value.index) == (reason, at), (escapes, fault)
    # Escapes after the plain characters, and the fault in the middle of a long run of both.
    text = "/" + "a" * 30_000 + "%41" * 5000 + "%FF" + "a" * 100
    with pytest.raises(JsonPointerSyntaxError) as caught:
        parser.read_json_pointer(text)
    assert caught.value.index == 1 + 30_000 + 15_000
