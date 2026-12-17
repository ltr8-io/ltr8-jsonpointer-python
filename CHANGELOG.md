# Changelog

What each version of `ltr8-jsonpointer` changed. Its `MAJOR.MINOR` is the project's, the same in
every port; its patch is this port's own.

## Unreleased

## 1.0.0 - 2026-12-17

The first release. It reads and writes the JSON Pointers of RFC 6901, as a pointer's text and as a
URI fragment identifier without its `#`, strictly. It is imported as `ltr8.jsonpointer`
(ltr8-io/ltr8-jsonpointer#18).

- `JsonPointer`, an immutable value that holds the pointer's text: `parse`, `try_parse` and
  `is_valid`, and the same three of a fragment, each with `pos` and `endpos`; `tokens`, `parent`
  and `child`; `str(pointer)` and `fragment()`. A text is a `str`, and an index counts code points.
- `JsonPointerParser` and `JsonPointerFragmentParser`, with the options `min_length` and
  `max_length`. Every read holds its text to a length in code points: 1,024 for a pointer and 8,192
  for a fragment by default, and 8,192 and 65,536 at most (ltr8-io/ltr8-jsonpointer#12,
  ltr8-io/ltr8-jsonpointer#28).
- `JsonPointerParserError`, a `ValueError`, the base of every refusal of a read: a
  `JsonPointerSyntaxError` with a `reason` and an `index`, or a `JsonPointerConstraintError` with a
  `constraint` and its `bound`, the figure the length was held to (ltr8-io/ltr8-jsonpointer#42). A
  later version may add a kind, so a caller keeps a default arm. A refusal holds nothing of the
  text: its message states the reason and the index, or the option and its bound
  (ltr8-io/ltr8-jsonpointer#31).
- The tokens: `is_array_index`, `array_index`, to 2^53 - 1, and `is_after_last`, the questions
  RFC 6901 section 4 asks of a token.
- It requires Python 3.11 and depends on ltr8-unicode-units, `>=1.0,<2`, alone, which finds a lone
  surrogate and judges a fragment's octets as UTF-8. It passes the project's conformance suite and
  skips the cases of `octets`, which a `str` cannot hold.
