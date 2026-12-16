# Changelog

What each version of `ltr8-jsonpointer` changed. Its `MAJOR.MINOR` is the project's, the same in
every port; its patch is this port's own.

## Unreleased

### Changed

- **The base of every refusal is `JsonPointerParserError`**, a `ValueError`, named after the parser
  that raises it, and no longer `JsonPointerError`. It is a `JsonPointerSyntaxError` or a
  `JsonPointerConstraintError`, and no other; a later version may add a kind, so a caller keeps a
  default arm. The conformance suite is pinned to hub commit `2ef1b80`
  ([ltr8-io/ltr8-jsonpointer#42](https://github.com/ltr8-io/ltr8-jsonpointer/issues/42)).
- **A `JsonPointerConstraintError` carries `bound`**, the figure the text's length was held to, in
  code points, an `int`. It is the bound and nothing of the text.
- The length limits count code points, as the owner ruled, and no longer the octets of the text's
  UTF-8. The figures are the same: a pointer's default is 1,024 and its upper bound 8,192, and a
  fragment's are 8,192 and 65,536. A text of characters beyond ASCII that was over a `max_length` in
  octets may now be read, and one that met a `min_length` in octets may now be refused for it. A
  lone surrogate counts one, and so does each character beyond U+FFFF. The messages of a
  `JsonPointerConstraintError` say `code points` in place of `octets of UTF-8`.
- The library depends on ltr8-unicode-units, `>=1.0,<2`, which finds the first lone surrogate of a
  text and judges the octets of a fragment as UTF-8. Its own copy of the length bounds in octets
  is gone.
- The conformance suite is the hub's `1d08292`: 3,903 cases, 14 more than before, the limit cases
  sized in code points. 522 of them are of `octets` and skipped.
- A refusal holds nothing of the text: its message states the reason, the index and the limit, and
  no attribute or cause holds the text. This was so already; a test now holds every refusing path.
  (ltr8-io/ltr8-jsonpointer#28, ltr8-io/ltr8-jsonpointer#31)

### Added

- The first implementation: `JsonPointer`, with the read of a pointer's text and of a URI
  fragment, the write of both, `JsonPointerParser` and `JsonPointerFragmentParser` with the options
  `min_length` and `max_length`, `is_array_index`, `array_index` and `is_after_last`, and the
  refusals `JsonPointerSyntaxError` and `JsonPointerConstraintError`. It passes the project's
  conformance suite and skips the cases of `octets`, which a `str` cannot hold.
  (ltr8-io/ltr8-jsonpointer#18)
