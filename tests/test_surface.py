"""What the library publishes, so that a name is added or removed only on purpose."""

import copy
import inspect
import pathlib
import pickle
from typing import Any, get_args, get_type_hints

import pytest

import ltr8
import ltr8.jsonpointer as library
from ltr8.jsonpointer import JsonPointer, JsonPointerFormat

# These are types of values, and have no name of their own to be shown or pickled by.
ALIASES = {"Constraint", "Form", "Octets", "Reason", "TextReason"}
FUNCTIONS = ["array_index", "is_after_last", "is_array_index"]
READS = [
    "is_valid",
    "read",
    "read_str",
    "try_read",
    "try_read_str",
]
VALUE_READS = ["read_value", "try_read_value"]
WRITES = [
    "is_writable",
    "is_writable_str",
    "is_writable_value",
    "write",
    "write_str",
    "write_value",
]
CONSTANTS = ["DEFAULT_READ_REFUSAL", "DEFAULT_WRITE_REFUSAL", "FRAGMENT", "STANDARD"]


def _public(value: object) -> list[str]:
    return [name for name in dir(value) if not name.startswith("_")]


def test_publishes_these_names() -> None:
    assert library.__all__ == [
        "Constraint",
        "Form",
        "JsonPointer",
        "JsonPointerConstraintError",
        "JsonPointerFormat",
        "JsonPointerParserError",
        "JsonPointerSyntaxError",
        "JsonPointerTextError",
        "Octets",
        "Reason",
        "TextReason",
        *FUNCTIONS,
    ]
    # What a caller can reach in the package is these names and nothing else.
    assert sorted(_public(library)) == sorted(library.__all__)


def test_publishes_these_members() -> None:
    assert _public(JsonPointer) == ["child", "fragment", "parent", "tokens"]
    assert _public(JsonPointerFormat) == sorted(
        [
            *CONSTANTS,
            "ReadRefusal",
            "WriteRefusal",
            "form",
            "max_length",
            "min_length",
            *READS,
            *VALUE_READS,
            *WRITES,
        ]
    )
    assert _public(JsonPointerFormat.ReadRefusal) == ["length", "syntax"]
    assert _public(JsonPointerFormat.WriteRefusal) == ["length", "syntax", "unwritable"]
    for refusal in (
        JsonPointerFormat.DEFAULT_READ_REFUSAL,
        JsonPointerFormat.DEFAULT_WRITE_REFUSAL,
    ):
        assert _public(refusal) == _public(type(refusal)), refusal
    assert _public(JsonPointerFormat.DEFAULT_READ_REFUSAL) == ["length", "syntax"]
    assert _public(JsonPointerFormat.DEFAULT_WRITE_REFUSAL) == ["length", "syntax", "unwritable"]
    assert inspect.get_annotations(library.JsonPointerSyntaxError) == {
        "reason": library.Reason,
        "index": int,
    }
    assert inspect.get_annotations(library.JsonPointerConstraintError) == {
        "constraint": library.Constraint,
        "bound": int | None,
        "count": int | None,
    }
    assert inspect.get_annotations(library.JsonPointerTextError) == {"reason": library.TextReason}
    assert _public(library.JsonPointerParserError) == ["add_note", "args", "with_traceback"]
    assert library.JsonPointerSyntaxError.__mro__[1] is library.JsonPointerParserError
    assert library.JsonPointerConstraintError.__mro__[1] is library.JsonPointerParserError
    assert library.JsonPointerParserError.__mro__[1] is ValueError
    # The error of a value no form spells refuses no text, so it is no refusal of one.
    assert library.JsonPointerTextError.__mro__[1] is ValueError
    assert JsonPointerFormat.__mro__ == (JsonPointerFormat, object)
    assert JsonPointer.__slots__ == ("_text",)
    assert JsonPointer.__mro__ == (JsonPointer, object)


def test_the_reads_take_the_text_by_place_and_the_range_by_either() -> None:
    for name in READS:
        parameters = inspect.signature(getattr(JsonPointerFormat.STANDARD, name)).parameters
        assert list(parameters) == ["text", "pos", "endpos"], name
        assert parameters["text"].kind is inspect.Parameter.POSITIONAL_ONLY
        assert parameters["pos"].default == 0
        assert parameters["endpos"].default == 2**63 - 1
        assert parameters["pos"].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
        assert parameters["endpos"].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    for name in VALUE_READS:
        parameters = inspect.signature(getattr(JsonPointerFormat.STANDARD, name)).parameters
        assert list(parameters) == ["text", "fold", "start", "pos", "endpos"], name
        assert [parameters[p].kind for p in ("text", "fold", "start")] == [
            inspect.Parameter.POSITIONAL_ONLY
        ] * 3
        assert parameters["pos"].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    for name in WRITES:
        parameters = inspect.signature(getattr(JsonPointerFormat.STANDARD, name)).parameters
        (parameter,) = parameters.values()
        assert parameter.kind is inspect.Parameter.POSITIONAL_ONLY, name
    # Every option is by keyword alone.
    parameters = inspect.signature(JsonPointerFormat).parameters
    assert list(parameters) == [
        "form",
        "max_length",
        "min_length",
        "read_refusal",
        "write_refusal",
    ]
    assert {p.kind for p in parameters.values()} == {inspect.Parameter.KEYWORD_ONLY}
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
    for member in (*READS, *VALUE_READS, *WRITES, "form", "max_length", "min_length"):
        assert inspect.getdoc(getattr(JsonPointerFormat, member)), member
    for protocol in (JsonPointerFormat.ReadRefusal, JsonPointerFormat.WriteRefusal):
        assert inspect.getdoc(protocol)
        for member in _public(protocol):
            assert inspect.getdoc(getattr(protocol, member)), member
    for member in ("tokens", "parent", "child"):
        assert inspect.getdoc(getattr(JsonPointer, member)), member
    assert inspect.getdoc(JsonPointer.fragment)


def _public_classes() -> list[type]:
    """Every class of the surface, and every class nested in one as a public attribute."""
    found: list[type] = []
    waiting = [getattr(library, name) for name in library.__all__]
    while waiting:
        member = waiting.pop()
        if not inspect.isclass(member) or member in found:
            continue
        found.append(member)
        waiting += [
            value
            for attribute, value in vars(member).items()
            if not attribute.startswith("_") and inspect.isclass(value)
        ]
    return found


def test_every_public_class_names_the_package_and_is_found_by_its_name() -> None:
    classes = _public_classes()
    assert {cls.__qualname__ for cls in classes if "." in cls.__qualname__} == {
        "JsonPointerFormat.ReadRefusal",
        "JsonPointerFormat.WriteRefusal",
    }
    for cls in classes:
        assert cls.__module__ == "ltr8.jsonpointer", cls.__qualname__
        # The package and the qualified name find the class, so that a pickle by reference and a
        # copy give it back.
        found: object = library
        for part in cls.__qualname__.split("."):
            found = getattr(found, part)
        assert found is cls, cls.__qualname__
        assert pickle.loads(pickle.dumps(cls)) is cls
        assert copy.copy(cls) is cls
        assert copy.deepcopy(cls) is cls
    signature = str(inspect.signature(JsonPointerFormat))
    assert "_format" not in signature
    assert "read_refusal: ltr8.jsonpointer.JsonPointerFormat.ReadRefusal | None" in signature
    assert "write_refusal: ltr8.jsonpointer.JsonPointerFormat.WriteRefusal | None" in signature
    # The library's own refusals are of private classes, and keep their private module.
    for constant in (
        JsonPointerFormat.DEFAULT_READ_REFUSAL,
        JsonPointerFormat.DEFAULT_WRITE_REFUSAL,
    ):
        assert type(constant).__module__ == "ltr8.jsonpointer._format"
    for protocol in (JsonPointerFormat.ReadRefusal, JsonPointerFormat.WriteRefusal):
        get_type_hints(protocol)
        for member in _public(protocol):
            assert "return" in get_type_hints(getattr(protocol, member)), member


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
    assert get_type_hints(JsonPointerFormat.read)["return"] is JsonPointer
    assert get_type_hints(JsonPointerFormat.read)["text"] == str | library.Octets
    assert get_type_hints(JsonPointerFormat.try_read)["return"] == JsonPointer | None
    assert get_type_hints(JsonPointerFormat.read_str)["return"] is str
    assert get_type_hints(JsonPointerFormat.write)["return"] is str
    assert get_type_hints(JsonPointerFormat.write_str)["text"] is str
    assert get_type_hints(JsonPointerFormat.__init__)["max_length"] == int | None
    assert get_type_hints(JsonPointerFormat.__init__)["form"] == library.Form
    assert get_type_hints(JsonPointerFormat.max_length.fget)["return"] is int  # type: ignore[attr-defined]
    assert get_type_hints(JsonPointerFormat.min_length.fget)["return"] is int  # type: ignore[attr-defined]
    for protocol in (JsonPointerFormat.ReadRefusal, JsonPointerFormat.WriteRefusal):
        for member in _public(protocol):
            hints = get_type_hints(getattr(protocol, member))
            assert hints["return"] is Exception
            assert hints["fmt"] is JsonPointerFormat


def test_names_the_values_a_caller_may_meet() -> None:
    assert get_args(library.Reason) == ("CHARACTER", "PERCENT", "ENCODING", "START", "ESCAPE")
    assert get_args(library.Constraint) == ("MIN_LENGTH", "MAX_LENGTH")
    assert get_args(library.TextReason) == ("LONE_SURROGATE",)
    assert get_args(library.Form) == ("text", "fragment")
    assert get_args(library.Octets) == (bytes, bytearray, memoryview)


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
