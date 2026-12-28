"""The value, and the writing of its tokens."""

import re
from collections.abc import Iterable
from typing import Any, Self, final

from ._read import fragment_of

_SURROGATE = re.compile(r"[\ud800-\udfff]")
_NO_TOKENS = ()


def _write_token(token: object, position: int) -> str:
    """The text of one token: ``/``, then the token with its ``~`` and ``/`` escaped."""
    # Of the type: ``isinstance`` asks an object's ``__class__``, which it may answer itself.
    if not issubclass(type(token), str):
        raise TypeError(f"token {position} must be a str, not {type(token).__name__}")
    # By ``str``'s own methods, which a subclass cannot override. ``~`` is escaped first.
    return "/" + str.replace(str.replace(token, "~", "~0"), "/", "~1")  # type: ignore[arg-type]


def _write(tokens: Iterable[object], *, one: bool = False) -> str:
    """The text of the tokens. ``one`` says that there is the one token, whose place is no news."""
    written = [_write_token(token, position) for position, token in enumerate(tokens)]
    text = "".join(written)
    if _SURROGATE.search(text) is not None:
        # Looked for token by token only now that one is known, so that a refusal can say which.
        for position, each in enumerate(written):
            if _SURROGATE.search(each) is not None:
                which = "the token" if one else f"the token {position}"
                raise ValueError(f"{which} holds a lone surrogate, which no UTF-8 encodes")
        raise AssertionError("a lone surrogate was found in no token")
    return text


@final
class JsonPointer:
    """
    A JSON Pointer, RFC 6901: the reference tokens of a path into a JSON document, in order. It is
    immutable and hashable, and two are equal where their tokens are. The empty pointer, made by
    ``JsonPointer()``, has no token and is the whole document.

    It holds the pointer's text, which is the one text of its tokens: they are decoded when asked
    for. A ``str`` is an iterable of ``str``, so ``JsonPointer("abc")`` is a ``TypeError``: read a
    text with ``JsonPointerFormat.STANDARD.read``.

    The pointer evaluates nothing against a document. Making one from tokens, ``str(pointer)``,
    ``fragment()`` and asking its parts are not limited in length. A format's read and write are.

    Args:
        tokens: The reference tokens, decoded: any iterable of ``str`` but a ``str``.

    Raises:
        TypeError: if ``tokens`` is a ``str`` or ``bytes``, or a token is not a ``str``.
        ValueError: if a token holds a lone surrogate, which no UTF-8 writes. The message names its
            place. No other token is refused.
    """

    __slots__ = ("_text",)

    _text: str

    def __new__(cls, tokens: Iterable[str] = _NO_TOKENS, /) -> Self:
        if issubclass(type(tokens), str | bytes | bytearray | memoryview):
            raise TypeError(
                f"tokens must be an iterable of str, and a {type(tokens).__name__} is not read as "
                "one: JsonPointerFormat.STANDARD.read reads a text"
            )
        return cls._of(_write(tokens))

    @classmethod
    def _of(cls, text: str) -> Self:
        pointer = object.__new__(cls)
        object.__setattr__(pointer, "_text", text)
        return pointer

    @property
    def tokens(self) -> tuple[str, ...]:
        """The reference tokens, decoded: a new tuple of ``str`` each time, empty for no token."""
        text = self._text
        if not text:
            return ()
        # ``~1`` is read before ``~0``, so that ``~01`` is the token ``~1`` and not ``/``.
        return tuple(token.replace("~1", "/").replace("~0", "~") for token in text[1:].split("/"))

    @property
    def parent(self) -> Self | None:
        """The pointer without its last token, or None for the empty pointer, which has none."""
        text = self._text
        if not text:
            return None
        return self._of(text[: text.rindex("/")])

    def child(self, token: str, /) -> Self:
        """
        The pointer with one more token, which is decoded as ``JsonPointer`` takes tokens.

        Raises:
            TypeError: if the token is not a ``str``.
            ValueError: if it holds a lone surrogate, as ``JsonPointer`` refuses.
        """
        return self._of(self._text + _write([token], one=True))

    def fragment(self) -> str:
        """
        The URI fragment identifier, without the ``#``: the text in UTF-8, each octet that the
        production admits as itself and every other as ``%`` and two upper-case hexadecimal digits.
        It is the spelling with the fewest encodings. Not limited in length.
        """
        return fragment_of(self._text)

    def __str__(self) -> str:
        """The pointer's text, RFC 6901 section 3: the one text of its tokens."""
        return self._text

    def __repr__(self) -> str:
        return f"JsonPointer({self.tokens!r})"

    def __eq__(self, other: object) -> bool:
        # Of the type, which is final: ``isinstance`` asks an object's ``__class__``, which it may
        # answer itself, and such an object has no ``_text``.
        if type(other) is not JsonPointer:
            return NotImplemented
        return self._text == other._text

    def __hash__(self) -> int:
        return hash((JsonPointer, self._text))

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError("a JsonPointer does not change")

    def __delattr__(self, name: str) -> None:
        raise AttributeError("a JsonPointer does not change")

    def __reduce__(self) -> tuple[Any, ...]:
        return JsonPointer, (self.tokens,)
