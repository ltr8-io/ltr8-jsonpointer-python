"""The refusals of a text, and the types of what they carry."""

from typing import Literal, TypeAlias

Reason: TypeAlias = Literal["CHARACTER", "PERCENT", "ENCODING", "START", "ESCAPE"]
Constraint: TypeAlias = Literal["MIN_LENGTH", "MAX_LENGTH"]


class JsonPointerError(ValueError):
    """
    Raised by every read that refuses, and by the making of a pointer from a token that holds a lone
    surrogate. It is always a ``JsonPointerSyntaxError`` or a ``JsonPointerConstraintError``.
    """


class JsonPointerSyntaxError(JsonPointerError):
    """
    Raised when a text is not a JSON Pointer or a fragment of one, or a token cannot be written.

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
              fragment are no UTF-8 from the octet that its character at ``index`` writes. A token
              to write that holds a lone surrogate is refused for this too, and has no index.
            - ``'START'``: the text is not empty, and its first character, at ``index`` 0 of the
              part read, is not ``/``.
            - ``'ESCAPE'``: the ``~`` at ``index`` is not followed by ``0`` or ``1``. In a fragment
              it is the character that writes the ``~``, the ``%`` of ``%7E``.
        index: Where, as an index of code points into the text passed, and not into the part that
            ``pos`` and ``endpos`` gave. ``None`` for a token to write.
    """

    reason: Reason
    index: int | None

    def __init__(self, message: str, reason: Reason, index: int | None) -> None:
        # All three are the exception's args, so that it pickles and copies as any exception does.
        super().__init__(message, reason, index)
        self.reason = reason
        self.index = index

    def __str__(self) -> str:
        return str(self.args[0])


class JsonPointerConstraintError(JsonPointerError):
    """
    Raised when the octets of a text's UTF-8 are fewer than the ``min_length`` of a parser, or more
    than its ``max_length``, or than the default maximum where none is set. The text is not
    malformed and is not read: it has no index.

    Attributes:
        constraint: The option broken, ``'MIN_LENGTH'`` or ``'MAX_LENGTH'``. ``'MAX_LENGTH'`` is
            also the default maximum, where no option is set.
    """

    constraint: Constraint

    def __init__(self, message: str, constraint: Constraint) -> None:
        super().__init__(message, constraint)
        self.constraint = constraint

    def __str__(self) -> str:
        return str(self.args[0])
