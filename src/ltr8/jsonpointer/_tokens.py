"""The questions of one token: whether it is an array index, its value, and whether it is ``-``."""

# The greatest index that every port holds exactly: 2^53 - 1, which is sixteen digits.
_LARGEST = "9007199254740991"


def _check(token: object) -> None:
    # Of the type: ``isinstance`` asks an object's ``__class__``, which it may answer itself.
    if not issubclass(type(token), str):
        raise TypeError(f"the token must be a str, not {type(token).__name__}")


def is_array_index(token: str, /) -> bool:
    """
    Whether the token is RFC 6901's ``array-index``: ``0``, or ASCII digits not led by ``0``, of any
    length. No digit of another script is one, and nothing is read as a number.

    Raises:
        TypeError: if the token is not a ``str``.
    """
    _check(token)
    # By ``str``'s own methods, which a subclass cannot override. ``isdigit`` takes the digits of
    # every script, and ``isascii`` leaves 0 to 9.
    return (
        str.isascii(token)
        and str.isdigit(token)
        and (str.__len__(token) == 1 or str.__getitem__(token, 0) != "0")
    )


def array_index(token: str, /) -> int | None:
    """
    The value of an array index, or None for a token that is none and for one beyond 2^53 - 1,
    9,007,199,254,740,991, the greatest integer that every port holds. A token of any number of
    digits is judged, and none past sixteen is made an ``int``.

    Raises:
        TypeError: if the token is not a ``str``.
    """
    if not is_array_index(token):
        return None
    size = str.__len__(token)
    if size > len(_LARGEST):
        return None
    plain = str.__getitem__(token, slice(None))
    # Of the same number of digits, text is in the order of the numbers.
    if size == len(_LARGEST) and plain > _LARGEST:
        return None
    return int(plain)


def is_after_last(token: str, /) -> bool:
    """
    Whether the token is exactly ``-``, RFC 6901's reference to the element after the last.

    Raises:
        TypeError: if the token is not a ``str``.
    """
    _check(token)
    return str.__len__(token) == 1 and str.__getitem__(token, 0) == "-"
