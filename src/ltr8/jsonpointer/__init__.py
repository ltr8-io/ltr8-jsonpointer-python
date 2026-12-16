"""
Reads and writes JSON Pointers, RFC 6901: a pointer's text, and the URI fragment identifier that
spells one.

A ``JsonPointer`` is a small immutable value of this library's own, since the standard library has
none: it holds the one text of its tokens. ``JsonPointer.parse`` reads a text strictly and
``JsonPointer.parse_fragment`` a fragment, without its ``#``. Neither evaluates a pointer against a
document, which is an application's.

A refusal is a ``JsonPointerParserError``, which is a ``ValueError``: a
``JsonPointerSyntaxError`` with a reason and an index, or a ``JsonPointerConstraintError`` that
names the length option broken. Beside each read is one whose name begins ``try_``, which answers
None in place of a refusal, and one that answers whether.

A text that is of more than 1,024 code points, or a fragment of more than 8,192, is refused
before it is read, unless a ``JsonPointerParser`` or a ``JsonPointerFragmentParser`` is made with a
larger ``max_length``, to 8,192 and 65,536 at most. Writing and making a pointer are not limited.
"""

from ._errors import (
    Constraint,
    JsonPointerConstraintError,
    JsonPointerParserError,
    JsonPointerSyntaxError,
    Reason,
)
from ._pointer import JsonPointer, JsonPointerFragmentParser, JsonPointerParser
from ._tokens import array_index, is_after_last, is_array_index

__all__ = [
    "Constraint",
    "JsonPointer",
    "JsonPointerConstraintError",
    "JsonPointerFragmentParser",
    "JsonPointerParser",
    "JsonPointerParserError",
    "JsonPointerSyntaxError",
    "Reason",
    "array_index",
    "is_after_last",
    "is_array_index",
]

# Shown, and pickled, by the name a caller imports it by.
for _public in (
    JsonPointer,
    JsonPointerConstraintError,
    JsonPointerParserError,
    JsonPointerFragmentParser,
    JsonPointerParser,
    JsonPointerSyntaxError,
    array_index,
    is_after_last,
    is_array_index,
):
    _public.__module__ = __name__
del _public
