"""
Reads and writes JSON Pointers, RFC 6901: a pointer's text, and the URI fragment identifier that
spells one.

A ``JsonPointer`` is a small immutable value of this library's own, since the standard library has
none: it holds the one text of its tokens. A ``JsonPointerFormat`` reads a text to one and writes
one back as text, in one form, the pointer's text or its fragment without the ``#``, and under one
set of options: ``JsonPointerFormat.STANDARD`` and ``JsonPointerFormat.FRAGMENT`` are the two forms
of no other option. Nothing evaluates a pointer against a document, which is an application's.

A refusal of a text is a ``JsonPointerParserError``, which is a ``ValueError``: a
``JsonPointerSyntaxError`` with a reason and an index, or a ``JsonPointerConstraintError`` that
names the length option broken. A write of tokens that no form spells is a
``JsonPointerTextError``. A format made with refusals of the caller's own raises what they answer.
Beside each read is one whose name begins ``try_``, which answers None in place of a refusal, and
``is_valid``.

A text of more than 1,024 code points, or a fragment of more than 8,192, is refused before it is
read, unless a format is made with a larger ``max_length``, to 8,192 and 65,536 at most. A write is
held to the same length.
"""

from ._errors import (
    Constraint,
    JsonPointerConstraintError,
    JsonPointerParserError,
    JsonPointerSyntaxError,
    JsonPointerTextError,
    Reason,
    TextReason,
)
from ._format import Form, JsonPointerFormat
from ._pointer import JsonPointer
from ._read import Octets
from ._tokens import array_index, is_after_last, is_array_index

__all__ = [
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
    "array_index",
    "is_after_last",
    "is_array_index",
]

# Shown, and pickled, by the name a caller imports it by: a nested protocol by the package and its
# own qualified name, which is unchanged.
for _public in (
    JsonPointer,
    JsonPointerConstraintError,
    JsonPointerFormat,
    JsonPointerFormat.ReadRefusal,
    JsonPointerFormat.WriteRefusal,
    JsonPointerParserError,
    JsonPointerSyntaxError,
    JsonPointerTextError,
    array_index,
    is_after_last,
    is_array_index,
):
    _public.__module__ = __name__
del _public
