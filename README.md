# ltr8-jsonpointer-python

`ltr8-jsonpointer` reads and writes the JSON Pointer of [RFC
6901](https://www.rfc-editor.org/rfc/rfc6901), as the text of a pointer and as the fragment of a
URI that spells one. It reads a text strictly, says why and where it refuses one, and writes the
tokens of a pointer back as text. It does not evaluate a pointer against a document: that is an
application's.

The standard library has no type for a JSON Pointer, so the value is a small immutable type of this
library's own, `JsonPointer`, which holds the pointer's one text. A format, `JsonPointerFormat`,
reads a text and writes one: a `str`, or the octets of its UTF-8 in a `bytes`, a `bytearray` or a
`memoryview`.

It is the Python port of the ltr8-jsonpointer project, whose hub is
[ltr8-io/ltr8-jsonpointer](https://github.com/ltr8-io/ltr8-jsonpointer). Every port reads and
refuses alike, by the project's conformance suite. The documentation of the ltr8 libraries is
published at https://ltr8.io.

## Requirements

- Python 3.11 or later.
- One dependency, [ltr8-unicode-units](https://github.com/ltr8-io/ltr8-unicode-units) 1.0 or later
  in its 1.x line, another ltr8 library. It finds the first lone surrogate of a text and
  judges a fragment's octets as UTF-8.
- Typed: the package carries `py.typed`, and its own types pass `mypy --strict`.

The package is `ltr8-jsonpointer`:

```
pip install ltr8-jsonpointer
```

It is imported as `ltr8.jsonpointer`, and `ltr8` is a namespace package that other ltr8 libraries
share.

## A first look

```python
from ltr8.jsonpointer import JsonPointer, JsonPointerFormat

STANDARD = JsonPointerFormat.STANDARD
pointer = STANDARD.read("/foo/a~1b/0")
pointer.tokens  # ('foo', 'a/b', '0')
STANDARD.write(pointer)  # '/foo/a~1b/0'
pointer.parent  # JsonPointer(('foo', 'a/b'))
pointer.parent.child("~")  # JsonPointer(('foo', 'a/b', '~'))
JsonPointerFormat.FRAGMENT.write_value(["m~n", "c%d"])  # '/m~0n/c%25d'
```

A text that is refused raises a `ValueError` that says why and where. The message holds no
character of the text:

```python
from ltr8.jsonpointer import JsonPointerSyntaxError

try:
    STANDARD.read("/a/~2")
except JsonPointerSyntaxError as error:
    error.reason  # 'ESCAPE'
    error.index  # 3
    str(error)  # "the '~' at index 3 is not followed by '0' or '1'"
```

A URI fragment is read without its `#`, and every `%XX` stands for an octet of the pointer's UTF-8.
A read takes the octets of a text as well as a `str`:

```python
FRAGMENT = JsonPointerFormat.FRAGMENT
FRAGMENT.read("/a%2Fb/%C3%A9").tokens  # ('a', 'b', 'é')
STANDARD.read(b"/caf\xc3\xa9").tokens  # ('café',)
```

Beside each read is one whose name begins `try_`, which answers `None` where it refuses, and
`is_valid`, which answers whether. Neither raises, nor calls a refusal. The empty pointer is a
pointer and no refusal, and so is true:

```python
STANDARD.try_read("/a~")  # None
STANDARD.try_read("")  # JsonPointer(())
STANDARD.is_valid("/a/b")  # True
```

A format is made of options on the length of the text, which it judges before it reads a
character, and names the option in the refusal. A write is held to them as a read is:

```python
from ltr8.jsonpointer import JsonPointerConstraintError

short = JsonPointerFormat(max_length=8, min_length=2)
short.read("/foo")  # JsonPointer(('foo',))
try:
    short.read("/foo/bar/baz")
except JsonPointerConstraintError as error:
    error.constraint  # 'MAX_LENGTH'
    error.bound, error.count  # (8, 12)
short.is_writable_value(["foo", "bar", "baz"])  # False
```

A read can make a value of the caller's own, by a function handed each token in turn, as
`functools.reduce` is, from a start. It is called only once the whole text is read:

```python
STANDARD.read_value("/a/b/c", lambda count, token: count + 1, 0)  # 3
```

A refusal of the caller's own is given to the format, and answers the exception that a refused read
or write raises. It is handed the very text the read was given, its range, the format, and why:

```python
class Refusal:
    def syntax(self, text, pos, endpos, fmt, reason, index):
        return ValueError(f"no pointer: {reason} at {index}")

    def length(self, text, pos, endpos, fmt, constraint, count, bound):
        return ValueError(f"{count} code points, over {bound}")


mine = JsonPointerFormat(max_length=4, read_refusal=Refusal())
try:
    mine.read("/abcd")
except ValueError as error:
    str(error)  # '5 code points, over 4'
```

The questions of one token are functions:

```python
from ltr8.jsonpointer import array_index, is_after_last, is_array_index

is_array_index("007")  # False
array_index("42")  # 42
array_index("9007199254740992")  # None
is_after_last("-")  # True
```

## The public surface

Everything is in `ltr8.jsonpointer`. A text, a value and a refusal's arguments are positional only,
and each option is by keyword. A text is a `str`, or its UTF-8 in `bytes`, a `bytearray` or a
`memoryview` of bytes, the type `Octets`.

| Task                                                | Name                                                            |
| --------------------------------------------------- | --------------------------------------------------------------- |
| A pointer                                           | `JsonPointer(tokens=(), /)`, of any iterable of `str` but a `str` |
| Its tokens, decoded                                 | `pointer.tokens`, a tuple of `str`                              |
| Without its last token                              | `pointer.parent`, `None` for the pointer of no token            |
| With one more token                                 | `pointer.child(token, /)`                                       |
| Its text, and its fragment, held to no length       | `str(pointer)`, `pointer.fragment()`                            |
| A format, made from options                         | `JsonPointerFormat(*, form="text", max_length=None, min_length=None, read_refusal=None, write_refusal=None)` |
| The formats of no option                            | `JsonPointerFormat.STANDARD`, `JsonPointerFormat.FRAGMENT`      |
| What holds in a format, the defaults included       | `fmt.form`, `fmt.max_length`, `fmt.min_length`                  |
| The two forms                                       | `Form`: `'text'`, the pointer's text, and `'fragment'`, a URI fragment without its `#` |
| Read a pointer, and raise a refusal                 | `fmt.read(text, /, pos=0, endpos=sys.maxsize)`     |
| Read the text as it is given, judged                | `fmt.read_str(text, /, pos=0, endpos=sys.maxsize)`, a `str`     |
| Read a value of the caller's, token by token        | `fmt.read_value(text, fold, start, /, pos=0, endpos=sys.maxsize)` |
| Each read, with `None` in place of a refusal        | `fmt.try_read`, `try_read_str`, `try_read_value`   |
| Whether a text is read                              | `fmt.is_valid(text, /, pos=0, endpos=sys.maxsize)`              |
| Write a pointer, tokens, or a text as given         | `fmt.write(pointer, /)`, `write_value(tokens, /)`, `write_str(text, /)`, each a `str` |
| Whether each write writes                           | `fmt.is_writable`, `is_writable_value`, `is_writable_str` |
| A refusal of the caller's own                       | `JsonPointerFormat.ReadRefusal`, `JsonPointerFormat.WriteRefusal`, the methods each needs |
| The library's refusals                              | `JsonPointerFormat.DEFAULT_READ_REFUSAL`, `DEFAULT_WRITE_REFUSAL` |
| Whether a token is an array index, and its value    | `is_array_index(token, /)`, `array_index(token, /)`             |
| Whether a token is `-`                              | `is_after_last(token, /)`                                       |
| A text that is no pointer or fragment               | `JsonPointerSyntaxError`: `reason`, `index`                     |
| A text of a length the options refuse               | `JsonPointerConstraintError`: `constraint`, `bound`, `count`    |
| Either of them                                      | `JsonPointerParserError`, a `ValueError`                        |
| Tokens to write that no form spells                 | `JsonPointerTextError`, a `ValueError`: `reason`, `'LONE_SURROGATE'` |
| A token that holds a lone surrogate, made a pointer | a plain `ValueError`, from `JsonPointer(...)` and `child`       |
| The types of those names, to annotate with          | `Reason`, `Constraint`, `TextReason`, `Form`, `Octets`          |

A pointer is immutable, hashable, and equal to another of the same tokens, and it pickles. A format
is immutable too, hashable, equal to another of the same options and the same refusals, and it
pickles where its refusals do. Make one, keep it, and share it between threads.

A refusal of the caller's is any object with the methods, called by position, each answering the
exception to raise; a format refuses one that lacks a method with a `TypeError` when it is made.
`ReadRefusal.syntax(text, pos, endpos, fmt, reason, index)` and
`ReadRefusal.length(text, pos, endpos, fmt, constraint, count, bound)` are handed the very object
the read was given and its range, held to the text. `WriteRefusal.syntax(text, fmt, reason, index)`
is handed the caller's text, of `write_str` alone; `WriteRefusal.length(fmt, constraint, count,
bound)` no text; and `WriteRefusal.unwritable(fmt, reason)` nothing of the tokens. The count is of
code points, and is counted only for the refusal.

### The calls of 1.0.0, and those that take their place

| 1.0.0                                               | Now                                                             |
| --------------------------------------------------- | --------------------------------------------------------------- |
| `JsonPointer.parse(text, ...)`                      | `JsonPointerFormat.STANDARD.read(text, ...)`       |
| `JsonPointer.try_parse`, `is_valid`                 | `STANDARD.try_read`, `STANDARD.is_valid`           |
| `JsonPointer.parse_fragment(text, ...)`             | `JsonPointerFormat.FRAGMENT.read(text, ...)`       |
| `JsonPointer.try_parse_fragment`, `is_valid_fragment` | `FRAGMENT.try_read`, `FRAGMENT.is_valid`         |
| `JsonPointerParser(max_length=..., min_length=...)` | `JsonPointerFormat(max_length=..., min_length=...)`             |
| `JsonPointerFragmentParser(...)`                    | `JsonPointerFormat(form="fragment", ...)`                       |
| `parser.parse`, `try_parse`, `is_valid`             | `fmt.read`, `try_read`, `is_valid`    |
| `str(pointer)`, `pointer.fragment()`                | unchanged, and held to no length; `fmt.write(pointer)` is held to the format's |
| `message, constraint, bound = error.args`, of a `JsonPointerConstraintError` | `message, constraint, bound, count = error.args`, or `error.constraint`, `error.bound` and `error.count`: `args` holds four items, the count last |

## Conformance to RFC 6901

The library answers every case of the project's conformance suite, kept at the hub, at the commit
its file `SUITE_PIN` names: 4,031 cases of 19 files, written to version 3 of the case format. It
runs all 4,031 and skips none: the 522 cases of `octets`, the 136 of a lone surrogate, as a `str`
can hold one, 30 of them a token to write that holds one, and the 506 that write a value, 108 of
them under options and 85 refused. Every refusal for a length is held to its count and its bound,
the 148 that state a count among them. Each case is asked of the format made with its options, of
the constant where it has none, and of one made with refusals of the caller's own: of every read,
of a pointer, of the text as given and of a value folded from its tokens, raising and quiet, and
the check; of a range of a larger text; of the text's UTF-8 as `bytes`, a `bytearray` and a
`memoryview`; of the write of the text as given; and of every write and its check. Each text read
is written by every write, and read back. The 302 cases of `array-index` are asked of
`is_array_index`, `is_after_last` and `array_index`.

## The limits

Every read of a format is limited in the code points of its text, before a character of it is
read, and every write of a format in the code points of the text it writes. The limits are the
library's own, and RFC 6901 and RFC 3986 set none.

| What is read and written                      | Default | Upper bound |
| --------------------------------------------- | ------: | ----------: |
| A JSON Pointer                                | 1,024   | 8,192       |
| A JSON Pointer as a URI fragment              | 8,192   | 65,536      |

- **A text over the default is refused** with a `JsonPointerConstraintError`, whose `constraint` is
  `'MAX_LENGTH'`, and not with a `JsonPointerSyntaxError`: the text is not malformed, the library
  declines it. `read` raises the two apart. `try_read` and `is_valid`
  answer `None` and `False` for both, so a caller who wants to tell them apart reads with
  `read`. The message says code points: `the text is of more code points than
  max_length 1024`.
- **A caller raises the limit** with a format, to the upper bound at most:

  ```python
  big = JsonPointerFormat(max_length=4096)
  big.max_length  # 4096
  big.read("/" + "a" * 4000).tokens[0][:3]  # 'aaa'
  STANDARD.max_length  # 1024
  ```

- **The upper bound is the last.** A `max_length` above it makes no format, and there is no way to
  say that there is no limit. A text beyond it takes a reader of one's own.
- **`min_length` counts code points too**, and is refused first. Options that admit nothing are a
  `ValueError`: one below 0, a `max_length` above the upper bound, and a `min_length` above the
  `max_length` that is set or the default. A `max_length` of 0 admits the empty text alone.
- **A character is one code point**, whatever its UTF-8: `/é` is 2 and `/😀` is 2, a lone surrogate
  counts 1, and in a fragment `%C3%A9` is 6. A text is counted as it is written, and a `str` is its
  code points, so its length is the count and nothing is encoded or copied for it. Octets are
  counted in code points too, by ltr8-unicode-units, each ill-formed part of UTF-8 as one, before
  they are decoded.
- **The length is judged before any character is read**, so a text that the options refuse is
  refused for that, whatever else is wrong with it.
- **A read of a range holds the range alone.** What stands around it is no part of its size.
- **A write is held to the format's bounds, as a read is.** `STANDARD` refuses to write a pointer of
  more than 1,024 code points, and the refusal is a `JsonPointerConstraintError` handed no text.
  Making a pointer is not limited, and neither are `str(pointer)` and `pointer.fragment()`.
- **A fragment written may be shorter than the one read**, since a write spells the fewest escapes.
  So a fragment read under a `min_length` may be too short to write under it: `%41%41` reads to the
  token `AA`, and writes as `/AA`. `write_str` writes the text as it was read.
- **An array index has no limit**: a token is judged and not read, however many digits it has.

## What a read costs

Measured by `scripts/measure.py`, on one machine that was not idle, so each figure is good to about
a fifth: the best of five runs of the call alone, its answer, its reason and its index checked
before the clock starts. The memory is the most that `tracemalloc` saw allocated beyond the text
given. No test of the library holds a clock.

| One read                                                 | Python 3.11 | Python 3.15 | Memory (3.11) |
| -------------------------------------------------------- | ----------: | ----------: | ------------: |
| A pointer of 1,024 code points                           | 1.2 us      | 0.9 us      | 260 B         |
| A pointer of 8,192 code points                           | 3.2 us      | 2.9 us      | 260 B         |
| The same, `~0` repeated                                  | 47 us       | 44 us       | 1.3 KB        |
| The same, `é~0` repeated                                 | 68 us       | 74 us       | 1.3 KB        |
| The same, of characters of four octets                   | 22 us       | 24 us       | 260 B         |
| A fragment of 8,192 code points                          | 15 us       | 10 us       | 1.3 KB        |
| A fragment of 65,536 code points                         | 112 us      | 76 us       | 1.3 KB        |
| The same, `%C3%A9` repeated (10,922 escapes)             | 0.72 ms     | 0.70 ms     | 219 KB        |
| The same, `a%41` repeated                                | 0.78 ms     | 0.75 ms     | 230 KB        |
| The same, `=` repeated and a `%41` last                  | 0.98 ms     | 0.94 ms     | 656 KB        |
| A pointer of 3 characters, from a document of 2 million  | 0.9 us      | 0.7 us      | 284 B         |
| A text of 100 million characters, refused for its length | 1.7 us      | 1.3 us      | 1.6 KB        |

| One read of octets                                       | Python 3.11 | Python 3.15 | Memory (3.11) |
| -------------------------------------------------------- | ----------: | ----------: | ------------: |
| A pointer of 8,192 code points                           | 6.8 us      | 6.8 us      | 9.8 KB        |
| The same, of characters of four octets, a `bytearray`    | 54 us       | 56 us       | 165 KB        |
| A fragment of 65,536 code points                         | 0.21 ms     | 0.14 ms     | 68 KB         |
| The same, `%C3%A9` repeated, a `memoryview`              | 1.2 ms      | 1.2 ms      | 285 KB        |
| A pointer of 3 octets, from a document of 2 million      | 3.5 us      | 3.6 us      | 1.9 KB        |

| One write                                                | Python 3.11 | Python 3.15 | Memory (3.11) |
| -------------------------------------------------------- | ----------: | ----------: | ------------: |
| A pointer of 8,192 code points                           | 0.3 us      | 0.3 us      | 132 B         |
| The same, of its tokens                                  | 40 us       | 47 us       | 8.6 KB        |
| A fragment of a pointer of `é~0` repeated, 8,192 code points | 0.89 ms | 0.94 ms     | 1.0 MB        |

| The dearest refusal of each kind                                 | Python 3.11 | Python 3.15 | Memory (3.11) |
| ---------------------------------------------------------------- | ----------: | ----------: | ------------: |
| A pointer of 8,192 code points, the `~` last                     | 4.0 us      | 3.7 us      | 1.6 KB        |
| The same, `~0` repeated                                          | 48 us       | 45 us       | 1.6 KB        |
| The same, `é~0` repeated                                         | 72 us       | 75 us       | 1.6 KB        |
| The same, a lone surrogate last                                  | 20 us       | 22 us       | 1.7 KB        |
| A fragment of 65,536 code points, a character or `%` last        | 93 us       | 56 us       | 1.6 KB        |
| The same, `a%41` repeated                                        | 0.62 ms     | 0.6 ms      | 1.6 KB        |
| The same, `%C3%A9` repeated, a fault of UTF-8 last               | 1.3 ms      | 0.80 ms     | 219 KB        |
| The same, `%C3%A9` repeated, the `~` last                        | 1.3 ms      | 0.81 ms     | 219 KB        |

- **The worst memory is ten times the code points**, for a fragment of `=` signs that holds an
  escape: the text is made into octets with each `=` written as three, which `binascii.a2b_qp` needs
  so that it reads no `=` as an escape. A fragment of 65,536 code points holds 656 KB at the most.
  One of escaped UTF-8 holds 3.4 times its code points, and one with no escape holds 1.6 KB.
- **The worst time is a fragment that is made of escapes**, the last of its octets that is a fault
  coming after all of them: about 1.3 ms for 65,536 code points, twice what the read of the same
  text costs. A pointer's worst is of `~` signs, one regex step for each, 40 to 76 us at 8,192 code
  points, and the same as its read.
- **A pointer's text is not copied.** A read of a whole `str` holds that `str` itself, and the
  `JsonPointer` is 40 bytes beyond it. A part of a larger text is copied once, and nothing of what
  stands around it.
- **Octets are decoded once**, the range alone, after their length is counted, in place, by
  ltr8-unicode-units. A pointer's octets are judged as UTF-8 and then decoded, and a fragment's are
  judged by its grammar first, then decoded as ASCII and read as a `str` is. So a read of octets
  costs about twice the read of the `str`, and holds the decoded text.
- **A write of a pointer answers the text the pointer holds**, after its length is judged; a write
  of tokens joins them once, and a fragment's write encodes each octet beyond the production as
  `pointer.fragment()` does.
- **A text of ASCII alone is not looked at for a lone surrogate**: `str.isascii` is answered at
  once. A text beyond ASCII is searched for one, by ltr8-unicode-units, within the length limit and
  with no copy.
- **A token of a million digits** is judged in 0.4 ms and holds no memory: no `int` is made of more
  than sixteen digits, so the digit limit of `sys.set_int_max_str_digits` is never met, and
  Python 3.14 and 3.15 keep no block of memory for an `int` that is small.

## Rules a newcomer meets

- **A text is a `str` or its octets.** In a `str` an index counts code points from the start of the
  text, and in octets it counts octets. Octets are read in place: a `memoryview` is taken of them,
  nothing outside the range is copied, the range is decoded once its length is judged, and the view
  is let go before the read answers, so a `bytearray` may be resized after it. A `memoryview` of
  items wider than a byte, or not of one run, is a `TypeError`. A `memoryview` already released
  raises the host's own `ValueError`, from a read, a quiet read and a check alike: it is the
  caller's fault, as a wrong type is, and no refusal. A text that holds a lone surrogate
  is refused, for `ENCODING`, and so are octets that are no UTF-8. `JsonPointer("abc")` is a
  `TypeError`, since a `str` is an iterable of `str`: read a text with a format.
- **A write answers a `str`**, and writes no octets: `.encode()` makes them. A write of a value of
  the wrong type is a `TypeError`, and not a refusal.
- **The reasons are five**: `CHARACTER`, `PERCENT`, `ENCODING`, `START` and `ESCAPE`. A constraint
  is `MIN_LENGTH` or `MAX_LENGTH`. The reason, the index and the constraint are the same in every
  port, and a message is this port's own. A minor version may add a reason or a constraint; a
  caller that matches every one keeps a default arm.
- **A text is judged in layers**, and the refusal given is the first in the text of the lowest
  layer that refuses: the grammar of a fragment (`CHARACTER`, `PERCENT`), then the encoding
  (`ENCODING`), then the pointer (`START`, then `ESCAPE`). So `/~x` followed by a lone surrogate is
  refused for the surrogate.
- **A fragment is read without its `#`**, as what a URI parser hands back. A `#` is refused as any
  character the production does not admit is, so `#/foo` is refused at its first character. The
  characters are the letters and digits of ASCII, ``-._~!$&'()*+,;=:@/?``, and `%` with two
  hexadecimal digits of either case. Nothing beyond ASCII is one: a fragment is a URI's, not an
  IRI's. Any octet may be escaped, `%2F` is a `/` and separates tokens, and `%7E0` is the escape
  `~0`. The octets are the pointer's UTF-8, and one that is no UTF-8 is `ENCODING` at the
  character that writes its first octet, the `%` where it is escaped.
- **A fragment is written with the fewest escapes**, in UTF-8, each octet that the production
  admits as itself and every other as `%` and two upper-case digits. So the fragment written may
  differ from the one read, and reads to the same tokens.
- **`~1` is read before `~0`**, so `~01` is the token `~1`. A `~` that `0` or `1` does not follow,
  at the end of the text too, is `ESCAPE`.
- **An array index is `0` or ASCII digits not led by `0`, of any length.** `array_index` answers
  its value to 9,007,199,254,740,991 (2^53 - 1), the greatest integer that every port holds, and
  `None` beyond it, as it does for a token that is no index. `-` is no index: `is_after_last` says
  it is the element after the last.
- **A read takes a part of a larger text**, by `pos` and `endpos`, as `re.Pattern.match` does, but
  that an index too large to hold is held to the text, where `re` raises an `OverflowError`. The
  whole part has to be a pointer, and an index counts from the start of the text:

  ```python
  document = "pointer=/a/b~"
  STANDARD.read(document, 8, 12).tokens  # ('a', 'b')
  STANDARD.try_read(document, 8)  # None
  FRAGMENT.try_read(document, 8)  # None
  ```

- **A subclass is read as the value it holds.** None of the methods of a subclass of `str`, of
  `bytes` or of `bytearray` is run by a read, a write or a check, of a text, a token or the form:
  octets are taken through the buffer of the built-in type, from Python 3.12 too, where a class
  may give one of its own, and the value holds a plain `str`. The one exception is the host's: from
  Python 3.12 it calls a subclass's own `__release_buffer__` when the read lets the octets go, and
  where that method raises, Python prints "Exception ignored" and the read answers as it would.
- **A pointer is no collection.** It has no `len`, and the empty pointer is true. Count with
  `len(pointer.tokens)`.
- **An option is unset where it is `None`, and a 0 is a number.** A `bool` is no number, and neither
  is a `float` that equals one: both are a `TypeError`. A format holds plain `int`s of its own, and
  not the caller's objects.
- **A value function is the caller's to type.** `read_value` answers what the function last
  answered, and a function that answers `None` at the last token is a `TypeError`, so that `None`
  from `try_read_value` is a refusal alone.
- **The message of a refusal, `str(error)`, can be logged whatever the text.** It holds numbers and
  no character of the text. A `JsonPointerSyntaxError` has no attribute that holds the text, and
  is raised with no `__cause__` and no `__context__`, but its traceback does hold the text, as any
  exception's does: a caller who keeps errors drops that with `error.with_traceback(None)`.
- **An argument of the wrong type is a `TypeError`**, also from a read whose name begins `try_`.
- **A token that holds a lone surrogate is refused when a pointer is made of it**, with a plain
  `ValueError`, since no UTF-8 writes it. No text is read, so there is no reason and no index. The
  message names the token's place, as `the token 2 holds a lone surrogate...`, and from `child` it
  says only `the token`. A format's `write_value` of such tokens refuses them as unwritable, a
  `JsonPointerTextError` whose `reason` is `'LONE_SURROGATE'`, before it judges their length.

## Why the standard library's answers differ

Python has no type for a JSON Pointer, and nothing in the standard library reads one. Each of its
nearest answers reads more than RFC 6901 does, so none is a way to ask whether a text is of the
form. This library reads the grammar of the RFCs and nothing else:

| Host                                          | Reads, and this library refuses                                      |
| --------------------------------------------- | -------------------------------------------------------------------- |
| `urllib.parse.unquote(fragment)`              | `%zz` and a `%` with no digits as themselves, any character, and an octet that is no UTF-8 as U+FFFD |
| `urllib.parse.urlsplit(url).fragment`         | any character, `[` and a space among them; it is a `str` of the URL's, not a judged fragment |
| `urllib.parse.quote(text, safe=...)`          | nothing wrongly: it writes a fragment as this library does, and the tests hold the two to each other over every code point |
| `text.split("/")` and `replace`               | any text: `a` is no pointer, and `/~2` has the token `~2`            |
| `re` with `$`                                 | a line feed after the last character: `/a\n` matches `^/a$`; use `\Z` or `fullmatch` |
| `str.isdigit`, `str.isdecimal`, `\d`, `int`   | the digits of every script (`1١`), a sign, a space, an underscore, and `007` as `7`; no one is an array index |

`tests/test_host.py` runs each row on each Python that CI uses.

## Building

```
python -m pip install --group dev    # pip 25.1 or later
ruff check
ruff format --check
mypy
scripts/fetch-suite.sh               # fetches the project's conformance suite into .suite/
pytest
python -m build
twine check --strict dist/*
scripts/smoke.sh                     # installs the wheel into a fresh environment and imports it
python scripts/measure.py            # the figures of What a read costs
```

The tests include the conformance suite, and fail where it is not fetched. They also run the
examples of this page, and read texts of tens of millions of characters to show that a text over a
limit is refused without a look at it. No test alone needs more than 0.25 GB.

## Issues and contributions

This library is the Python port of the ltr8-jsonpointer project, whose hub is
[ltr8-io/ltr8-jsonpointer](https://github.com/ltr8-io/ltr8-jsonpointer). Every port at the same
`MAJOR.MINOR` has the same surface and gives the same answers; the patch is each port's own. The
project's documentation is published at https://ltr8.io.

A problem with this library is reported at the hub's
[issues](https://github.com/ltr8-io/ltr8-jsonpointer/issues). Pull requests are not accepted here:
the ports must stay in conformance, so a change is made by the project across every port at once,
from an issue at the hub, which a pull request to one port cannot do. The hub's
[CONTRIBUTING.md](https://github.com/ltr8-io/ltr8-jsonpointer/blob/main/CONTRIBUTING.md) gives the
policy in full.

## Origin

This port was written from the hub's documents, its conformance suite, RFC 6901, RFC 3986 and RFC
8259, and from no other port's code. The errata of RFC 6901 that the RFC Editor lists, 5745 and
8314, are of how section 5 writes its JSON strings and change no answer. Like every port of the
project, it knows nothing of TSON and is useful without it.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](https://github.com/ltr8-io/ltr8-jsonpointer-python/blob/main/LICENSE).
