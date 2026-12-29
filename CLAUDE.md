# ltr8-jsonpointer — RFC 6901 JSON Pointer

A Python library, `ltr8.jsonpointer`. It depends on one library, ltr8-unicode-units, and on nothing
outside the ltr8 family. Every module but `__init__.py` is
private:

| File | What it holds |
|---|---|
| `_read.py` | The read, which answers a fault and raises none: the range that `pos` and `endpos` give, the view of octets, the judgement of the length in code points, the layers of what is judged, of a `str` and of octets, and the octets of a fragment |
| `_format.py` | `JsonPointerFormat`: its options, its reads and writes, the protocols of a refusal, and the library's refusals and their messages |
| `_tokens.py` | `is_array_index`, `array_index` and `is_after_last`, over the token as text |
| `_pointer.py` | `JsonPointer`, with the writer of a pointer and of a fragment |
| `_errors.py` | The refusals and the types of their values |

**The value is the library's own `JsonPointer`, which holds one plain `str`: the pointer's text.**
Python has no type for a pointer. Its tokens are made from the text when asked, and are never held.
A text is a `str` or its UTF-8 as octets. The port reads the grammar itself, since the host's
nearest readers read more than RFC 6901 does (`tests/test_host.py` runs each). The host is used for
what it does exactly: ltr8-unicode-units judges an octet sequence as UTF-8 and finds a text's
first lone surrogate, `binascii.a2b_qp` turns the
escapes of a fragment into octets, and the tests hold each to Table 3-7 of the Unicode Standard and
to `urllib.parse`.

`README.md` is the account a consumer reads. Outstanding work is the hub's issues, and this
repository keeps no list of its own.

This repository is the Python port of the ltr8-jsonpointer project, one library in several
languages, managed from its hub, `../ltr8-jsonpointer`
([ltr8-io/ltr8-jsonpointer](https://github.com/ltr8-io/ltr8-jsonpointer)), whose `CLAUDE.md`
describes the flow across repositories. The hub holds what every port shares:

- the issues, for every port: this repository takes none;
- `conformance/cases/`, the conformance suite, whose `README.md` is the contract of what every port
  answers. The tests here read it at the hub commit `SUITE_PIN` names;
- `docs/surface.md`, each public name in each language;
- `docs/differences.md`, the differences between ports that are deliberate, and the capabilities a
  port lacks. This port lacks none, and no case is skipped;
- `docs/releasing.md`, the rules every release keeps.

Three of the project's rules bear on every change here:

- **No port is the reference.** RFC 6901 is, and the hub's contract. What another port answers
  settles nothing.
- **A change starts from an issue at the hub**, which a commit and a pull request name as
  `Refs ltr8-io/ltr8-jsonpointer#N` and never close. Issues are off in this repository, and third
  parties cannot open pull requests here (`CONTRIBUTING.md`).
- **The ports agree on `MAJOR.MINOR`, and the patch is this port's own.** A minor or major
  version is released in every port together, on the owner's word, and this port with nothing to
  change still releases the number. A patch is this port's alone: a fix to a defect against the
  suite, to the cost or to the build, or packaging Python alone needs. It changes no surface and
  no answer the suite asks for, and moves no other port's number. A prerelease is this port's own
  and claims no alignment.

## Provenance

Written from the hub's documents, its conformance suite, RFC 6901, RFC 3986 and RFC 8259, and from
no other port's code. The RFC Editor's errata of RFC 6901 were read: they are of how section 5
spells its JSON strings, and change no answer. The tests that are not the suite's are this port's
own, and so is the second reading that `tests/reference.py` is, which `tests/test_differential.py`
holds the library to.

## Build

**This list is the CI job, in order** (`.github/workflows/ci.yml`).

```bash
python -m pip install --upgrade pip  # a dependency group needs pip 25.1 or later
python -m pip install --group dev
ruff check
ruff format --check
mypy                                 # --strict, over src and tests
scripts/fetch-suite.sh               # the conformance suite, into .suite/, at SUITE_PIN
pytest
python -m build
twine check --strict dist/*
scripts/smoke.sh                     # installs the wheel into a fresh environment, imports it
```

CI runs the job on Python 3.11.0, the oldest `pyproject.toml` admits, on `ubuntu-24.04`, since
`actions/setup-python` has no 3.11 before 3.11.15 for `ubuntu-26.04`, and on the newest released
line, 3.15, on `ubuntu-26.04`. The job is named `Python 3.11`, as `main`'s protection asks. CPython
3.11.0 to 3.11.4 has a fault in `re` that a pattern may meet. The tests make texts of 20 million
characters. No test alone needs more than 0.25 GB, measured, and a run of all of them together about
0.3 GB.

- The tests run against `src/`, with nothing installed. `scripts/smoke.sh` takes the one wheel in
  `dist/`, so `dist/` holds only what the build just left there.
- `scripts/fetch-suite.sh` takes the hub's `conformance/`, its cases and the tools that plant
  wrong answers in a copy of them, from the sibling checkout `../ltr8-jsonpointer` where that
  holds the commit, and otherwise from GitHub, with no token. A suite that is not fetched, or
  is of another commit, fails the tests and is never skipped.
- `LTR8_HUB_JSONPOINTER` names another directory of the hub's suite to read the cases of. A git
  checkout of the hub is held by its own commit: its `HEAD` must be `SUITE_PIN`, nothing under its
  `conformance/` may differ from that commit, each file compared with the commit's blob so that no
  index flag or ignore hides a change, and a `PIN` in it is not read. Any other directory is held by
  its `PIN`, as `.suite/` is. To try a change to the suite before the pin moves, commit it in a
  clone of the hub, set `SUITE_PIN` to that commit in the working tree alone, uncommitted, and name
  the clone. With it, the hub's `ltr8cases.py plant` shows that the reader finds a fault: give
  `--out` a directory `conformance/cases` within one that holds a `PIN` of the pin, and name that
  directory.
- `python scripts/measure.py` prints the time and the memory of a read, of a str and of octets, of
  a write, and of the dearest refusal at the greatest lengths, which the README's What a read
  costs states. No test holds a clock.

## Shipping a change

Every change reaches `main` through a pull request, prose included.

1. The change serves an issue at the hub, unless it is of prose alone. It is made on a branch from
   an up-to-date `main`.
2. A fix starts from its test, seen to fail without it.
3. The whole of Build passes on Python 3.11 and on 3.15, each in an environment of its own.
4. `README.md` and the Invariants below are true of the branch, and `CHANGELOG.md` has what a user
   sees, under `## Unreleased`.
5. Each commit and the pull request name the issue as `Refs ltr8-io/ltr8-jsonpointer#N`, never with
   a closing keyword.
6. A CI result is believed only once its run is matched to the head commit by its SHA
   (`gh run list --commit <sha>`).
7. A pull request of code is read by someone who did not write it. The manager merges it, with a
   merge commit, and deletes its branch.

## Releasing

A version published on PyPI is permanent, and no version is set anywhere until the owner has
agreed it. `pyproject.toml` holds the next development version, `1.0.1.dev0`, and no
`Private :: Do Not Upload` classifier. It names the author the owner chose, David Ryan, by the
owner's GitHub no-reply address.

1. Before the first tag, the owner makes the environment `pypi` in this repository, with themselves
   as required reviewer and the tags `v*` alone admitted, and a pending trusted publisher on PyPI:
   owner `ltr8-io`, repository `ltr8-jsonpointer-python`, workflow `release.yml`, environment
   `pypi`. Without the environment the workflow would wait for nobody.
2. A pull request sets `version`, in PEP 440's spelling, gives the changelog's section its version
   and day. It is merged, and CI is green for its merge commit on `main`, matched by SHA. On the
   owner's word that commit is tagged `v<version>`.
3. The tag runs `.github/workflows/release.yml`. It refuses a tag that is not the version or is not
   on `main`, runs the CI job on Python 3.11, keeps the sdist and the wheel as the run's `dist`
   artifact, and waits at the environment. The owner looks at what was built and approves the
   deployment, which publishes; nothing else does. Rejecting it publishes nothing, and the version
   stays free.
4. A pull request sets `version` to the next development version.

## Conventions

- Python 3.11, and one runtime dependency, `ltr8-unicode-units>=1.0,<2`. The `dev` dependency group
  holds the dev tools, each pinned exactly, and ltr8-unicode-units at 1.0.0, the floor of the range.
- `ltr8` is a namespace package, with no `src/ltr8/__init__.py`.
- **A comment says why, never what.** Present tense, current contract. The public surface is the one
  place a docstring says what.
- A behaviour is pinned by a test that asserts results exactly. A message is compared whole.
- No control character, bidirectional control or lone surrogate in source or tests, nor a character
  beyond ASCII: an escape, written `\U000000e9` and not `é`. A lone surrogate is `chr(0xD800)`.
- An internal contradiction is an explicit `raise AssertionError(...)`, never an `assert` statement
  in `src/`, which `python -O` strips.
- A refusal is raised where it is made, by `raise _syntax(...)`, and never held by a name of the
  frame that raises it: the error, its traceback and the frame would be a cycle that waits for the
  collector.
- 100 columns, prose and code, tables and URLs excepted. `ruff format` wraps no comment.
- **No test reads a clock.** A rule that a read looks no further is held by what it looks at, or by
  the memory it holds.

## Invariants

Each is easy to break silently; the test that holds it is named, and was seen to fail with the rule
broken.

- **Every case of the suite is asked, and passes**: 4,031 at the pin, of version 3 of the case
  format, every one run and none skipped: the 522 of `octets`, the 136 of `lone_surrogates`, 30 of
  them of `LONE_SURROGATE`, the 108 of `write_options`, the 85 of `write_reasons`, and the 148 of
  `count`. The suite's reader is `tests/hub/`, the same bytes in every Python port, and
  `tests/hub_adapter.py` is this port's adapter of it, the one file that names the library. The
  count of each file and each capability is asserted, and the capabilities, the README's tables,
  its own sections and the spellings out of bounds are held to the adapter's listing both ways
  (`test_hub_suite.py::test_the_suite_passes`). Each case is asked of every read of the format the
  case's options make, of the standard format where they set none, and of the format made with the
  reader's caller refusals, in each form of a text and of octets, of every write and every check, and each figure of the run is the
  adapter's exactly, and held to a count of the case files
  (`::test_the_figures_are_counted_from_the_cases`). Of each accepted case the adapter asks the
  pointer made of its tokens, its parent and the parent's child, and of a fragment the pointer read
  against the pointer made, as the hub's README asks of every accepted case; and of each case of
  `array-index` the three functions of a token. A case is never changed to fit the port. A refusal
  is compared exactly, its kind, its reason or constraint, its index, its count and its bound, of a
  read and of a write, and holds nothing of the caller's text, its surroundings in a range, or its
  octets; the whole text is named as a part a refusal must not hold, so that a text of one or two
  code points is held too, where moving its letters and digits gives the same refusal.
- **The run's notes list first, under `NOT HELD:`, what the adapter claims and no reader can
  hold**: the sections stated as asking a port nothing; the values `write` declines, 15 of each
  form, whose token holds a lone surrogate, which no `JsonPointer` holds, so `write_value` alone is
  asked of them; and the parts of the input named, with the reads in which they cannot be moved
  and held.
- **A suite that is not fetched, or is of another commit, fails** and never skips
  (`::test_a_checkout_at_another_commit_or_none_is_a_fault` and
  `::test_the_environment_names_a_checkout_held_to_the_pin`). Each plant the hub's tool makes, and
  each table of the README planted, fails the reader alone by the hold it names
  (`::test_each_plant_of_the_hub_fails_by_its_hold`,
  `::test_each_table_of_the_readme_is_held_both_ways`). So does an answer planted in the library:
  each entry point answered wrong, or left out, fails the first case that asks it
  (`::test_each_entry_planted_wrong_fails`, `::test_each_entry_left_out_fails`).
- **The suite's reader passes over nothing it does not know**: `tests/hub/test_reader.py` runs it
  over a made-up library and hub (`tests/hub/made_up.py`), each of whose plants fails by the hold
  that catches it. The reader knows nothing of JSON Pointers, so that another port can take it.
- **A possessive group does not go back on CPython 3.11.0 to 3.11.4**: a fault of those versions has
  `(?:[a/]++|%[0-9A-F]{2})*+` read `%//` to its end. The pattern of a fragment writes the two
  digits out, and is held to a plain one over short texts on each Python
  (`test_host.py::test_the_possessive_pattern_of_a_fragment_stops_where_a_plain_one_does`). CI runs
  3.11.0.
- **A refusal of a fragment holds nothing of the text in its `__context__`**, for every reason
  (`test_refusals.py::test_a_refusal_of_every_reason_has_no_context_that_holds_the_text`).
- **No test is skipped**: a skip would pass where the suite is not fetched (`tests/conftest.py`,
  `tests/hub/test_reader.py::test_no_test_is_skipped`).
- **The library agrees with a second reading** that shares no code with it, hand-coded from the
  contract and Table 3-7 of the Unicode Standard, over every short text of a small alphabet, over
  random texts, with options and with a range (`test_differential.py`). The index of a fault in a
  long fragment of escapes is held as well
  (`::test_a_fault_in_a_long_fragment_of_escapes_is_found_where_the_second_reading_finds_it`).
- **The length is the code points of the text as written, judged before any character is
  read**, the least first (`test_limits.py::test_the_length_is_judged_before_any_character_is_read`,
  `::test_a_text_that_breaks_both_options_is_refused_for_the_least`,
  `test_options.py::test_a_text_is_counted_in_its_code_points`). A lone surrogate counts 1, however
  many octets a character takes, and a fragment's `%C3%A9` counts 6.
- **The defaults and the upper bounds are 1,024 and 8,192 for a pointer, 8,192 and 65,536 for a
  fragment**, each read and refused one code point beyond
  (`test_limits.py::test_the_default_admits_1024_code_points_of_a_pointer_and_refuses_one_more`,
  `::test_the_default_admits_8192_code_points_of_a_fragment_and_refuses_one_more`,
  `::test_the_upper_bound_of_a_pointer_is_8192_code_points_and_no_more`,
  `::test_the_upper_bound_of_a_fragment_is_65536_code_points_and_no_more`). Options that admit
  nothing make no format, each rule once, with its message (`test_options.py::
  test_options_that_admit_nothing_make_no_format_each_rule_once_with_its_message`).
- **A text over the limit is refused without a look at it or a copy of it**, whatever its size
  (`test_limits.py::test_a_text_over_the_limit_is_refused_without_a_look_at_it_or_a_copy`), and a
  text within the limit that is beyond ASCII is counted and copied nowhere
  (`::test_a_text_within_the_limit_beyond_ascii_is_counted_and_copied_nowhere`). Octets are counted
  in code points too, each ill-formed part of UTF-8 as one
  (`test_options.py::test_a_text_is_counted_in_its_code_points`).
- **A read of the greatest fragment holds 1.6 KB, and no more than ten times its octets for any
  text**: a pattern with no possessive group holds 4.3 MB
  (`test_limits.py::test_the_greatest_fragment_holds_a_small_multiple_of_its_octets`).
  A fault at the end of such a fragment is found where it stands, the index being found by halving
  the escapes before it
  (`test_reads.py::test_a_fault_last_in_a_long_fragment_is_found_where_it_stands`).
- **The reasons and indexes are the contract's**, an index in code points, with a character beyond
  U+FFFF before it
  (`test_reads.py::test_a_pointer_is_refused_for_the_reason_and_the_index_the_contract_gives` and
  `::test_a_fragment_is_refused_for_the_reason_and_the_index_the_contract_gives`). The layers are
  judged in the contract's order (`::test_the_layers_are_judged_in_the_order_of_the_contract`). The
  index of an encoding fault in a fragment is the character that writes the octet.
- **A token that holds a lone surrogate is refused when a pointer is made, with a plain
  `ValueError`** and no `JsonPointerSyntaxError`, so that `index` is an `int` always. The message
  names the token's place, and from `child` says only "the token"
  (`test_reads.py::test_a_token_with_a_lone_surrogate_is_a_value_error_that_names_its_place`).
- **A fragment is written with the fewest escapes, in upper case, and read back**
  (`test_reads.py::test_reads_and_writes_a_fragment`,
  `::test_every_code_point_is_written_in_a_fragment_and_read_back`,
  `test_host.py::test_the_fragment_written_is_what_quote_writes_for_every_character`).
- **The host's decoder is held to Table 3-7 of the Unicode Standard**, on each Python
  (`test_host.py::test_the_hosts_decoder_agrees_with_table_3_7_over_every_pair_of_octets`, and the
  tests for sequences of three and four octets and for every character). The octets of a fragment
  are those that `urllib.parse.unquote_to_bytes` gives
  (`::test_the_octets_of_a_fragment_are_those_that_unquote_to_bytes_gives`).
- **The host's lax readers are not used**: `unquote`, `urlsplit`, `re`'s `$`, `str.isdigit` and
  `int` read what the grammar does not admit
  (`test_host.py::test_unquote_and_urlsplit_read_what_a_fragment_does_not_admit`,
  `::test_a_pattern_of_re_reads_a_line_end_after_a_token_that_the_grammar_does_not`,
  `::test_the_hosts_ascii_methods_are_for_one_character_set`,
  `test_tokens.py::test_what_is_no_array_index_and_the_host_reads_as_one`).
- **An array index is `0` or ASCII digits not led by `0`, its value only to 2^53 - 1**, and `-` is
  the element after the last
  (`test_tokens.py::test_the_array_indexes_and_their_values`,
  `::test_is_after_last_is_exactly_one_hyphen`). No `int` is made of more than sixteen digits, so a
  token of a million digits is judged in no time, and holds no memory
  (`::test_a_token_of_a_million_digits_is_judged_and_never_made_an_int`,
  `::test_a_long_run_of_digits_holds_no_memory_though_an_int_of_it_would`).
- **A text is a `str` or octets**, a `bytes`, a `bytearray` or a `memoryview` of bytes, and anything
  else is a `TypeError`, also from a read whose name begins `try_`
  (`test_reads.py::test_a_text_is_a_str_or_octets`). Octets are read in place and let go before the
  read answers, a refused one too, so that a `bytearray` may be resized after it
  (`test_format.py::test_octets_are_read_in_place_and_a_bytearray_is_let_go`). A released
  `memoryview` raises the host's `ValueError`, from every read
  (`test_reads.py::test_a_released_memoryview_raises_the_hosts_value_error`). The text is
  positional only, an index is an integer
  (`::test_the_text_is_positional_only_and_an_index_is_an_integer`). A `str` as the list of tokens
  is a `TypeError` (`::test_a_str_is_no_list_of_tokens` and
  `test_pointer.py::test_a_pointer_cannot_be_made_of_the_text_that_it_reads`).
- **A `str` subclass is read as the `str` it is**: its own methods are not run and the value holds a
  plain `str` (`test_reads.py::test_a_str_subclass_is_read_as_the_str_it_is`,
  `::test_the_refusal_of_a_str_subclass_shows_nothing_of_its_own`,
  `::test_the_value_holds_a_plain_str_and_the_text_itself_where_it_is_one`,
  `test_tokens.py::test_a_str_subclass_is_read_as_the_str_it_is`). No method of a subclass of
  `str`, `bytes` or `bytearray` is called by a read, a write or a check, of a text or of a token:
  each is told apart by its type and not by `isinstance`, and octets are taken through the buffer
  of `bytes` or `bytearray` itself, since from Python 3.12 a class may give `memoryview` a buffer
  of its own; a subclass's `__release_buffer__` is the one method the host calls
  (`test_subclasses.py`). The form is made a plain `str` by `str.__str__` before it is judged, so
  that no `__eq__` or `__hash__` of a subclass is called
  (`test_subclasses.py::test_the_form_is_judged_as_the_plain_str_it_holds`). Tokens, a figure and
  a token whose `__class__` poses as a `str` or a `bool` are judged by their type
  (`::test_tokens_that_pose_as_a_str_are_written_as_the_tokens_they_are`,
  `::test_a_figure_that_poses_as_a_bool_is_the_int_it_is`,
  `::test_a_token_that_poses_as_a_str_is_refused_with_the_librarys_message`), and an object that
  poses as a format or a pointer is equal to neither, on either side, and raises nothing
  (`::test_an_object_that_poses_as_a_format_or_a_pointer_equals_neither`).
- **A refused read of octets makes a few calls a block, and none a character or an ill-formed
  part** (`test_cost.py`), in each form.
- **`pos` and `endpos` are held to the text as `re` holds them**, and what stands around a part
  changes no answer and is not copied (`test_ranges.py`, in each of its tests). The length of a part
  is its own (`::test_the_length_of_a_part_is_its_own`).
- **An option is a whole number, and a `bool` is none**, made a plain `int` before it is compared
  (`test_options.py::test_an_option_is_made_a_plain_int_before_it_is_compared`)
  (`test_options.py::test_an_option_that_is_no_whole_number_is_a_type_error`). A format holds plain
  `int`s, answers the option in force, is equal to another of the same options and refusals,
  hashes alike, pickles whole and is immutable
  (`::test_a_format_holds_plain_ints_and_not_the_callers_objects`,
  `::test_an_accessor_answers_the_option_in_force`,
  `::test_two_formats_of_the_same_options_are_equal_hash_alike_and_copy_whole`,
  `::test_a_format_is_immutable`). Every option is by keyword
  (`::test_every_option_is_by_keyword`), and a refusal that lacks a method makes no format
  (`::test_a_refusal_lacking_a_method_makes_no_format`).
- **A refusal of the caller's is handed the very text, its range, the format and why**, a write's
  `length` no text and its `unwritable` nothing of the tokens
  (`test_format.py::test_a_read_refusal_is_handed_the_very_text_the_range_the_format_and_why`,
  `::test_a_write_refusal_is_handed_text_and_never_the_value`). A quiet read and a check raise no
  exception in the library's frames and call no refusal
  (`::test_a_quiet_read_and_the_check_call_no_refusal_and_make_no_exception`). The library's
  refusals hold nothing of what they are handed
  (`::test_the_librarys_refusals_hold_nothing_of_what_they_are_handed`).
- **What a format writes it reads back, and what it reads it writes**, but where a fragment's fewest
  escapes are shorter than a `min_length` the text read was within
  (`test_format.py::test_a_refused_write_answers_nothing_and_a_written_text_reads_back`,
  `::test_what_a_format_reads_it_writes_but_where_a_bound_judges_the_spelling`). A write is held to
  the format's bounds; `str(pointer)` and `pointer.fragment()` are not
  (`test_pointer.py::test_writing_and_making_are_not_limited`).
- **A write of tokens under options answers as the hub's suite at version 3 states**, held here
  without the suite as well as by it: refused for a length with the count of the text it would
  write, in each form, and for a lone surrogate before any length, under each bound
  (`test_format.py::test_a_write_of_tokens_under_options_answers_as_version_3_of_the_suite_states`,
  each row a case of the hub's `main` by its id).
- **A caller binds each type to one read and one write by their type hints alone**
  (`test_format.py::test_a_caller_binds_each_type_by_shape`).
- **The message of a refusal quotes nothing of the text**, is exactly the one stated, and is the
  same where `sys.set_int_max_str_digits` is low
  (`test_refusals.py::test_the_message_of_a_character_quotes_nothing_of_it`,
  `::test_the_messages_of_each_kind_of_refusal_are_these`,
  `::test_the_message_of_a_constraint_is_as_stated_and_quotes_no_text`,
  `::test_says_the_same_where_the_digits_of_an_int_are_limited`). No attribute of a refusal holds
  the text (`::test_keeps_nothing_of_the_text`), and a refusal pickles and copies whole
  (`::test_pickles_and_copies_whole`). An exception that does not pickle breaks the pool of the
  process that raises it. The error types are those the surface names (`::test_the_error_types`).
- **A refusal leaves no cycle for the collector**
  (`test_refusals.py::test_a_refusal_leaves_no_cycle_for_the_collector`).
- **A pointer is immutable, hashable, equal by its tokens, true when empty, and has no length**
  (`test_pointer.py::test_a_pointer_is_immutable`,
  `::test_two_pointers_of_as_many_octets_are_not_equal`,
  `::test_two_pointers_are_equal_where_their_tokens_are`,
  `::test_the_empty_pointer_is_true_and_has_no_length`). Writing and making are not limited
  (`::test_writing_and_making_are_not_limited`). The pickle is of its tokens
  (`::test_repr_pickle_and_copy`).
- **Every type hint of a public class and function resolves**
  (`test_surface.py::test_every_type_hint_resolves`). Every public class, the protocols nested in
  `JsonPointerFormat` among them, names the package as its module and is found by it and its
  qualified name, so that it pickles by reference and the signature names no private module
  (`::test_every_public_class_names_the_package_and_is_found_by_its_name`). No module has
  `from __future__ import annotations` (`::test_no_module_postpones_its_annotations`).
- **The wheel holds nothing outside `ltr8/jsonpointer/`** (`scripts/smoke.sh`), and `ltr8` is a
  namespace package (`test_surface.py::test_is_published_in_a_namespace_package`).
- **The public surface is exactly what `test_surface.py` lists.** The least is public: a name can be
  added after 1.0.0 and not removed (`test_surface.py::test_publishes_these_names` and
  `::test_publishes_these_members`).
- **The README's examples answer as they are written, and its figures of the limits and of the suite
  are held** (`test_readme.py`).

## Its design in Python

These are this port's own choices, in Python's idiom. The shape every Python port of the format
rework keeps is the same; this is the part of it this library has.

- The value is `JsonPointer`, of the one text. Its `tokens` are a new tuple on each call.
- A format is made by its constructor in one call, each option by keyword, and is immutable: the
  constructor is the builder. `STANDARD` and `FRAGMENT` are class attributes, equal to
  `JsonPointerFormat()` and `JsonPointerFormat(form="fragment")`. An accessor answers the option in
  force, the default included, so a format given the default equals one given nothing.
- There are no overloads. One read takes a `str` or octets, and `pos` and `endpos` as `re` does. In
  a `str` an index counts code points, and in octets octets. Octets are taken as one `memoryview`
  of bytes, through the buffer of the built-in type they are, released before the read answers, and
  the range is decoded once its length is judged.
  The length of either is its code points, a lone surrogate one, and an ill-formed part of UTF-8
  one.
- A write answers a `str`, and writes no octets. A sink, a list of parts or an `io.StringIO`, would
  cost the caller a join that the `str` already is.
- `read_value` folds the tokens from a start, as `functools.reduce` does, so a value of the
  caller's is made with no list between. A fold whose last value is `None` is a `TypeError`, so
  that `None` from `try_read_value` is a refusal alone.
- A refusal of the caller's is any object with the methods the protocols name, checked when the
  format is made, called by position, and answering the exception that is raised. The library's
  are `DEFAULT_READ_REFUSAL` and `DEFAULT_WRITE_REFUSAL`, which ignore the text they are handed.
- The read answers a fault, a small tuple, and raises nothing, so that a quiet read and a check
  raise no exception, call no refusal and make no message. A refusal is raised outside any
  `except`, so that its `__context__` is `None`.
- The reasons and constraints are strings, `Reason` and `Constraint`, the suite's, and a constraint
  is its option's name in upper case. `TextReason` is a write's of tokens no form spells.
- A token to write that holds a lone surrogate is a plain `ValueError` from `JsonPointer(...)` and
  `child`, and a `JsonPointerTextError` from a format's `write_value`. A refusal of the options is
  a `ValueError`, the `TypeError` where an option is of a wrong type. A refusal for the length is a
  `JsonPointerConstraintError`, with its count of code points and no index.
- The octets of a fragment are made by `binascii.a2b_qp`, which reads `=` and two digits in C. The
  grammar has been judged first, so that no line end or space reaches it, and a `=` that the
  fragment holds is escaped.
- The index of an encoding fault in a fragment is found by halving the number of escapes before
  it, each step a `str.count` in C.
