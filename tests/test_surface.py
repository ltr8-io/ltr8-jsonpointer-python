"""What the library publishes, so that a name is added or removed only on purpose."""

import inspect
import pathlib
import pickle
from typing import Any, get_args, get_type_hints

import pytest

import ltr8
import ltr8.jsonpointer as library
from ltr8.jsonpointer import JsonPointer, JsonPointerFragmentParser, JsonPointerParser

# These are types of values, and have no name of their own to be shown or pickled by.
ALIASES = {"Constraint", "Reason"}
FUNCTIONS = ["array_index", "is_after_last", "is_array_index"]
READS = ["is_valid", "parse", "try_parse"]
FRAGMENT_READS = ["is_valid_fragment", "parse_fragment", "try_parse_fragment"]


def _public(value: object) -> list[str]:
    return [name for name in dir(value) if not name.startswith("_")]


def test_publishes_these_names() -> None:
    assert library.__all__ == [
        "Constraint",
        "JsonPointer",
        "JsonPointerConstraintError",
        "JsonPointerFragmentParser",
        "JsonPointerParser",
        "JsonPointerParserError",
        "JsonPointerSyntaxError",
        "Reason",
        *FUNCTIONS,
    ]
    # What a caller can reach in the package is these names and nothing else.
    assert sorted(_public(library)) == sorted(library.__all__)


def test_publishes_these_members() -> None:
    assert _public(JsonPointer) == sorted(
        ["child", "fragment", "parent", "tokens", *READS, *FRAGMENT_READS]
    )
    for parser in (JsonPointerParser, JsonPointerFragmentParser):
        assert _public(parser) == ["is_valid", "max_length", "min_length", "parse", "try_parse"]
    assert inspect.get_annotations(library.JsonPointerSyntaxError) == {
        "reason": library.Reason,
        "index": int,
    }
    assert inspect.get_annotations(library.JsonPointerConstraintError) == {
        "constraint": library.Constraint,
        "bound": int | None,
    }
    assert _public(library.JsonPointerParserError) == ["add_note", "args", "with_traceback"]
    assert library.JsonPointerSyntaxError.__mro__[1] is library.JsonPointerParserError
    assert library.JsonPointerConstraintError.__mro__[1] is library.JsonPointerParserError
    assert library.JsonPointerParserError.__mro__[1] is ValueError
    assert JsonPointer.__slots__ == ("_text",)
    assert JsonPointer.__mro__ == (JsonPointer, object)


def test_the_reads_take_the_text_by_place_and_the_range_by_either() -> None:
    for name in (*READS, *FRAGMENT_READS):
        parameters = inspect.signature(getattr(JsonPointer, name)).parameters
        assert list(parameters) == ["text", "pos", "endpos"], name
        assert parameters["text"].kind is inspect.Parameter.POSITIONAL_ONLY
        assert parameters["pos"].default == 0
        assert parameters["endpos"].default == 2**63 - 1
        assert parameters["pos"].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    for name in ("parse", "try_parse", "is_valid"):
        for parser in (JsonPointerParser(), JsonPointerFragmentParser()):
            parameters = inspect.signature(getattr(parser, name)).parameters
            assert list(parameters) == ["text", "pos", "endpos"], name
            assert parameters["text"].kind is inspect.Parameter.POSITIONAL_ONLY
    for function in (library.array_index, library.is_array_index, library.is_after_last):
        (parameter,) = inspect.signature(function).parameters.values()
        assert parameter.kind is inspect.Parameter.POSITIONAL_ONLY
    (parameter,) = list(inspect.signature(JsonPointer.child).parameters.values())[0:1]
    assert parameter.kind is inspect.Parameter.POSITIONAL_ONLY


def test_is_named_where_a_caller_imports_it() -> None:
    for name in library.__all__:
        value: Any = getattr(library, name)
        if name not in ALIASES:
            assert value.__module__ == "ltr8.jsonpointer", name
            assert pickle.loads(pickle.dumps(value)) is value
            assert inspect.getdoc(value), name
    for member in (*READS, *FRAGMENT_READS, "child"):
        assert inspect.getdoc(getattr(JsonPointer, member)), member
    for parser in (JsonPointerParser, JsonPointerFragmentParser):
        for member in ("parse", "try_parse", "is_valid"):
            assert inspect.getdoc(getattr(parser, member)), member
    for member in ("tokens", "parent"):
        assert inspect.getdoc(getattr(JsonPointer, member)), member
    assert inspect.getdoc(JsonPointer.fragment)


def test_every_type_hint_resolves() -> None:
    # What reads hints, to make a converter or a schema of a class, fails on one it cannot find.
    for name in library.__all__:
        value: Any = getattr(library, name)
        if inspect.isclass(value):
            get_type_hints(value, include_extras=True)
            for member in vars(value).values():
                if isinstance(member, property):
                    assert member.fget is not None
                    get_type_hints(member.fget)
                elif isinstance(member, classmethod | staticmethod):
                    get_type_hints(member.__func__)
                elif inspect.isfunction(member):
                    get_type_hints(member)
        elif name not in ALIASES:
            get_type_hints(value)
    assert get_type_hints(library.JsonPointerSyntaxError)["reason"] == library.Reason
    assert get_type_hints(library.JsonPointerSyntaxError)["index"] is int
    assert get_type_hints(library.JsonPointerConstraintError)["constraint"] == library.Constraint
    assert get_type_hints(library.array_index)["return"] == int | None
    assert get_type_hints(library.is_array_index)["return"] is bool
    assert get_type_hints(library.array_index)["token"] is str
    assert get_type_hints(JsonPointer.__new__)["tokens"].__name__ == "Iterable"
    assert get_type_hints(JsonPointer.fragment)["return"] is str
    assert get_type_hints(JsonPointer.tokens.fget)["return"] == tuple[str, ...]  # type: ignore[attr-defined]
    assert get_type_hints(JsonPointerParser.parse)["return"] is JsonPointer
    assert get_type_hints(JsonPointerParser.try_parse)["return"] == JsonPointer | None
    assert get_type_hints(JsonPointerParser.__init__)["max_length"] == int | None


def test_names_the_values_a_caller_may_meet() -> None:
    assert get_args(library.Reason) == ("CHARACTER", "PERCENT", "ENCODING", "START", "ESCAPE")
    assert get_args(library.Constraint) == ("MIN_LENGTH", "MAX_LENGTH")


def test_the_value_is_the_librarys_own_and_holds_a_plain_str() -> None:
    # The standard library has no type for a JSON Pointer, and a ``str`` is no list of tokens.
    assert JsonPointer.__bases__ == (object,)
    assert not issubclass(JsonPointer, str | tuple | bytes)


def test_is_published_in_a_namespace_package() -> None:
    # Another distribution publishes its own module under ltr8, which a regular package would
    # shadow.
    assert getattr(ltr8, "__file__", None) is None
    assert ltr8.__spec__ is not None
    assert ltr8.__spec__.submodule_search_locations is not None


def test_no_module_postpones_its_annotations() -> None:
    # A hint that is a name is looked for in the package, which does not hold it.
    for path in pathlib.Path(library.__file__).parent.glob("*.py"):
        assert "from __future__ import annotations" not in path.read_text(encoding="utf-8"), path


def test_the_tokens_of_a_pointer_are_by_place_alone() -> None:
    parameters = inspect.signature(JsonPointer).parameters
    assert [(p.name, p.kind) for p in parameters.values()] == [
        ("tokens", inspect.Parameter.POSITIONAL_ONLY)
    ]
    with pytest.raises(TypeError):
        JsonPointer(tokens=["a"])  # type: ignore[call-arg]
