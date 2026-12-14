"""
Whether a range of a text is longer or shorter than a number of octets of its UTF-8, where a code
point is one to four of them and a lone surrogate, which UTF-8 does not have, counts three. Neither
answers the length itself: each stops as soon as the characters left can change nothing.
"""


def is_longer_than(text: str, start: int, end: int, limit: int) -> bool:
    """Whether ``text[start:end]`` is of more than ``limit`` octets, copying none of the rest."""
    size = end - start
    if size > limit:
        # Each code point is one octet at least.
        return True
    # By ``str``'s own methods, which a subclass cannot override. ASCII is its size in octets.
    if size * 4 <= limit or str.isascii(text):
        return False
    return _octets(text, start, end) > limit


def is_shorter_than(text: str, start: int, end: int, least: int) -> bool:
    """Whether ``text[start:end]`` is of fewer than ``least`` octets."""
    size = end - start
    if size >= least:
        return False
    if size * 4 < least:
        # Each code point is four octets at most.
        return True
    if str.isascii(text):
        return True
    return _octets(text, start, end) < least


def _octets(text: str, start: int, end: int) -> int:
    # The range is no longer than the limit being tested, which is 65,536 at the most.
    return len(str.__getitem__(text, slice(start, end)).encode("utf-8", "surrogatepass"))
