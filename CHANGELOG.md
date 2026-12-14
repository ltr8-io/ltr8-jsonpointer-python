# Changelog

What each version of `ltr8-jsonpointer` changed. The versions are the project's, the same in every
port.

## Unreleased

### Added

- The first implementation: `JsonPointer`, with the read of a pointer's text and of a URI
  fragment, the write of both, `JsonPointerParser` and `JsonPointerFragmentParser` with the options
  `min_length` and `max_length`, `is_array_index`, `array_index` and `is_after_last`, and the
  refusals `JsonPointerSyntaxError` and `JsonPointerConstraintError`. It passes the project's
  conformance suite and skips the cases of `octets`, which a `str` cannot hold.
  (ltr8-io/ltr8-jsonpointer#18)
