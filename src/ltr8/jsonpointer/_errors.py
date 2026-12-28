"""The refusals of a text and of a value to write, and the types of what they carry."""

from typing import Literal, TypeAlias

# A minor version may add a reason; a caller that matches every reason keeps a default arm.
Reason: TypeAlias = Literal["CHARACTER", "PERCENT", "ENCODING", "START", "ESCAPE"]
# A minor version may add a constraint; a caller that matches every constraint keeps a default arm.
Constraint: TypeAlias = Literal["MIN_LENGTH", "MAX_LENGTH"]
# A minor version may add a reason; a caller that matches every reason keeps a default arm.
TextReason: TypeAlias = Literal["LONE_SURROGATE"]


class JsonPointerParserError(ValueError):
    """
    Raised by the library's refusal of a text, read or written: always a ``JsonPointerSyntaxError``
    or a ``JsonPointerConstraintError``.
    """


class JsonPointerSyntaxError(JsonPointerParserError):
    """
    Raised when a text is not a JSON Pointer or a fragment of one.

    ``str(error)``, the message, is for reading and may be logged whatever the text: it holds
    numbers and no character of the text. No attribute holds the text. The traceback of an error
    that was caught does, as any exception's does: ``error.with_traceback(None)`` lets go of it.

    Attributes:
        reason: Why the text was refused. A text is judged in layers, and the refusal is the first,
            in the order of the text, of the lowest layer that refuses: the grammar of a fragment,
            then the encoding, then the pointer.

            - ``'CHARACTER'``: a fragment holds the character at ``index``, which its grammar does
              not admit.
            - ``'PERCENT'``: the ``%`` at ``index`` of a fragment is not followed by two
              hexadecimal digits.
            - ``'ENCODING'``: the text holds a lone surrogate at ``index``, or the octets of a
              fragment are no UTF-8 from the octet that its character at ``index`` writes.
            - ``'START'``: the text is not empty, and its first character, at ``index`` 0 of the
              part read, is not ``/``.
            - ``'ESCAPE'``: the ``~`` at ``index`` is not followed by ``0`` or ``1``. In a fragment
              it is the character that writes the ``~``, the ``%`` of ``%7E``.
        index: Where, as an index of code points into the text passed, and not into the part that
            ``pos`` and ``endpos`` gave.
    """

    reason: Reason
    index: int

    def __init__(self, message: str, reason: Reason, index: int) -> None:
        # All three are the exception's args, so that it pickles and copies as any exception does.
        super().__init__(message, reason, index)
        self.reason = reason
        self.index = index

    def __str__(self) -> str:
        return str(self.args[0])


class JsonPointerConstraintError(JsonPointerParserError):
    """
    Raised when the code points of a text, read or written, are fewer than the ``min_length`` of
    a format, or more than its ``max_length``, the default maximum where none is set. The text is
    not malformed and is not read: it has no index.

    Attributes:
        constraint: The option broken, ``'MIN_LENGTH'`` or ``'MAX_LENGTH'``. ``'MAX_LENGTH'`` is
            also the default maximum, where no option is set.
        bound: The figure the text's length was held to, in code points, an ``int``, for
            ``'MIN_LENGTH'`` and ``'MAX_LENGTH'``; ``None`` for every other constraint. It is the
            bound and nothing of the text.
        count: The code points of the text refused, an ``int``, for ``'MIN_LENGTH'`` and
            ``'MAX_LENGTH'``: of the range read, or of the text a write would have written.
            ``None`` for every other constraint. It is a count and nothing of the text.
    """

    constraint: Constraint
    bound: int | None
    count: int | None

    def __init__(
        self,
        message: str,
        constraint: Constraint,
        bound: int | None = None,
        count: int | None = None,
    ) -> None:
        super().__init__(message, constraint, bound, count)
        self.constraint = constraint
        self.bound = bound
        self.count = count

    def __str__(self) -> str:
        return str(self.args[0])


class JsonPointerTextError(ValueError):
    """
    Raised by the library's refusal of a write of tokens that no form spells: a token that holds a
    lone surrogate, which no UTF-8 encodes. It is no ``JsonPointerParserError``, since no text is
    refused, and holds nothing of the tokens.

    Attributes:
        reason: What is wrong with the value: ``'LONE_SURROGATE'``.
    """

    reason: TextReason

    def __init__(self, message: str, reason: TextReason) -> None:
        super().__init__(message, reason)
        self.reason = reason

    def __str__(self) -> str:
        return str(self.args[0])
