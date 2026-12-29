"""The value: a pointer is a small immutable type of the library's own."""

import copy
import inspect
import pickle
import tracemalloc

import pytest

from ltr8.jsonpointer import JsonPointer, JsonPointerFormat
from tests import FRAGMENT, STANDARD


def test_a_pointer_is_made_of_tokens_and_the_empty_pointer_of_none() -> None:
    assert JsonPointer().tokens == ()
    assert str(JsonPointer()) == ""
    assert JsonPointer() == JsonPointer(()) == JsonPointer([]) == STANDARD.read("")
    pointer = JsonPointer(["a/b", "m~n", "", "~1", "\U000000e9"])
    assert str(pointer) == "/a~1b/m~0n//~01/\U000000e9"
    assert pointer.tokens == ("a/b", "m~n", "", "~1", "\U000000e9")
    assert JsonPointer([""]).tokens == ("",)
    assert str(JsonPointer([""])) == "/"
    assert JsonPointer(["", ""]).tokens == ("", "")
    assert str(JsonPointer(["", ""])) == "//"
    parameters = inspect.signature(JsonPointer).parameters
    assert list(parameters) == ["tokens"]
    assert parameters["tokens"].default == ()


def test_the_tokens_are_a_tuple_of_plain_str_made_afresh() -> None:
    pointer = STANDARD.read("/a/b")
    assert type(pointer.tokens) is tuple
    assert all(type(token) is str for token in pointer.tokens)
    assert pointer.tokens is not pointer.tokens
    assert len(pointer.tokens) == 2
    assert pointer.tokens[1] == "b"
    assert pointer.tokens[-1] == "b"


def test_the_empty_pointer_is_true_and_has_no_length() -> None:
    # A pointer is no collection: ``len(pointer.tokens)`` counts.
    assert bool(JsonPointer()) is True
    assert not hasattr(JsonPointer(), "__len__")
    assert not hasattr(JsonPointer(), "__iter__")


def test_two_pointers_are_equal_where_their_tokens_are() -> None:
    one, two = JsonPointer(["a", "b"]), STANDARD.read("/a/b")
    assert one == two
    assert hash(one) == hash(two)
    assert {one: 1}[two] == 1
    assert FRAGMENT.read("/a%2Fb") == one
    assert one != JsonPointer(["a"])
    assert one != JsonPointer(["a", "b", ""])
    assert JsonPointer(["a/b"]) != JsonPointer(["a", "b"])
    assert JsonPointer(["~1"]) != JsonPointer(["/"])
    assert one != "/a/b"
    assert one != ("a", "b")
    assert one is not None
    assert (one == "/a/b") is False
    assert len({JsonPointer(), JsonPointer(()), STANDARD.read("")}) == 1


def test_a_pointer_is_immutable() -> None:
    pointer = JsonPointer(["a"])
    for name in ("_text", "tokens", "parent", "other"):
        with pytest.raises(AttributeError):
            setattr(pointer, name, "x")
        with pytest.raises(AttributeError):
            delattr(pointer, name)
    assert not hasattr(pointer, "__dict__")
    assert str(pointer) == "/a"
    with pytest.raises(TypeError):
        pointer.tokens[0] = "b"  # type: ignore[index]
    # Another read of the tokens is not changed by what a caller did to the one it was given.
    assert JsonPointer(["a"]).tokens == ("a",)


def test_the_parent_and_the_child() -> None:
    pointer = STANDARD.read("/a/b/~1")
    assert pointer.parent == JsonPointer(["a", "b"])
    assert pointer.parent is not None
    assert pointer.parent.parent == JsonPointer(["a"])
    assert pointer.parent.parent is not None
    assert pointer.parent.parent.parent == JsonPointer()
    assert JsonPointer().parent is None
    assert JsonPointer([""]).parent == JsonPointer()
    assert JsonPointer(["a", ""]).parent == JsonPointer(["a"])
    assert JsonPointer(["a", "b/c"]).parent == JsonPointer(["a"])
    assert JsonPointer().child("a/b") == JsonPointer(["a/b"])
    assert JsonPointer(["a"]).child("") == JsonPointer(["a", ""])
    assert JsonPointer(["a"]).child("~") == STANDARD.read("/a/~0")
    assert pointer.parent.child("/") == pointer
    assert type(pointer.parent) is JsonPointer
    for token in (b"a", 1, None, ["a"]):
        with pytest.raises(TypeError, match=r"^token 0 must be a str, not "):
            JsonPointer().child(token)  # type: ignore[arg-type]
    assert not isinstance(inspect.getattr_static(JsonPointer, "parent"), type(lambda: 0))


def test_writing_and_making_are_not_limited() -> None:
    # Past the greatest max_length of either form, 65,536 of a fragment: 70,700 code points of a
    # pointer's text, and 420,700 of its fragment.
    tokens = ["\U000000e9" * 100] * 700
    pointer = JsonPointer(tokens)
    assert len(str(pointer)) == 70_700
    assert pointer.tokens == tuple(tokens)
    assert len(pointer.fragment()) == 420_700
    assert STANDARD.try_read(str(pointer)) is None
    assert JsonPointerFormat(max_length=8192).try_read(str(pointer)) is None
    assert JsonPointerFormat(form="fragment", max_length=65536).try_read(pointer.fragment()) is None
    assert pointer.parent is not None
    assert pointer.parent.child(tokens[0]) == pointer


def test_repr_pickle_and_copy() -> None:
    pointer = JsonPointer(["a/b", "\U0001f600", ""])
    assert (
        repr(pointer)
        == repr(JsonPointer(["a/b", "\U0001f600", ""]))
        == ("JsonPointer(('a/b', '\U0001f600', ''))")
    )
    assert repr(JsonPointer(["\x00"])) == "JsonPointer(('\\x00',))"
    assert repr(JsonPointer()) == "JsonPointer(())"
    assert eval(repr(pointer), {"JsonPointer": JsonPointer}) == pointer
    for protocol in range(pickle.HIGHEST_PROTOCOL + 1):
        clone = pickle.loads(pickle.dumps(pointer, protocol))
        assert clone == pointer
        assert type(clone) is JsonPointer
        assert str(clone) == str(pointer)
    for clone in (copy.copy(pointer), copy.deepcopy(pointer)):
        assert clone == pointer
        assert type(clone) is JsonPointer
    assert pickle.loads(pickle.dumps(JsonPointer())) == JsonPointer()
    # A pickle holds tokens, which are judged as any are: no text that is no pointer is made.
    assert pickle.dumps(pointer) == pickle.dumps(STANDARD.read(str(pointer)))


def test_a_pointer_holds_its_text_alone_and_a_plain_str() -> None:
    text = "/a/b/c" * 150
    pointer = STANDARD.read(text)
    assert JsonPointer.__slots__ == ("_text",)
    tracemalloc.start()
    try:
        before = tracemalloc.get_traced_memory()[0]
        again = STANDARD.read(text)
        held = tracemalloc.get_traced_memory()[0] - before
    finally:
        tracemalloc.stop()
    # The pointer of a whole text is the text: a small object, with no copy of it.
    assert str(again) is text
    assert held < 400
    assert pointer == again


def test_a_pointer_cannot_be_made_of_the_text_that_it_reads() -> None:
    for text in ("abc", "/a", ""):
        with pytest.raises(TypeError):
            JsonPointer(text)


def test_two_pointers_of_as_many_octets_are_not_equal() -> None:
    # An equality that compared lengths alone, or the first token, would hold the first and fail
    # the others.
    pairs = [
        (["a"], ["b"]),
        (["a", "b"], ["a", "c"]),
        (["ab"], ["ba"]),
        (["\U000000e9"], ["\U00000065"]),
        (["a/b"], ["a~b"]),
    ]
    for left, right in pairs:
        one, two = JsonPointer(left), JsonPointer(right)
        assert one != two
        assert (one == two) is False
    assert JsonPointer(["a"]) != JsonPointer(["b"])
    assert STANDARD.read("/a") != STANDARD.read("/b")
    assert FRAGMENT.read("/a") != FRAGMENT.read("/b")
