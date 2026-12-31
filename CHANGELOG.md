# Changelog

What each version of `ltr8-jsonpointer` changed. Its `MAJOR.MINOR` is the project's, the same in
every port; its patch is this port's own.

## 1.1.0 - YYYY-MM-DD

The parsers become one format, which reads a pointer and writes it, by the family's rules of a
format (ltr8-io/ltr8-io-standards#99). Against 1.0.0 it removes released names.

What a caller of 1.0.0 loses:

- `JsonPointerParser` and `JsonPointerFragmentParser`, with their `parse`, `try_parse`,
  `is_valid`, `max_length` and `min_length`.
- `JsonPointer`'s class methods `parse`, `try_parse`, `is_valid`, `parse_fragment`,
  `try_parse_fragment` and `is_valid_fragment`.
- Breaking: the `args` of `JsonPointerConstraintError` hold four items,
  `(message, constraint, bound, count)`, where 1.0.0's held three, `(message, constraint, bound)`.
  A caller that unpacked them, as `message, constraint, bound = error.args`, now raises
  `ValueError`; it unpacks four, or reads `error.constraint`, `error.bound` and `error.count`. One
  is still made with three arguments, its `count` then `None`.

What it gains:

- `JsonPointerFormat`: one immutable object that reads a pointer and writes it, made by its
  constructor with the keywords `form`, `'text'` or `'fragment'`, `max_length`, `min_length`,
  `read_refusal` and `write_refusal`. `JsonPointerFormat.STANDARD` and `JsonPointerFormat.FRAGMENT`
  are the two forms of no other option, and `form`, `max_length` and `min_length` answer what
  holds, the default included. Its reads are `read`, `read_str`, the text as given,
  and `read_value`, a value of the caller's folded from the tokens from a start, each with a
  `try_` beside it and `is_valid`, each of a text and of a range of one by `pos` and `endpos`. Its
  writes are `write`, `write_value`, of a caller's tokens, and `write_str`, each
  answering a `str`, with `is_writable`, `is_writable_value` and `is_writable_str`,
  true exactly where the write would write.
- A read takes octets as well as a `str`: the UTF-8 of a text in `bytes`, a `bytearray` or a
  `memoryview` of bytes, read in place, its index counting octets. The suite's 522 cases of `octets`
  are now run. Octets of a subclass of `bytes` or `bytearray` are read through the buffer of the
  built-in type, and a `str` of a subclass, as a text or a token, through `str`'s own methods: no
  method of the subclass is called, but a `__release_buffer__` from Python 3.12.
- `JsonPointerFormat.ReadRefusal` and `JsonPointerFormat.WriteRefusal`, the methods a refusal of
  the caller's has, which answer the exception a refused read or write raises, and never a value.
  Each is handed why and the format that refused. A read's `syntax` and `length` are handed the
  very object the read was given and its range; `length` the constraint, the count of code points,
  counted only for the refusal, and the bound. A write's `syntax`, of `write_str` alone, is handed
  the caller's text; its `length`, of every write, no text; and its `unwritable`, of a caller's
  tokens alone, the reason and nothing of the value. `DEFAULT_READ_REFUSAL` and
  `DEFAULT_WRITE_REFUSAL` are the library's own. Each protocol is shown by the package, as the
  other public names are, so the signature of `JsonPointerFormat` reads
  `read_refusal: ltr8.jsonpointer.JsonPointerFormat.ReadRefusal | None`, and a pickle of the class
  names `ltr8.jsonpointer`.
- `JsonPointerTextError`, a `ValueError` and no `JsonPointerParserError`, with a `reason` of its
  own, `TextReason`, whose one value is `'LONE_SURROGATE'`: what a write of a caller's tokens
  raises by default where a token holds a lone surrogate, which no form spells.
- The types `Form`, `Octets` and `TextReason`.
- `JsonPointerConstraintError.count`, the code points of the text refused, of the range read or of
  the text a write would have written, beside the `bound`. It is typed `int | None`, `None` being
  for a constraint that is no length, which no `Constraint` of this library is. It is the fourth of
  `args`, the break above.

What it must change:

- Each removed call becomes a call on a format, and the README's table gives the one for each.
- A write is held to the format's `max_length` and `min_length`, as a read is, so `STANDARD` refuses
  to write a pointer of more than 1,024 code points. `str(pointer)` and `pointer.fragment()` are
  not held, and write what they wrote.
- A read of octets, a `TypeError` in 1.0.0, is read.

`JsonPointer`'s other members, the questions of a token, `JsonPointerParserError`,
`JsonPointerSyntaxError` and its `Reason`, and `JsonPointerConstraintError`'s `constraint`,
`bound` and message and its `Constraint` are unchanged, and so is every answer of a read of a
`str`. The README's example of a refusal for `max_length` read a text within it, and raised
nothing: it now reads one beyond it.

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
