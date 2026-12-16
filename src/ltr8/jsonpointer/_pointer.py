"""The value, and the parsers made from options."""

import re
import sys
from collections.abc import Callable, Iterable
from functools import partial
from typing import Any, Self, final

from ._errors import JsonPointerParserError
from ._read import (
    FRAGMENT_MAX,
    FRAGMENT_UPPER,
    POINTER_MAX,
    POINTER_UPPER,
    Limits,
    fragment_of,
    read_fragment,
    read_pointer,
)

_SURROGATE = re.compile(r"[\ud800-\udfff]")
_NO_TOKENS = ()


def _write_token(token: object, position: int) -> str:
    """The text of one token: ``/``, then the token with its ``~`` and ``/`` escaped."""
    if not isinstance(token, str):
        raise TypeError(f"token {position} must be a str, not {type(token).__name__}")
    # By ``str``'s own methods, which a subclass cannot override. ``~`` is escaped first.
    return "/" + str.replace(str.replace(token, "~", "~0"), "/", "~1")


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
    text with ``JsonPointer.parse``.

    The pointer evaluates nothing against a document. Making one from tokens, writing one and
    asking its parts are not limited in length: a limit is on a text that is read.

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
        if isinstance(tokens, str | bytes | bytearray | memoryview):
            raise TypeError(
                f"tokens must be an iterable of str, and a {type(tokens).__name__} is not read as "
                "one: JsonPointer.parse reads a text"
            )
        return cls._of(_write(tokens))

    @classmethod
    def _of(cls, text: str) -> Self:
        pointer = object.__new__(cls)
        object.__setattr__(pointer, "_text", text)
        return pointer

    @classmethod
    def parse(cls, text: str, /, pos: int = 0, endpos: int = sys.maxsize) -> Self:
        """
        Reads a pointer's text, RFC 6901 section 3: empty, or each token after a ``/``, with ``~0``
        for ``~`` and ``~1`` for ``/``. Every other code point stands for itself. A lone surrogate
        is refused. The text is held to the default maximum, 1,024 code points, before any
        character is read: ``JsonPointerParser`` raises it, to 8,192 at most.

        ``pos`` and ``endpos`` read a part of a larger text with no copy of the rest, as
        ``re.Pattern.match`` takes them: a negative one is 0 and one past the text is its end. The
        whole part has to be a pointer, and an index counts from the start of the text.

        Raises:
            JsonPointerSyntaxError: if the text is not a pointer.
            JsonPointerConstraintError: if it is of more code points than the default maximum.
            TypeError: if the text is not a ``str``, which bytes are not, or an index is no ``int``.
        """
        return cls._of(read_pointer(text, _POINTER_DEFAULT, pos, endpos))

    @classmethod
    def try_parse(cls, text: str, /, pos: int = 0, endpos: int = sys.maxsize) -> Self | None:
        """
        As ``parse``, with None in place of either refusal. The empty pointer is a pointer and no
        refusal, and it is true: it has no ``__len__`` or ``__bool__``. A wrong type still raises.
        """
        try:
            return cls._of(read_pointer(text, _POINTER_DEFAULT, pos, endpos))
        except JsonPointerParserError:
            return None

    @classmethod
    def is_valid(cls, text: str, /, pos: int = 0, endpos: int = sys.maxsize) -> bool:
        """Whether ``parse`` reads the text, or the part of it, without a refusal."""
        return cls.try_parse(text, pos, endpos) is not None

    @classmethod
    def parse_fragment(cls, text: str, /, pos: int = 0, endpos: int = sys.maxsize) -> Self:
        """
        Reads a URI fragment identifier, RFC 6901 section 6, without the ``#`` that separates it
        from the rest of a URI: RFC 3986's ``fragment`` production, whose characters are ASCII.
        Each ``%XX`` stands for one octet, of any value, and the octets are the pointer's text in
        UTF-8. A ``#`` is refused as any character the production does not admit is. The text is
        held to the default maximum, 8,192 code points, which ``JsonPointerFragmentParser`` raises,
        to 65,536 at most.

        ``pos`` and ``endpos`` are as ``parse`` takes them.

        Raises:
            JsonPointerSyntaxError: if the text is not the fragment of a pointer.
            JsonPointerConstraintError: if it is of more code points than the default maximum.
            TypeError: if the text is not a ``str``, which bytes are not, or an index is no ``int``.
        """
        return cls._of(read_fragment(text, _FRAGMENT_DEFAULT, pos, endpos))

    @classmethod
    def try_parse_fragment(
        cls, text: str, /, pos: int = 0, endpos: int = sys.maxsize
    ) -> Self | None:
        """As ``parse_fragment``, with None in place of either refusal. A wrong type raises."""
        try:
            return cls._of(read_fragment(text, _FRAGMENT_DEFAULT, pos, endpos))
        except JsonPointerParserError:
            return None

    @classmethod
    def is_valid_fragment(cls, text: str, /, pos: int = 0, endpos: int = sys.maxsize) -> bool:
        """Whether ``parse_fragment`` reads the text, or the part of it, without a refusal."""
        return cls.try_parse_fragment(text, pos, endpos) is not None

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
        if not isinstance(other, JsonPointer):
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


def _whole(name: str, given: object, upper: int) -> int | None:
    if given is None:
        return None
    # A bool is an int in Python, and no number of octets.
    if not isinstance(given, int) or isinstance(given, bool):
        raise TypeError(f"{name} must be an int, not {type(given).__name__}")
    # A plain int, made before it is compared: an ``int`` subclass may compare as it likes, and an
    # ``IntEnum`` would otherwise be shown and pickled as itself.
    whole = int.__index__(given)
    if whole < 0:
        raise ValueError(f"{name} is below 0")
    if whole > upper:
        raise ValueError(f"{name} is above {upper}, the upper bound")
    return whole


class _Parser:
    """What a parser of a pointer's text and a parser of a fragment share."""

    __slots__ = ("_least", "_most")

    _default: int
    _upper: int
    _read: Callable[[str, Limits, int, int], str]

    _least: int | None
    _most: int | None

    def __init__(self, *, max_length: int | None = None, min_length: int | None = None) -> None:
        most = _whole("max_length", max_length, self._upper)
        least = _whole("min_length", min_length, self._upper)
        ceiling = self._default if most is None else most
        if least is not None and least > ceiling:
            raise ValueError("min_length is above max_length, set or by default")
        object.__setattr__(self, "_most", most)
        object.__setattr__(self, "_least", least)

    @property
    def max_length(self) -> int | None:
        """The most code points that was set, or None: then it is the default."""
        return self._most

    @property
    def min_length(self) -> int | None:
        """The fewest code points that was set, or None where none is."""
        return self._least

    def parse(self, text: str, /, pos: int = 0, endpos: int = sys.maxsize) -> JsonPointer:
        """
        As ``JsonPointer.parse`` or ``JsonPointer.parse_fragment`` reads, held to the options in
        place of the defaults.

        Raises:
            JsonPointerSyntaxError: if the text is not of the form.
            JsonPointerConstraintError: if its code points are a number the options refuse.
            TypeError: if the text is not a ``str`` or an index is no ``int``.
        """
        return JsonPointer._of(self._read(text, self._limits(), pos, endpos))

    def try_parse(
        self, text: str, /, pos: int = 0, endpos: int = sys.maxsize
    ) -> JsonPointer | None:
        """As ``parse``, with None in place of either refusal. A wrong type still raises."""
        try:
            return JsonPointer._of(self._read(text, self._limits(), pos, endpos))
        except JsonPointerParserError:
            return None

    def is_valid(self, text: str, /, pos: int = 0, endpos: int = sys.maxsize) -> bool:
        """Whether ``parse`` reads the text, or the part of it, without a refusal."""
        return self.try_parse(text, pos, endpos) is not None

    def _limits(self) -> Limits:
        return Limits(
            0 if self._least is None else self._least,
            self._default if self._most is None else self._most,
        )

    def _given(self) -> dict[str, Any]:
        given = {"max_length": self._most, "min_length": self._least}
        return {name: number for name, number in given.items() if number is not None}

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, _Parser) or type(other) is not type(self):
            return NotImplemented
        return (self._most, self._least) == (other._most, other._least)

    def __hash__(self) -> int:
        return hash((type(self), self._most, self._least))

    def __repr__(self) -> str:
        options = ", ".join(f"{name}={number}" for name, number in self._given().items())
        return f"{type(self).__name__}({options})"

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError(f"a {type(self).__name__} does not change")

    def __delattr__(self, name: str) -> None:
        raise AttributeError(f"a {type(self).__name__} does not change")

    def __reduce__(self) -> tuple[Any, ...]:
        return partial(type(self), **self._given()), ()


@final
class JsonPointerParser(_Parser):
    """
    Reads a pointer's text as ``JsonPointer.parse`` does, with options on its length. It is
    immutable, so it may be shared between threads, and two of the same options are equal.

    Each option counts the code points of the text as written, a lone surrogate one, and is judged
    before any character is read. ``max_length`` is 1,024 where it is not set, and 8,192 is the
    most it can be. ``min_length`` is 0 where it is not set. The options are refused where one is
    below 0, where ``max_length`` is above 8,192 and where ``min_length`` is above the
    ``max_length``, set or by default. A ``max_length`` of 0 admits the empty text alone.

    Every read takes ``pos`` and ``endpos``, as ``JsonPointer.parse`` does, and holds the part
    alone to the options.

    Args:
        max_length: The most code points, or None.
        min_length: The fewest, or None.

    Raises:
        TypeError: if an option is not an ``int``, a ``bool`` among them.
        ValueError: if the options admit nothing.
    """

    __slots__ = ()

    _default = POINTER_MAX
    _upper = POINTER_UPPER
    _read = staticmethod(read_pointer)


@final
class JsonPointerFragmentParser(_Parser):
    """
    Reads a fragment as ``JsonPointer.parse_fragment`` does, with options on its length. As
    ``JsonPointerParser`` is, but the length is that of the fragment as written: ``%C3%A9`` is six
    code points. ``max_length`` is 8,192 where it is not set, and 65,536 is the most it can be.

    Args:
        max_length: The most code points, or None.
        min_length: The fewest, or None.

    Raises:
        TypeError: if an option is not an ``int``, a ``bool`` among them.
        ValueError: if the options admit nothing.
    """

    __slots__ = ()

    _default = FRAGMENT_MAX
    _upper = FRAGMENT_UPPER
    _read = staticmethod(read_fragment)


_POINTER_DEFAULT = Limits(0, POINTER_MAX)
_FRAGMENT_DEFAULT = Limits(0, FRAGMENT_MAX)
