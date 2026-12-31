"""
The reader of a hub's stated cases, version 3 of the case format, for a Python port.

This file is one file in every Python port of the ltr8 family, the same bytes in each, kept in
ltr8-io/ltr8-datetime-python, ``tests/hub/``, and copied from there (``tests/hub/__init__.py``).
It holds nothing of any one library. The contract is the section between the ``common`` markers of
the hub's ``conformance/cases/README.md``. The reader finds the hub, reads its README and every file
of its suite, holds each file and each case to the contract (a breach is a fault of the suite,
never a failed case), and judges each well-formed case through the entry points an ``Adapter``
names. Everything the README states outside the contract that a reader needs is read from it: the
version, the families and their counts, the limits and their bounds, the defaults and ceilings of
``max_length``, the writer's reasons and options, the bounds of a run of digits and of a text's
exact value, the constraints no write breaks and the capabilities. The adapter's listing of each
format is held to the README's tables both ways (``readme_faults``), inside ``open_hub``, which
every test of a suite goes through.

What it holds, each with the test of ``test_reader.py`` that fails where the hold is turned off.
Each plant of ``made_up.py`` is asserted by the hold that catches it, by name, and a plant caught
by another hold fails (``test_each_plant_fails_by_the_hold_that_catches_it``):

1. Every comparison, tally, builder and entry-point call has a planted wrong answer that fails it
   (``test_the_planted_answers_are_each_a_fault_of_the_library``,
   ``test_each_entry_alone_wrong_fails``). The entry points asked of a case are noted by the call
   the reader makes (``call_entry``), each with the format it is asked of, held to the set the
   case's shape requires (``required``) both ways
   (``test_an_entry_left_out_is_a_fault_of_the_reader``), and summed over the suite to the
   adapter's exact figures, which the made-up suite
   states by hand and a count of its cases that shares no code with the reader confirms
   (``test_the_figures_of_the_made_up_suite_are_counted_by_hand``). A run of some cases alone
   holds no figure, no name of the package, no section's count and no difference.
2. The README is read, not restated: its tables are read as the hub's ``ltr8cases.py`` reads them,
   and the adapter's listing is held to each both ways, the writer's reasons and options, the
   limits, the bounds of a run of digits and of exact value and the constraints no write breaks
   among them (``test_each_plant_of_the_readme_is_a_fault_of_its_hold``,
   ``test_the_listing_is_held_to_the_readme_both_ways``). Each section outside the contract that
   the reader does not read by its heading is stated by the adapter, with the questions it asks of
   it and their times, or why it asks none (``test_each_section_of_the_readme_is_read_or_stated``).
   A README that is no UTF-8, and a file nested past what the reader reads, are faults naming the
   file (``test_a_readme_that_is_no_utf8_and_a_file_nested_past_reading_are_faults``). The pin is
   a file ``PIN`` the fetch writes beside the hub's ``conformance/``, held to the adapter's ``pin``
   (``test_a_checkout_at_another_commit_or_none_is_a_fault``). A git checkout is held by its
   ``HEAD``, and each file under its ``conformance/`` by ``git hash-object`` against the commit's
   tree, so that no index flag or ignore hides a change
   (``test_a_git_checkout_is_held_by_its_own_commit``).
3. A refusal is held whole: its kind, by its class, which is one of the library's own named for
   that kind; its reason or constraint; its index, mapped from the port's unit to the case's; its
   count and bound where the contract gives them, and their absence where it does not; its
   ``__cause__`` (none, or a refusal of the library held as a refusal in turn) and its
   ``__context__`` (none) (``test_refusal_differs_holds_each_part``,
   ``test_a_library_cause_is_held_as_a_refusal_in_turn``). An answer that is an index, named by
   ``Read.indexes``, is mapped the same way, from the larger text of a range and from octets to
   code points (``test_an_answer_that_is_an_index_is_mapped_from_the_range``, the
   ``end-from-the-range`` plant). A writer's reason the adapter gives by the port's limit
   (``FormatAdapter.writer_limits``) is held to a limit of that name and figure at no index, and
   to nothing else (``test_a_writer_s_reason_given_by_the_port_s_limit_is_held_as_stated``).
4. A refusal holds nothing of the input, on a read and on a write. Every object reachable from it
   is held, to a depth of eight (``held_objects``): its message, ``repr``, ``args``,
   ``__notes__``, its cause, and every member found by reading the object and its classes short of
   the host's (fields, slots, properties, constants, and methods of no argument, called); into
   each sequence (a ``list``, a ``tuple``, a ``deque``, an ``array``), set and mapping, its keys
   among them, dataclasses, slots and fields, the cells a function closes over, a ``partial``'s
   function and arguments, and a bound method's ``__self__``. None holds a run of three code points
   of the whole text the caller gave, its surroundings in a range among them; octets of it or a run
   of three within larger octets, as ``bytes``, a ``bytearray``, a ``memoryview`` or an ``array``
   of octets; an ordered run of integers that spells such a run, as octets or as code points (an
   ``array`` of another typecode is read as its items); or the caller's own object by identity: the
   text, the octets, the buffer a view is of, the value written and each part of it
   A string of a refusal, its message, notes, members and arguments, does not spell a run of three
   of the input's octets in hexadecimal, of either case: whole as ``hex()`` writes it, separated as
   ``hex(sep)`` does by a space, colon, point, hyphen or underscore, as ``\\x`` escapes, or within
   a ``repr`` of octets; a run of decimal digits that is a figure the refusal carries is no spelling
   (``_hex_spelt``)
   (``test_each_plant_fails_by_the_hold_that_catches_it``, a ``leak-`` plant of each container and
   form, the ``leak-hex`` plants of each spelling,
   ``test_the_walk_reaches_a_depth_of_eight_and_no_further``,
   ``test_the_source_of_a_range_of_octets_holds_its_surroundings_and_its_buffer``;
   ``test_a_write_s_refusal_holds_nothing_of_the_value``,
   ``test_a_write_s_text_is_held_where_the_adapter_cannot_spell_it``). A string of a value that
   ``value_texts`` sets aside is of the class ``aside`` states, and noted with its cases. The
   surroundings of a range are such that a leak of them cannot hide: non-empty on each side, of no
   printable ASCII, no character on both sides and none of a case; the octets ill-formed UTF-8 at
   each edge (``test_the_surroundings_of_a_range_are_held``). Where the adapter states none, the
   reader chooses them from what no case of the format holds, in its input or, unescaped, in its
   options (``test_the_surroundings_unstated_are_chosen_from_what_no_case_holds``,
   ``test_the_surroundings_unstated_shun_the_characters_of_a_case_s_options``). See the limits
   below.
5. A format made with the reader's own refusals is held to raise them, and each is held to what
   the library handed it, as the contract's shape requires: on a read the text by identity, the
   range and the format by identity; on a write the text and the format, but a length and a value
   that cannot be written, which are handed the format alone. A method handed less fails
   (``test_a_caller_refusal_handed_less_than_the_shape_fails``). A quiet read and a check call
   none (``test_each_plant_fails_by_the_hold_that_catches_it``). A second reader of a format,
   named by ``Read.reader``, is asked of every form with every hold of a read
   (``test_each_plant_fails_by_the_hold_that_catches_it``, its ``leak-second-reader`` plant).
6. A spelling out of bounds is asked as the contract amended a fifth time says: the write of the
   value read under the case's options refused for the bound ``written`` breaks; the format with
   each bound ``written`` breaks lifted (a ``max_length`` to its ceiling, any other the case sets
   left out) writes ``written``; and ``written`` is read back to the value read, held as a value
   (``test_a_spelling_out_of_bounds_and_the_read_back``, ``test_the_read_back_is_held_as_a_value``).
7. Each plant of the hub's tool fails the reader alone, by the hold its note names, each copy
   carrying the pin: an answer planted fails its case, with a fault of the README's count of each
   capability it moves, and an index planted past the end of the text is that fault of the case
   alone and is planted once more inside the text, where the case fails. So does a plant of each
   table of the README. The figures of a port's adapter are held to a count of the case files
   that asks no entry point, exactly but for ``read again, nothing read`` and the writes of a
   value read again (the names ending `` again``), which no case states, and the ``by`` names,
   held to that count with the writes again beside it (``hub_tests.py``, run by a port through its
   adapter; its judges are held in ``test_the_judge_of_a_hub_plant_holds_each_way_it_can_depart``
   and ``test_the_port_s_count_of_the_figures_is_the_made_up_suite_s``). Each test of
   ``hub_tests.py`` but the plants of the hub's tool passes over the made-up library, with its
   tables of one row, a format that takes no caller's refusal, a capability declared and a format
   with no entry named ``read``
   (``test_each_shared_test_passes_over_the_made_up_library`` and the four tests after it). The
   hub's tool runs on the interpreter ``LTR8_HUB_TOOLS_PYTHON`` names, and one that refuses the
   tests' Python fails by the variable's name
   (``test_the_hub_s_tool_runs_on_the_interpreter_the_environment_names``).
8. An allowed difference is the adapter's data, the port's answer in the case's terms: the case is
   judged with it in place of what the case states, and a listed case that the port answers as the
   hub does fails, and so does one answered otherwise than stated
   (``test_an_allowed_difference_is_held_both_ways``).
9. Octets: each read that takes them is asked of ``bytes``, a ``bytearray``, a ``memoryview``, a
   ``memoryview`` of a part of a larger buffer, a subclass of ``bytes`` whose methods lie, and a
   range of each of the first three among octets that are no UTF-8 on both sides; each form is held
   to be what it says, and a ``bytearray`` is resized after every read
   (``test_each_form_of_octets_is_asked_and_held``). An index of octets is mapped to a code point,
   and one inside a character or outside what was read is a fault
   (``test_an_index_of_octets_is_mapped_to_a_code_point_or_faulted``). A ``str`` is asked as a
   subclass whose methods lie too (``test_a_str_whose_methods_lie_is_read_as_the_str_it_is``),
   and a range of one with a lone surrogate directly before and after it
   (``test_each_form_of_octets_is_asked_and_held``, the plants ``lone-after`` and
   ``lone-before``). Each read given a value function states what it is handed (``Read.handed``),
   or it is a fault of the adapter naming the read
   (``test_a_read_given_a_value_function_states_what_it_is_handed``); the reader records each
   call itself and holds its number of arguments, none by keyword, and where the statement places
   them, the text by identity and the range asked (``test_what_a_value_function_is_handed_is_held``,
   the plants ``handed-copy``, ``handed-range`` and ``value-fn-more``). A function stated to be
   handed the value alone is handed no argument that is the text or equal to it, of three code
   points or more, but where ``Handed.value_is_text`` says the value may be a text, which is
   listed under ``NOT HELD:``.
10. A library that is no set of formats fits: a format that reads no text, answered through the
    adapter's own question (``more``), and a refusal answered as data, held to its fields and to be
    frozen, and to raise nothing (``test_each_plant_fails_by_the_hold_that_catches_it``, its
    ``why-`` and ``unnamed-`` plants).
11. A refusal for an option that is no integer carries exactly the figures the adapter makes of
    the option as the case sets it (``option_figures``), or of the case where a figure is of what
    the text or value holds (``case_figures``), on the library's refusal and in what the caller's
    refusal is handed, on reads and on every write; an option that no statement names is listed
    under ``NOT HELD:``
    (``test_the_figures_of_an_option_that_is_no_integer_are_held_as_the_adapter_states``,
    ``test_a_figure_of_what_was_found_is_held_as_the_adapter_states_it_of_the_case``).
12. Each ranged read is asked again among characters that continue its text (``continues``), and
    answers as among the plain surroundings, which are asked still
    (``test_a_range_is_also_read_among_characters_that_continue_its_text``).
13. A refusal is of the one class of its kind its format raises, where the adapter states it
    (``refusal_class``), and is held to its kind alone where not, which is listed under
    ``NOT HELD:``
    (``test_a_refusal_is_of_the_one_class_its_format_raises_where_the_adapter_states_it``). Its
    kind is the format's: a class may be one kind in one format and another in another
    (``test_a_class_is_the_kind_its_format_states``).
14. A part of the input the adapter names (``hidden_parts``) is held whatever its length: the text
    read again with it moved gives the same words where it gives the same refusal
    (``test_a_part_of_the_input_the_adapter_names_is_held_whatever_its_length``).
15. A case of a value asks ``more_value`` after its writes, tallied and held to the figures
    (``test_a_value_s_case_asks_more_value_after_its_writes``).

Each hold the contract's "A reader's own tests" lists is proved in ``test_reader.py``, by a test
whose name says it. 361 mutants of the holds were run, each alone, against ``test_reader.py``
alone, and 358 were killed. The three that survive are equivalent. One holds no ``str`` or
``bytes`` by identity, and a ``str`` or ``bytes`` of three or more is found by its words or its
octets in any case, while one shorter is not held on purpose. One gives a write by the adapter's
``writer_limits`` for a reason that is no writer's, which the README's check makes a fault in any
case. One lets ``figured`` admit a length, which a case sets only to an integer, which it admits
not. Five mutants of ``hub_tests.py`` were run also
against a port's ``tests/test_hub_suite.py``, and four survive there: three weaken an assertion of
``_held_by`` and so pass a correct reader, and one counts a difference once where the port lists
none; ``test_reader.py`` kills each. Of the holds the eight ports' copies and their assessments
added, 108 mutants were run so, each alone against ``test_reader.py``: each is killed, but two
whose lines are gone, a check that git listed the commit's tree and a pass of an empty
``conformance/``, which the comparison of the files holds alike.

What the reader does not hold, its stated limits:

- A string of the input is found in a refusal by substring alone, and only where it is of three code
  points or more, but a part the adapter names (``hidden_parts``), held by its words as hold 14
  says, and not where moving it changes the refusal or it has no digit or letter, which the run
  lists under ``NOT HELD:``; a character outside printable ASCII is found alone, and with its escape
  as ``ascii`` writes it. A shorter string is not looked for whole: a refused case whose text is of
  one or two code points may be held whole by its refusal and pass where it is ASCII; a port's
  ``CLAUDE.md`` gives how many its suite has. A window of three code points of the input with
  punctuation in it, which a refusal's strings hold, is a copy unless a refusal of a text without
  it holds it (``window_faults``), judged by a run of every case alone: of punctuation alone in
  every case, and mixed with digits or letters in a case whose read the moved text did not hold.
  The text with its letters in the other case, refused alike, is such a text (``learn_swapped``),
  so a copy the library makes in one case, of every text in either, is taken as its own. A part
  of one or two code points is held by no window, and every run says so under ``NOT HELD:``. Nor
  is a string spelt another way found: its characters reversed, or the one ASCII character at the
  fault, as a message's "unexpected 'x'". Octets are found as an object of octets, an ordered run
  of integers, or a run of three or more in hexadecimal as hold 4 spells it, and not otherwise:
  not in base64 or another encoding, not in hexadecimal by another separator or in a run of one or
  two octets, and not as decimal figures.
- A figure the reader holds a refusal to, its bound among those the case and the adapter give and
  its count where the case states it, holds nothing of the input where the refusal's ``repr``
  spells it as the integer of ``args`` it is (``figure_spans``): a whole text or a window of the
  input wholly within that spelling is held by no hold, though its digits are the input's, and
  found anywhere else, or within a figure the reader does not expect, it is held
  (``test_a_figure_the_reader_expects_is_the_library_s_own_where_it_is_carried``). A refusal whose
  ``repr`` is not the host's of its ``args`` has no such place, and nothing in it is set aside so.
- The library's own wording is told by reading or writing again: a text the refusal's words hold
  is no leak where the text and the text with its digits and letters moved are refused by the
  library alike in every string the refusal holds, its message, ``repr``, arguments, notes and
  members, on a read, a write of a text and a write of a value alike; a format of octets alone is
  read again in UTF-8 (``test_a_read_s_own_wording_is_no_string_of_the_input``,
  ``test_a_format_of_octets_alone_is_read_again_in_octets``). A text with no ASCII digit or letter,
  and a reread the host refuses, prove nothing, and the text is held
  (``test_a_text_no_move_changes_is_not_excused_as_wording``,
  ``test_a_reread_refused_by_the_host_proves_no_wording``). The wording is excused in the
  message and ``repr`` of each form, and in a string the refusal holds that is its message or one
  of the reread's. A write of a text is held to keep its message where the text is moved only
  where the format's read refuses both by the library in one message, so a write's message that
  changes with the text where the read's does too is not held
  (``test_a_write_s_message_that_follows_the_text_as_the_read_s_does_is_not_held``,
  ``test_a_write_is_not_held_by_a_read_the_host_refuses``); a write of a value is held by its
  wording alone. A refusal of a host class the adapter states
  (``host_refusals``) is held to hold nothing of the input as every refusal is, at no index.
- An unordered container (a set, a mapping's keys) is held item by item, and is not read as a run
  of integers; an iterator and a generator are not walked, since reading one changes it; a weak
  reference is not followed; and the walk stops at a depth of eight. Of a container it reads the
  first 4,096 items (``_BOUND``), and the run's notes list, under ``NOT HELD:``, each container
  held past it, by where; a ``range`` is read as its ``start``, ``stop`` and ``step``.
- A section of the README the adapter states as a string is a claim that it asks a port nothing,
  which no reader can hold: the run's notes list each under ``NOT HELD:``, first, for the port's
  assessor to read against the README.
- A write whose ``args`` answers None for a value is the adapter's claim that the write's host
  type cannot hold it, and the count of the case files takes the same claim: the run's notes give,
  under ``NOT HELD:``, the values each format's write declined, for the port's assessor to read
  against the hub's capability declarations.
- A string of the input that is the decimal text of a figure the refusal carries as data (its
  bound, its count, its index) or of a figure the README states for its limit or its length is not
  held: the message may write its bound (``test_a_refusal_s_index_is_a_figure_it_may_write``). The
  string must equal that text whole.
- A string the case's options state, found in a refusal, is not held where the refusal of the text
  altered past its index (``altered_text``) is the same and its message is too; where no text can
  be altered, it is held.
- The traceback is not read: its frames hold the caller's text as their locals, as every Python
  exception's do, and the library's documents say so. An object of the host (a module, a class,
  a builtin function) or an exception other than the cause is not walked into.
- A method of a refusal that takes an argument is not called; the line of the run names it.
- No Python port writes into a sink or into octets (the formats' shape: a write answers the ``str``
  it writes), so the contract's holds of a sink kept and of the end of a write into octets have no
  question to hold here: a write's answer is held to be a ``str`` and no subclass, and a refused
  write to answer nothing.
- A key of a value is held only where the adapter's ``value_texts`` names it.
- A rule the README states for every case, with no question of its own to ask (a length answered
  from at most four octets a code point), is held only as each case holds it; its section is
  stated as a string, under ``NOT HELD:``.
- The newest version of Unicode a hub answers for is the adapter's statement
  (``Adapter.unicode_ceiling``): the hubs state it in no one form a reader can parse. The run lists
  the statement under ``NOT HELD:`` on every host, for the assessor to read against the README,
  and a host past it besides (``test_a_host_past_the_hub_s_unicode_is_noted_as_not_held``).
- The ``by`` names tally a call by the name of the format that answered it, the factory's among
  them. Two formats one factory makes are tallied under its one name, and the count of the case
  files sums them alike: the figure is the factory's, and not each format's. A fault in one of the
  two is found by its case, and not by the figure.
"""

import array
import ast
import inspect
import itertools
import json
import os
import re
import subprocess
import types
import unicodedata
from collections import Counter
from collections.abc import Callable, Iterator, Mapping, Sequence, Set
from dataclasses import dataclass, field, replace
from functools import lru_cache, partial, wraps
from pathlib import Path
from typing import Any, Literal, TypeAlias

# -- the contract's constants ---------------------------------------------------------------------

VERSIONS = frozenset({3})
"""The versions of the case format this reader reads."""

LENGTHS = ("min_length", "max_length", "length")
"""The constraints that bound a length, beside which alone a refusal holds ``count``."""

OCTETS = "octets"
LONE_SURROGATES = "lone_surrogates"
WRITE_OPTIONS = "write_options"
WRITE_REASONS = "write_reasons"
COUNT = "count"
ANSWERS = (WRITE_REASONS, COUNT)
"""The capabilities of an answer, which skip no case."""

LARGEST = 2**53 - 1
BEGIN = "<!-- common: begin -->"
END = "<!-- common: end -->"
_VERSION_LINE = re.compile(r"The cases are written to version ([1-9][0-9]*) of the case format\.")
_NAME = re.compile(r"[a-z0-9-]+(?:\.[a-z0-9-]+)*")
_BASE16 = re.compile(r"(?:[0-9a-f]{2})*")
_ALLOWED = bytes([0x0A, *range(0x20, 0x7F)])
_FILE_KEYS = ("family", "about", "cases")
CASE_KEYS = (
    "id",
    "format",
    "options",
    "input",
    "octets",
    "value",
    "refused",
    "accepted",
    "written",
)
REFUSAL_KEYS = ("reason", "index", "constraint", "count", "options")

Json: TypeAlias = Any
"""A JSON value of a case: a ``str``, an ``int``, a ``bool``, a ``list`` or a ``dict``."""
Options: TypeAlias = Mapping[str, Json]
Shape: TypeAlias = Callable[[Json], bool]
"""Whether a JSON value is one a hub's README describes."""


class _Absent:
    """The mark of a key a case does not hold, where ``False``, ``0`` and ``[]`` are values."""

    _one: "_Absent | None" = None

    def __new__(cls) -> "_Absent":
        if cls._one is None:
            cls._one = super().__new__(cls)
        return cls._one

    def __repr__(self) -> str:
        return "ABSENT"

    def __bool__(self) -> bool:
        return False


ABSENT: Any = _Absent()


# -- texts, indexes and lengths ------------------------------------------------------------------


def is_surrogate(code_point: object) -> bool:
    return type(code_point) is int and 0xD800 <= code_point <= 0xDFFF


def holds_lone_surrogate(text: str) -> bool:
    """Whether a ``str`` holds a code point from U+D800 to U+DFFF: a Python ``str`` holds code
    points, so every such one is lone."""
    return any(0xD800 <= ord(c) <= 0xDFFF for c in text)


def code_points_of_octets(octets: bytes) -> int:
    """The code points octets decode to, each maximal subpart of an ill-formed sequence one, as
    Python's decoder writes one U+FFFD for each (the Unicode Standard, section 3.9)."""
    return len(octets.decode("utf-8", "replace"))


class IndexFault(Exception):
    """An index a port states that falls outside the text or inside a character."""


def code_point_of_octet(text: str, at: int) -> int:
    """The code-point index of the octet index ``at`` of ``text``'s UTF-8, which stands before a
    character or at the end; an ``IndexFault`` where it stands inside one or outside the text."""
    octets = 0
    for index, character in enumerate(text):
        if octets == at:
            return index
        octets += len(character.encode("utf-8"))
        if octets > at:
            raise IndexFault(f"the octet index {at} is inside a character")
    if octets == at:
        return len(text)
    raise IndexFault(f"the octet index {at} is past the text's {octets} octets")


def octet_of_code_point(text: str, at: int) -> int:
    """The octet index of the code-point index ``at`` of ``text``."""
    return len(text[:at].encode("utf-8"))


def within(at: object, start: int, length: int) -> int:
    """A port's index within what it read, less the range's start; an ``IndexFault`` where it is
    no ``int`` or falls outside."""
    if type(at) is not int or at < start or at > start + length:
        raise IndexFault(f"the port's index {at!r} is outside {start} to {start + length}")
    return at - start


def breaks(length: str, bound: int, count: int) -> bool:
    """Whether a count breaks a bound of a length: ``min_length``, ``max_length`` or ``length``."""
    if length == "min_length":
        return count < bound
    if length == "max_length":
        return count > bound
    return count != bound


def names_constraint(named: str, stated: str) -> bool:
    """Whether a port's name of a constraint is the case's, in the port's own casing:
    ``allow_idn`` is ``ALLOW_IDN`` or ``allowIdn``, and nothing else."""
    if named in (stated, stated.upper()):
        return True
    head, *rest = stated.split("_")
    return named == head + "".join(part[:1].upper() + part[1:] for part in rest)


def altered_text(text: str, index: int | None) -> str | None:
    """``text`` with its last code point, past ``index``, an ASCII digit or letter, moved to the
    next of its kind, where a refusal at ``index`` does not look; None where there is none."""
    if not text or (index is not None and len(text) - 1 <= index):
        return None
    last = text[-1]
    if last == "9":
        moved = "0"
    elif last == "z":
        moved = "a"
    elif last == "Z":
        moved = "A"
    elif last.isascii() and last.isalnum():
        moved = chr(ord(last) + 1)
    else:
        return None
    return text[:-1] + moved


# -- the README ----------------------------------------------------------------------------------

LIMITS_HEADING = "The limits"
WRITER_REASONS_HEADING = "The writer's reasons"
WRITER_OPTIONS_HEADING = "The writer's options"
DIGIT_BOUNDS_HEADING = "The bounds of a run of digits"
EXACT_BOUNDS_HEADING = "The bounds of a text's exact value"
UNBROKEN_HEADING = "The constraints no write breaks"
CAPABILITIES_HEADING = "The capabilities"
FAMILIES_HEADING = "The families"
NO_LIMIT = "No refusal of this library is a limit."
NO_WRITER_REASON = "No format of this library has a writer's reason."
NO_WRITER_OPTION = "No option of this library is a writer's."
NO_CASE = "no case:"
READ_HEADINGS = (
    LIMITS_HEADING,
    WRITER_REASONS_HEADING,
    WRITER_OPTIONS_HEADING,
    DIGIT_BOUNDS_HEADING,
    EXACT_BOUNDS_HEADING,
    UNBROKEN_HEADING,
    CAPABILITIES_HEADING,
    FAMILIES_HEADING,
)
"""The sections outside the contract the reader reads by their headings; the adapter states what
it asks of each other section (``Adapter.sections``)."""
_FIGURE = re.compile(r"([0-9]+(?:,[0-9]{3})*)(?: ([KM]iB))?")
_UNITS = {None: 1, "KiB": 1024, "MiB": 1024 * 1024}
_CAPABILITY_ROW = re.compile(r"^\| `([^`]+)` \| ([0-9,]+) \|")
_FAMILY_ROW = re.compile(r"^\| \[`([^`]+)`\]\(([^)]+)\) \| ([0-9,]+) \|")
_TOTAL_ROW = re.compile(r"^\| Total \| ([0-9,]+) \|")
_NUMBER_WORDS = (
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
)
TABLED_HEADERS = {
    "Format": "format",
    "Reason": "reason",
    "Option": "option",
    "Constraint": "constraint",
}
"""The kind of name each header of a column states, which the reader reads from that column of
every table outside the contract: a format from the first column alone, and a reason from no
table of ``WRITER_REASONS_HEADING``."""
LENGTHS_HEADER = "`max_length` of"
"""The first header of the table of ``LIMITS_HEADING`` that states each ceiling of max_length."""
_FORMAT_COLUMNS = ("Of", "Format", "Formats", "Reads")
TABLED_KINDS = ("format", "reason", "option", "constraint")


@dataclass(frozen=True)
class LimitRow:
    """A row of ``## The limits``: the reason or constraint, the formats it is a limit of, and
    the ends of its ``Bound``, the same where it states one; None where it states none."""

    refusal: str
    reads: tuple[str, ...]
    low: int | None = None
    high: int | None = None


@dataclass(frozen=True)
class LengthRow:
    """A row of the table of each ``max_length``'s default and ceiling."""

    formats: tuple[str, ...]
    needs: tuple[str, ...]
    default: int
    ceiling: int


@dataclass(frozen=True)
class OfRow:
    """A row of a table of names and the formats each is of."""

    name: str
    formats: tuple[str, ...]


@dataclass(frozen=True)
class DigitRow:
    """A row of ``## The bounds of a run of digits``."""

    option: str
    formats: tuple[str, ...]
    reason: str


@dataclass(frozen=True)
class Readme:
    """What the README states outside the contract that a reader reads."""

    version: int
    limits: tuple[LimitRow, ...]
    lengths: tuple[LengthRow, ...]
    writer_reasons: tuple[OfRow, ...]
    no_case: Mapping[str, str]
    writer_options: tuple[OfRow, ...]
    digit_bounds: tuple[DigitRow, ...]
    exact_bounds: tuple[OfRow, ...]
    unbroken: tuple[OfRow, ...]
    capabilities: Mapping[str, int]
    families: Mapping[str, int]
    total: int | None
    # The names each kind of table states, by its column: a format first in its table, a reason
    # (but the writer's), an option, a constraint.
    tabled: Mapping[str, frozenset[str]]
    # Of each kind but the format, the rows that name their formats: each name with its formats,
    # or None of ``every format``; and the names a table states with no column of formats.
    of_formats: Mapping[
        str, tuple[tuple[tuple[str, tuple[str, ...] | None, int | None], ...], frozenset[str]]
    ]
    # Of each section outside the contract, every name it gives in backquotes.
    named: Mapping[str, frozenset[str]]
    # The headings of the sections outside the contract, in their order.
    sections: tuple[str, ...] = ()


def figure(cell: str) -> int | None:
    """A figure as ``ltr8cases.py`` reads one: ``N`` or ``N,NNN``, with an optional `` KiB`` or
    `` MiB``; None where it is none."""
    m = _FIGURE.fullmatch(cell)
    return int(m[1].replace(",", "")) * _UNITS[m[2]] if m else None


def names_in(cell: str) -> list[str]:
    """Each name a cell holds in backquotes."""
    return re.findall(r"`([^`]+)`", cell)


def leading_names(cell: str) -> list[str]:
    """The name in backquotes that leads each ``, ``-separated item of a cell."""
    found = (re.match(r"`([^`]+)`", item) for item in cell.split(", "))
    return [m[1] for m in found if m]


def cells_of(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def section_of(lines: Sequence[str], heading: str) -> list[str] | None:
    """The lines under ``## heading``, to the next section or the contract; None where there is no
    such section."""
    title = f"## {heading}"
    if title not in lines:
        return None
    start = list(lines).index(title) + 1
    end = next(
        (i for i in range(start, len(lines)) if lines[i].startswith("## ") or lines[i] == BEGIN),
        len(lines),
    )
    return list(lines[start:end])


def table_rows(section: Sequence[str], header: str) -> list[list[str]] | None:
    """The cells of each row of the table in ``section`` whose first header cell is ``header``,
    but its rules; None where there is no such table."""
    rows: list[list[str]] | None = None
    for line in section:
        if not line.startswith("|"):
            if rows is not None:
                break
            continue
        cells = cells_of(line)
        if rows is None:
            if cells[0] == header:
                rows = []
        elif not set(line) <= set("|-: "):
            rows.append(cells)
    return rows


def _tables_of(section: Sequence[str]) -> list[tuple[list[str], list[list[str]]]]:
    out: list[tuple[list[str], list[list[str]]]] = []
    current: tuple[list[str], list[list[str]]] | None = None
    for line in section:
        if not line.startswith("|"):
            current = None
            continue
        if current is None:
            current = (cells_of(line), [])
            out.append(current)
        elif not set(line) <= set("|-: "):
            current[1].append(cells_of(line))
    return out


def _sections_outside(lines: Sequence[str]) -> list[tuple[str, list[str]]]:
    out: list[tuple[str, list[str]]] = [("", [])]
    inside = False
    for line in lines:
        if line == BEGIN:
            inside = True
        if inside:
            if line == END:
                inside = False
            continue
        if line.startswith("## "):
            out.append((line[3:], []))
        else:
            out[-1][1].append(line)
    return out


def _bound_end(text: str) -> int | None:
    digits = "[0-9]+(?:,[0-9]{3})*"
    m = re.fullmatch(
        rf"(-?)(?:({digits})|2\^([0-9]+)(?: ([-+]) ({digits}))?|([a-z]+))(?: [a-z][a-z ]*)?",
        text.strip(),
    )
    if m is None:
        return None
    if m[2] is not None:
        n = int(m[2].replace(",", ""))
    elif m[3] is not None:
        by = int((m[5] or "0").replace(",", ""))
        n = 2 ** int(m[3]) + (-by if m[4] == "-" else by)
    elif m[6] in _NUMBER_WORDS:
        n = _NUMBER_WORDS.index(m[6])
    else:
        return None
    return -n if m[1] == "-" else n


def bound_of(cell: str) -> tuple[int, int] | None:
    """A limit's ``Bound`` cell: one end, or ``low to high``; None where it is neither."""
    parts = cell.split(" to ")
    if len(parts) > 2:
        return None
    ends = [_bound_end(part) for part in parts]
    low, high = ends[0], ends[-1]
    if low is None or high is None or low > high:
        return None
    return low, high


def version_of(text: str | None) -> int | str:
    """The version the README states, or the fault that refuses the suite."""
    reads = f"this reader reads version {', '.join(map(str, sorted(VERSIONS)))}"
    if text is None:
        return f"the suite has no README, so it states no version, and {reads}"
    lines = text.split("\n")
    before = lines[: lines.index(BEGIN)] if BEGIN in lines else lines
    stated = [int(m[1]) for m in map(_VERSION_LINE.fullmatch, before) if m]
    if len(stated) != 1:
        return f"the README states {len(stated)} versions before the contract, and {reads}"
    if stated[0] not in VERSIONS:
        return f"the suite is of version {stated[0]}, and {reads}"
    return stated[0]


def _of_table(
    lines: Sequence[str],
    heading: str,
    header: str,
    faults: list[str],
    *,
    none: str | None = None,
    optional: bool = False,
    single: bool = False,
    not_empty: bool = False,
    cells: int = 2,
    row: Callable[[list[str], str, list[str]], None] | None = None,
) -> list[OfRow]:
    section = section_of(lines, heading)
    if section is None:
        if not optional:
            faults.append(f"it has no section {heading}")
        return []
    rows = table_rows(section, header)
    if none is not None and none in section:
        if rows is not None:
            faults.append(f"its section {heading} says none, and lists some")
        return []
    if rows is None:
        faults.append(f"its section {heading} has no table of {header}")
        return []
    if not_empty and not rows:
        faults.append(f"its section {heading} has a table of no row")
    out: list[OfRow] = []
    seen: set[str] = set()
    for each in rows:
        names = names_in(each[0])
        if len(each) < cells or len(names) != 1:
            faults.append(f"a row of {heading}, {each[0]}, names no one name or lacks a cell")
            continue
        name = names[0]
        formats = leading_names(each[1])
        if single:
            if name in seen:
                faults.append(f"its {name} has two rows under {heading}")
            seen.add(name)
            for twice in sorted({f for f in formats if formats.count(f) > 1}):
                faults.append(f"its {twice} is named twice in the row of {name} under {heading}")
        if not formats:
            faults.append(f"its {name} under {heading} is of no format")
        if row is not None:
            row(each, name, formats)
        out.append(OfRow(name, tuple(formats)))
    return out


def _lengths_of(section: Sequence[str], faults: list[str]) -> list[LengthRow]:
    out: list[LengthRow] = []
    listed: set[str] = set()
    for each in table_rows(section, LENGTHS_HEADER) or []:
        formats = leading_names(each[0])
        if len(each) != 3 or not formats:
            faults.append(f"a row of the ceilings of max_length, {each[0]}, names no format")
            continue
        default, ceiling = figure(each[1]), figure(each[2])
        if default is None or ceiling is None:
            faults.append(f"the row of the ceilings of max_length of {formats} has no figures")
            continue
        for name in formats:
            if name in listed:
                faults.append(f"its format {name} has two rows of the ceilings of max_length")
            listed.add(name)
        if ceiling != 8 * default:
            faults.append(
                f"the ceiling of max_length of {', '.join(formats)} is {each[2]}, not eight times"
                f" its default {each[1]}"
            )
        needs = [
            n for item in each[0].split(", ") if item.startswith("with ") for n in names_in(item)
        ]
        out.append(LengthRow(tuple(formats), tuple(needs), default, ceiling))
    return out


def _tabled(
    lines: Sequence[str],
) -> tuple[
    dict[str, frozenset[str]],
    dict[str, tuple[tuple[tuple[str, tuple[str, ...] | None, int | None], ...], frozenset[str]]],
    dict[str, frozenset[str]],
]:
    tabled: dict[str, set[str]] = {}
    rows_of: dict[str, list[tuple[str, tuple[str, ...] | None, int | None]]] = {}
    loose: dict[str, set[str]] = {}
    named: dict[str, set[str]] = {}
    for heading, section in _sections_outside(lines):
        for line in section:
            if not line.startswith("```"):
                named.setdefault(heading, set()).update(names_in(line))
        for head, rows in _tables_of(section):
            for column, header in enumerate(head):
                kind = TABLED_HEADERS.get(header)
                if kind is None or (kind == "format" and column != 0):
                    continue
                if kind == "reason" and heading == WRITER_REASONS_HEADING:
                    continue
                into = tabled.setdefault(kind, set())
                for each in rows:
                    into.update(leading_names(each[column] if column < len(each) else ""))
                if kind == "format":
                    continue
                of = next(
                    (at for at, h in enumerate(head) if at != column and h in _FORMAT_COLUMNS),
                    None,
                )
                held_rows = rows_of.setdefault(kind, [])
                held_loose = loose.setdefault(kind, set())
                if of is None:
                    for each in rows:
                        held_loose.update(leading_names(each[column] if column < len(each) else ""))
                    continue
                last: tuple[tuple[str, ...] | None, int | None] = ((), None)
                for each in rows:
                    cell = each[of] if of < len(each) else ""
                    every = re.fullmatch(r"all ([a-z]+)", cell)
                    if cell == "":
                        read = last
                    elif cell.startswith("every format"):
                        read = (None, None)
                    elif every is not None and every[1] in _NUMBER_WORDS:
                        read = (None, _NUMBER_WORDS.index(every[1]))
                    else:
                        read = (tuple(leading_names(cell)), None)
                    last = read
                    for name in leading_names(each[column] if column < len(each) else ""):
                        held_rows.append((name, read[0], read[1]))
    return (
        {kind: frozenset(names) for kind, names in tabled.items()},
        {
            kind: (tuple(rows_of.get(kind, [])), frozenset(loose.get(kind, set())))
            for kind in rows_of.keys() | loose.keys()
        },
        {heading: frozenset(names) for heading, names in named.items()},
    )


def read_readme(text: str | None) -> Readme | list[str]:
    """The README read: its version first, and nothing more where that is no version this reader
    reads; then each section outside the contract a reader reads. Each fault is the suite's."""
    version = version_of(text)
    if isinstance(version, str) or text is None:
        return [str(version)]
    faults: list[str] = []
    if "\r" in text:
        faults.append("it holds a carriage return, where a line ends with a line feed alone")
    lines = text.split("\n")
    if lines.count(BEGIN) != 1 or lines.count(END) != 1 or lines.index(BEGIN) > lines.index(END):
        faults.append("it does not hold the contract once, between its two markers")
    headings = Counter(line[3:] for line in lines if line.startswith("## "))
    faults += [f"its heading {h} is given {n} times" for h, n in sorted(headings.items()) if n > 1]
    limits: list[LimitRow] = []
    lengths: list[LengthRow] = []
    section = section_of(lines, LIMITS_HEADING)
    if section is None:
        faults.append(f"it has no section {LIMITS_HEADING}")
    else:
        head = next((h for h, _ in _tables_of(section) if h[:1] == ["Refusal"]), [])
        at = head.index("Bound") if "Bound" in head else None

        def limit(each: list[str], name: str, formats: list[str]) -> None:
            cell = each[at] if at is not None and at < len(each) else None
            ends = None if cell is None else bound_of(cell)
            if cell is not None and ends is None:
                faults.append(f"its limit {name} has the bound {cell}, no figure this reader reads")
            low, high = ends if ends is not None else (None, None)
            limits.append(LimitRow(name, tuple(formats), low, high))

        _of_table(lines, LIMITS_HEADING, "Refusal", faults, none=NO_LIMIT, row=limit)
        lengths = _lengths_of(section, faults)
    digit_bounds: list[DigitRow] = []

    def digit(each: list[str], option: str, formats: list[str]) -> None:
        reasons = names_in(each[2])
        if len(reasons) == 1:
            digit_bounds.append(DigitRow(option, tuple(formats), reasons[0]))
        else:
            faults.append(f"its bound of a run of digits {option} names no one reason")

    _of_table(lines, DIGIT_BOUNDS_HEADING, "Option", faults, optional=True, cells=3, row=digit)
    no_case: dict[str, str] = {}

    def writer(each: list[str], reason: str, formats: list[str]) -> None:
        last = each[-1] if len(each) > 2 else ""
        why = last[len(NO_CASE) :].strip() if last.startswith(NO_CASE) else ""
        if why:
            no_case[reason] = why
        elif last.startswith("no case"):
            faults.append(f"the row of the writer's reason {reason} says no case, and not why")

    writer_reasons = _of_table(
        lines, WRITER_REASONS_HEADING, "Reason", faults, none=NO_WRITER_REASON, row=writer
    )
    writer_options = _of_table(
        lines, WRITER_OPTIONS_HEADING, "Option", faults, none=NO_WRITER_OPTION
    )
    exact = _of_table(
        lines, EXACT_BOUNDS_HEADING, "Option", faults, optional=True, single=True, not_empty=True
    )

    def unbroken_row(each: list[str], name: str, formats: list[str]) -> None:
        if not each[-1]:
            faults.append(f"its row of {name} under {UNBROKEN_HEADING} says not why")

    unbroken = _of_table(
        lines,
        UNBROKEN_HEADING,
        "Constraint",
        faults,
        optional=True,
        single=True,
        not_empty=True,
        cells=3,
        row=unbroken_row,
    )
    capabilities: dict[str, int] = {}
    families: dict[str, int] = {}
    total: int | None = None
    heading = ""
    for line in lines:
        if line.startswith("## "):
            heading = line[3:]
        if heading == CAPABILITIES_HEADING and (m := _CAPABILITY_ROW.match(line)):
            if m[1] in capabilities:
                faults.append(f"its capability {m[1]} has two rows")
            capabilities[m[1]] = int(m[2].replace(",", ""))
        if heading == FAMILIES_HEADING:
            if m := _FAMILY_ROW.match(line):
                if m[2] != f"{m[1]}.json":
                    faults.append(f"its family {m[1]} links to {m[2]}")
                families[m[1]] = int(m[3].replace(",", ""))
            elif m := _TOTAL_ROW.match(line):
                total = int(m[1].replace(",", ""))
    if CAPABILITIES_HEADING not in headings:
        faults.append(f"it has no section {CAPABILITIES_HEADING}")
    faults += [f"its capabilities have no row of {a}" for a in ANSWERS if a not in capabilities]
    if FAMILIES_HEADING not in headings or not families:
        faults.append(f"it has no table of {FAMILIES_HEADING}")
    elif total != sum(families.values()):
        faults.append(
            f"its families' total is {total}, and its rows sum to {sum(families.values())}"
        )
    tabled, of_formats, named = _tabled(lines)
    if faults:
        return faults
    return Readme(
        version=version,
        limits=tuple(limits),
        lengths=tuple(lengths),
        writer_reasons=tuple(writer_reasons),
        no_case=no_case,
        writer_options=tuple(writer_options),
        digit_bounds=tuple(digit_bounds),
        exact_bounds=tuple(exact),
        unbroken=tuple(unbroken),
        capabilities=capabilities,
        families=families,
        total=total,
        tabled=tabled,
        of_formats=of_formats,
        named=named,
        sections=tuple(h for h, _ in _sections_outside(lines) if h),
    )


def length_row(readme: Readme, format_name: str) -> LengthRow | None:
    return next((row for row in readme.lengths if format_name in row.formats), None)


def _sets_each(options: Options | None, needs: Sequence[str]) -> bool:
    return all((options or {}).get(n, None) not in (None, False) for n in needs)


def length_bound(
    readme: Readme, format_name: str, options: Options | None, length: str
) -> int | None:
    """The figure ``length`` holds a text of the format to: the option as the case sets it, or the
    README's default of ``max_length`` of the format's row, where the case sets each option it
    names after ``with``; None where it holds none."""
    if options is not None and length in options:
        set_to = options[length]
        return set_to if type(set_to) is int else None
    row = length_row(readme, format_name)
    if length != "max_length" or row is None:
        return None
    return row.default if _sets_each(options, row.needs) else None


def length_ceiling(readme: Readme, format_name: str, options: Options | None) -> int | None:
    """The ceiling of ``max_length`` of the format under the options, by its row; or None."""
    row = length_row(readme, format_name)
    return row.ceiling if row is not None and _sets_each(options, row.needs) else None


# -- a suite -------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Case:
    """A case, every key as the contract reads it: ``input`` and ``written`` the text, a lone
    surrogate included; ``octets`` the octets; ``value``, ``accepted`` and each option the JSON as
    read, every text in them written as an array of code points read to its ``str``. A key the case
    does not hold is ``ABSENT``, and ``options`` None."""

    id: str
    format: str
    options: Mapping[str, Json] | None = None
    input: str | None = None
    octets: bytes | None = None
    value: Json = ABSENT
    refused: Mapping[str, Json] | None = None
    accepted: Json = ABSENT
    written: str | None = None
    file: str = ""

    @property
    def subject(self) -> str | None:
        if self.input is not None:
            return "input"
        if self.octets is not None:
            return "octets"
        return None if self.value is ABSENT else "value"

    @property
    def options_refused(self) -> bool:
        return self.refused is not None and self.refused.get("options") is True


@dataclass
class Family:
    """A file of the suite: its well-formed cases, and its faults."""

    name: str
    cases: list[Case] = field(default_factory=list)
    faults: list[str] = field(default_factory=list)


class _Fault(Exception):
    pass


def _check(holds: bool, fault: str) -> None:
    if not holds:
        raise _Fault(fault)


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(pairs)
    _check(len(result) == len(pairs), "an object holds a key twice")
    return result


def _no_constant(name: str) -> Any:
    raise _Fault(f"{name} is no JSON of the suite")


def _no_fraction(text: str) -> Any:
    raise _Fault(f"the number {text} is no integer")


def _no_null_or_wide(value: Json, where: str) -> None:
    if value is None:
        raise _Fault(f"a null, in {where}")
    if type(value) is int:
        _check(abs(value) <= LARGEST, f"the number {value} is past 2^53 - 1, in {where}")
    elif isinstance(value, list):
        for each in value:
            _no_null_or_wide(each, where)
    elif isinstance(value, dict):
        for each in value.values():
            _no_null_or_wide(each, where)


def json_text(value: Json, order: Sequence[str] | None = None) -> str:
    """A value as the contract lays it out: ``, `` and ``: ``, an object's keys in ``order`` or
    else ascending, every character past U+007E escaped as ``json.dumps`` escapes it."""
    if isinstance(value, dict):
        keys = sorted(value) if order is None else [k for k in order if k in value]
        keys += sorted(k for k in value if k not in keys)
        inner = [f"{json.dumps(k)}: {json_text(value[k], _order_of(k, order))}" for k in keys]
        return "{" + ", ".join(inner) + "}"
    if isinstance(value, list):
        return "[" + ", ".join(json_text(v) for v in value) + "]"
    return json.dumps(value)


def _order_of(key: str, order: Sequence[str] | None) -> Sequence[str] | None:
    """A case's ``refused`` keeps the contract's order; every other object sorts its keys."""
    return REFUSAL_KEYS if key == "refused" and order is not None else None


def file_text(family: str, about: str, cases: Sequence[Json]) -> str:
    """A file of a suite as the contract lays it out."""
    head = f'"family": {json.dumps(family)}, "about": {json.dumps(about)}, "cases": ['
    lines = ["{" + head]
    lines += [
        json_text(c, CASE_KEYS) + ("," if i < len(cases) - 1 else "") for i, c in enumerate(cases)
    ]
    lines.append("]}")
    return "\n".join(lines) + "\n"


def _text(value: Json, where: str) -> str:
    """A text value: a string, or the code points of a text that holds a lone surrogate."""
    if isinstance(value, str):
        _check(not holds_lone_surrogate(value), f"a string holds a lone surrogate, in {where}")
        return value
    _check(isinstance(value, list), f"a text is neither a string nor an array, in {where}")
    _check(
        all(type(c) is int and 0 <= c <= 0x10FFFF for c in value),
        f"an array of code points holds what is no code point, in {where}",
    )
    _check(
        any(map(is_surrogate, value)),
        f"an array of code points holds no lone surrogate, in {where}",
    )
    for high, low in itertools.pairwise(value):
        _check(
            not (0xD800 <= high <= 0xDBFF and 0xDC00 <= low <= 0xDFFF),
            f"an array of code points holds a surrogate pair, in {where}",
        )
    return "".join(map(chr, value))


def _texts_in(value: Json, where: str) -> Json:
    """A value with each text written as an array of code points read to its ``str``: no shape a
    hub gives holds an array of integers one of which is a surrogate but a text."""
    if isinstance(value, str):
        return _text(value, where)
    if isinstance(value, list):
        if value and all(type(c) is int for c in value) and any(map(is_surrogate, value)):
            return _text(value, where)
        return [_texts_in(v, where) for v in value]
    if isinstance(value, dict):
        return {k: _texts_in(v, where) for k, v in value.items()}
    return value


def holds_code_points(value: Json) -> bool:
    """Whether a value holds a text written as an array of code points, anywhere."""
    if isinstance(value, dict):
        return any(map(holds_code_points, value.values()))
    if isinstance(value, list):
        return any(is_surrogate(v) or holds_code_points(v) for v in value)
    return False


# -- the adapter ---------------------------------------------------------------------------------

RefusalKind: TypeAlias = Literal["syntax", "constraint", "limit", "unwritable"]
KINDS: tuple[RefusalKind, ...] = ("syntax", "constraint", "limit", "unwritable")


@dataclass(frozen=True)
class Listing:
    """What a hub's README lists of one format, as the adapter states it; the reader holds it to
    the README's tables both ways."""

    # Each option a case of the format may set, with the shape of its value.
    options: Mapping[str, Shape]
    # Each reason a read refuses for, and whether a case of it states an index.
    reasons: Mapping[str, bool]
    # Each constraint a refusal may name: options, and rules no option sets.
    constraints: frozenset[str]
    # The shape of ``accepted`` and of ``value``.
    value: Shape
    # The options that hold a default where a case does not set them.
    defaults: frozenset[str] = frozenset()
    # Whether an accepted case holds ``written``, and whether a case may hold a ``value``.
    writes: bool = False
    writes_value: bool = False
    reads_text: bool = True
    # The constraints on the text, judged whether or not it is of the format; the lengths of two
    # units; the lengths that count the value alone.
    text_constraints: frozenset[str] = frozenset()
    two_unit_lengths: frozenset[str] = frozenset()
    value_lengths: frozenset[str] = frozenset()
    # Whether the format's value is its text as given, written by the write of a text alone; and
    # whether it answers only whether a text is of it.
    writes_by_text: bool = False
    answers_whether: bool = False
    # What the README's tables of names give the format, as the adapter states it, each held to
    # its table both ways: the writer's reasons and options, the limits, each bound of a run of
    # digits with its reason, the bounds of a text's exact value, and the constraints no write
    # breaks.
    writer_reasons: frozenset[str] = frozenset()
    writer_options: frozenset[str] = frozenset()
    limits: frozenset[str] = frozenset()
    digit_bounds: Mapping[str, str] = field(default_factory=dict)
    exact_bounds: frozenset[str] = frozenset()
    unbroken: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Format:
    """A format as the reader holds a case to it: its listing, and what the README's tables add."""

    name: str
    listing: Listing
    writer_reasons: frozenset[str]
    writer_options: frozenset[str]
    limits: frozenset[str]

    @property
    def text_lengths(self) -> tuple[str, ...]:
        """The lengths of the format that count the text: a length of two units is one."""
        return tuple(
            n
            for n in LENGTHS
            if n in self.listing.constraints and n not in self.listing.value_lengths
        )

    def on_text(self, constraint: str) -> bool:
        return constraint in self.listing.text_constraints or constraint in self.text_lengths


@dataclass(frozen=True)
class PortRefusal:
    """The library's refusal, or the reader's caller refusal, as the reader holds it."""

    kind: RefusalKind
    # The reason; the constraint or the limit as the port names it, in its own casing.
    name: str
    # The index in the port's units of what it was given; None where it names none.
    index: int | None = None
    # A length's count; None, the absent figure, where it carries none.
    count: int | None = None
    # The figure the length or the limit was held to, where it carries one.
    bound: Any = None
    # Which of the reader's caller refusals made it; None where the library's did.
    caller: Literal["read", "write"] | None = None
    # The figures it carries beside its bound, by name, as a size's signedness.
    figures: Mapping[str, Any] = field(default_factory=dict)
    # What the library handed the caller refusal, by the names of the protocol's parameters, and
    # the method of the protocol it called.
    handed: Mapping[str, Any] | None = None
    method: str | None = None


@dataclass(frozen=True)
class Handed:
    """What a read's value functions are handed, as the hub's surface says. The reader records
    each call of each callable of ``Read.extra`` itself, whatever the adapter records."""

    # The number of arguments of each call, the same of every callable of ``extra``, or one
    # figure for each, in their order. A call with more or fewer fails.
    arity: int | tuple[int, ...]
    # Where the value function is handed the text given and its range: the places of the text,
    # ``pos`` and ``endpos`` among its arguments. The text is held to be the object the read was
    # given, and the range the one asked, clamped to the text, ``(0, len)`` of a whole text. None
    # states that it is handed the value alone, and none of the text: an argument that is the
    # object given, or a ``str`` or octets of three or more equal to its text, fails.
    text: tuple[int, int, int] | None = None
    # Of the value alone, that a part of it may be a text equal to the text read, as a host's name
    # or a reference's path is: no argument is then held to be no text, and the read is listed
    # under ``NOT HELD:``.
    value_is_text: bool = False


@dataclass(frozen=True)
class HandedCall:
    """One call of a value function of a read, as the reader recorded it."""

    function: int
    args: tuple[Any, ...]
    keywords: tuple[str, ...]


def recorded_extra(extra: tuple[Any, ...], log: list[HandedCall]) -> tuple[Any, ...]:
    """``extra`` with each callable in it recording each call into ``log``, by its place among
    the callables."""

    def recording(place: int, function: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(function)
        def value(*args: Any, **keywords: Any) -> Any:
            log.append(HandedCall(place, args, tuple(keywords)))
            return function(*args, **keywords)

        return value

    made: list[Any] = []
    for item in extra:
        made.append(recording(sum(map(callable, made)), item) if callable(item) else item)
    return tuple(made)


class Calls(list[tuple[Any, ...]]):
    """What a value function the reader gives a read was handed, a tuple a call."""

    def __init__(self) -> None:
        super().__init__()


@dataclass(frozen=True)
class Read:
    """One read of a format, by the name of the member the reader calls."""

    name: str
    # ``raising`` refuses by raising, ``quiet`` answers None, ``whether`` a ``bool``, ``refusal``
    # why and where as data, or None of a text accepted.
    kind: Literal["raising", "quiet", "whether", "refusal"]
    # The arguments between the text and the range, made for each call of the read: a value
    # function, handed the reader's ``Calls`` to record into.
    extra: Callable[[Calls], tuple[Any, ...]] | None = None
    ranged: bool = True
    # The read's answer as a case states it, given what the value function was handed; the
    # adapter's ``fields`` of it by default. An exception is an answer that is no answer of a case.
    answer: Callable[[Any, Calls], Json] | None = None
    # What a case's ``accepted`` asks of ``answer``, given the case's text as a ``str``.
    expected: Callable[[Json, str], Json] | None = None
    # Of a ``refusal`` read, the refusal its answer states.
    refusal: Callable[[Any], PortRefusal | None] | None = None
    # What the hub's surface says each value function of ``extra`` is handed, stated of every
    # read with one: a read with a value function and no ``handed`` is a fault of the adapter.
    handed: Handed | None = None
    # The fields of ``answer`` that are an index into the text, as the library counts it in what
    # it was given: from the start of the larger text of a range, in octets of octets. The reader
    # maps each to the case's index, in code points from the start of the case's text, as it maps
    # a refusal's index, so that an adapter states no range. ``[].field`` names that field of each
    # item of an answer that is a list of places. A field the answer lacks stays absent, held as
    # the case states it. An index in another unit, UTF-16 units or octets of a text, is not
    # mapped: such a read is stated ``ranged=False``, and its range form is under ``NOT HELD:``.
    indexes: tuple[str, ...] = ()
    # Another reader of the library this read is asked of, in place of the format: its name, as
    # the tally and a difference name it, and its object, made of the case, or None where the case
    # asks nothing of it. It is asked once of each form, with every hold of a read, beside the
    # formats the case is asked of.
    reader: tuple[str, Callable[["Case"], Any]] | None = None


def other_readers(fa: "FormatAdapter", case: "Case", out: list[str] | None = None) -> list[Any]:
    """Each read of a format asked of another reader, with the object the case makes of it; the
    fault of a reader that raises where it is made, in ``out``."""
    found: list[Any] = []
    for entry in fa.reads:
        if entry.reader is None:
            continue
        name, maker = entry.reader
        made = outcome_of(partial(maker, case))
        if made.raised is not None:
            if out is not None:
                out.append(f"the reader {name} of {entry.name} {described(made)}, made of the case")
        elif made.value is not None:
            found.append((entry, Asked(name, made.value, False)))
    return found


@dataclass(frozen=True)
class Write:
    """One write of a format, and its check, by the names of the members the reader calls."""

    name: str
    # The arguments, of the value as a case states it and as the port holds it; None where the
    # write's host type cannot hold the value exactly, which is then no question of this write.
    args: Callable[[Json, Any], tuple[Any, ...] | None]
    check: str | None = None


@dataclass(frozen=True)
class WriteText:
    """The write of a text as given, and its check. ``ranged`` says the write takes a range,
    ``pos`` and ``endpos``, and ``check_ranged`` that the check does, as ``ranged`` by default: a
    library whose write takes no range, by the family's rule, may give its check one. Each form
    of a range is held to the case's read as the plain text is, so a check of a range agrees with
    the write of the same text."""

    name: str
    check: str | None = None
    ranged: bool = False
    check_ranged: bool | None = None

    @property
    def check_takes_range(self) -> bool:
        return self.ranged if self.check_ranged is None else self.check_ranged


@dataclass(frozen=True)
class Difference:
    """A case the port answers otherwise, on purpose: why, the hub's words that allow it, and the
    port's answer in the case's terms, ``refused``, ``accepted`` with ``written``, or ``written``
    of a value."""

    why: str
    gives: Mapping[str, Json]


FieldKind: TypeAlias = Literal["figure", "name", "words", "bound"]


@dataclass(frozen=True)
class FormatAdapter:
    """What one format of a library gives the reader."""

    listing: Listing
    # The name of the export ``make`` calls, which the reader asks as the factory.
    factory: str
    # The port's format of a case's options, or of None, with the library's refusals where
    # ``callers`` is None, and with the reader's caller refusals where it is given.
    make: Callable[[Options | None, "Callers | None"], Any]
    reads: tuple[Read, ...]
    writes: tuple[Write, ...] = ()
    write_text: WriteText | None = None
    # The format of no option the library holds, by its name, asked beside the one made of none.
    standard: tuple[str, Any] | None = None
    # The protocols of the caller's refusals of a read and of a write, whose methods the reader's
    # caller refusals have; None where the format takes no caller's refusal.
    protocols: tuple[type, type] | None = None
    # The caller refusal's answer, from its method and what it was handed by name.
    handed: Callable[[str, str, Mapping[str, Any]], PortRefusal] | None = None
    # The classes a refusal of the options is of, exactly: a subclass is no refusal of them.
    options_refusal: tuple[type[BaseException], ...] = (ValueError, TypeError)
    # The port's value of a case's ``value``, and the value read as a case states one.
    value: Callable[[Json], Any] | None = None
    fields: Callable[[Any], Json] | None = None
    # The port's value of a case's ``accepted``, as a read of it must give it, made without a
    # read, where ``accepted`` is not of the shape ``value`` takes: the count of the writes a value
    # read is asked (``hub_tests.counted``). ``value`` where None.
    accepted_value: Callable[[Json], Any] | None = None
    # Of each writer's reason the port gives by its limit refusal, as the hub's ``docs/surface.md``
    # names a limit for that write: the limit's name. A write refused for the reason is held to a
    # limit refusal of that name, of the figure the README's limits table states for the format,
    # at no index and with no count, and to nothing else.
    writer_limits: Mapping[str, str] = field(default_factory=dict)
    # The read whose answer is the value written; the first raising read by default.
    value_read: str | None = None
    # The options of a read again, once each that names a constraint on the value is left out.
    read_again: Callable[[Options], Options] | None = None
    # Characters about a text in a range, and octets about octets (``around_faults``): neither
    # side empty, no character of printable ASCII, no character on both sides, and none of a case's
    # input or options of the format; and of octets, no octet of ASCII, no octet on both sides, at
    # each edge an octet never found in UTF-8, and no run of three of a case's octets. Unstated,
    # the reader chooses each from characters and octets no case of the format holds
    # (``with_around``), and a choice stated is held as it stands.
    around: tuple[str, str] | None = None
    around_octets: tuple[bytes, bytes] | None = None
    # The characters before and after a text that continue it, which the format itself reads, of
    # the case's text (``CONTINUED``): a read of the range must answer as it does of the plain
    # surroundings. The case's own first and last characters, three of each, by default; of a
    # case's octets, of their Latin-1 text, each character an octet; none on a side, none asked.
    continues: Callable[[str], tuple[str, str]] = field(default_factory=lambda: own_characters)
    ranged_case: Callable[[Case], bool] | None = None
    reads_octets: bool = True
    reads_strings: bool = True
    # The run of digits ``option`` bounds in a text written, given the case's options, on which the
    # run may turn; and the figure an option holds by default.
    digit_run: Callable[[str, str, Options | None], int | None] | None = None
    option_default: Callable[[str], int | None] | None = None
    # What else a case asks of the library, each difference a line, and the names of the
    # package's functions it asks through ``recorded``.
    more: Callable[[Case], list[str]] | None = None
    more_required: Callable[[Case], list[str]] | None = None
    # What else a case of a value asks, after its writes: of the case, the port's value, and what
    # each write answered, by ``<format>.<write>``; its names are ``more_required``'s too.
    more_value: Callable[[Case, Any, Mapping[str, "Outcome"]], list[str]] | None = None
    # The strings of a value written that are text a caller gave; every string of it by default.
    # The others are set aside, each of the class ``aside`` states: what it is, and whether a
    # string is of it. A string set aside that is not of it is a fault; and so is one set aside
    # where ``aside`` states no class.
    value_texts: Callable[[Case, Json], list[str]] | None = None
    aside: tuple[str, Callable[[str], bool]] | None = None
    # The text a write of the value would write where the library will not, as the adapter can
    # spell it, which a refused write's refusal must not hold.
    spelling: Callable[[Case, Json], str | None] | None = None
    # Why no write is asked of a value, where none is: a host type that holds less, named.
    unwritten: Callable[[Case], str | None] | None = None
    # The ``max_length`` a format holds, read from it.
    held_length: Callable[[Any], int | None] | None = None
    # The parts of a case's input a refusal must hold nothing of, whatever their length, as a
    # reference's userinfo: the leak hold reads a run of three code points, and a part of one or
    # two of printable ASCII is held by these alone (``hidden_part_faults``).
    hidden_parts: Callable[[Case], Sequence[str]] | None = None
    # The one class of each kind the format's own refusals are, held by ``type(error) is``; none
    # stated, a refusal is held to its kind alone and the format is listed under ``NOT HELD:``.
    # A kind it does not state is one the format raises none of. A refusal's kind is then the
    # format's of its class, which may be another in another format: of a class of two kinds
    # here, the adapter's reading of it, which must be one of them.
    refusal_class: Mapping[RefusalKind, type[BaseException]] | None = None
    # Each reason the hub's ``docs/surface.md`` says the port refuses with a class of the host, by
    # that exact class, as ``{"OUT_OF_RANGE": IndexError}``: a raise of it is the syntax refusal of
    # that reason, at no index and with no figure, held to hold nothing of the input as every
    # refusal is. A subclass is none of it, and the class must be of no module of the library.
    host_refusals: Mapping[str, type[BaseException]] = field(default_factory=dict)
    # Of each option that is no integer, the figures a refusal for it carries, made from the
    # option's value as the case sets it, the side, and whether the refusal is the reader's caller
    # refusal: ``bound`` for its bound and any other name for a figure of ``PortRefusal.figures``.
    # The refusal carries exactly those. An option of a refusal the adapter states none of, and
    # that is no integer, is listed under ``NOT HELD:``.
    option_figures: Mapping[str, Callable[[Json, str, bool], Mapping[str, Any]]] = field(
        default_factory=dict
    )
    # Of each option that is no integer whose refusal carries a figure of what the text or the
    # value holds, and not of the option alone, as what was found where the option admits other:
    # the figures it carries, made from the case (its text or value, and its options), the side,
    # and whether the refusal is the reader's caller refusal, on reads and on every write. It is
    # held as ``option_figures`` is, in its place; an option both name is a fault of the adapter.
    case_figures: Mapping[str, Callable[[Case, str, bool], Mapping[str, Any]]] = field(
        default_factory=dict
    )
    # The public members of the format no question asks, each with why.
    unasked: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Counts:
    """What a suite comes to at the pin: the cases judged, those each declaration skips, and how
    many times over the suite the reader asks each entry point."""

    run: int
    skipped: Mapping[str, int]
    asked: Mapping[str, int]


@dataclass(frozen=True)
class Adapter:
    """A library as the reader asks it."""

    hub: str
    # The commit of the hub the figures are of, in full.
    pin: str
    # The repository's root: the fetch writes the hub's ``conformance/`` and ``PIN`` under
    # ``.suite/`` there.
    root: Path
    formats: Mapping[str, FormatAdapter]
    counts: Counts
    # The package, and the names of its ``__all__`` the reader does not ask, each with why.
    package: Any
    set_aside: Mapping[str, str]
    # The classes of the library's refusals of each kind, exactly.
    refusal_classes: Mapping[RefusalKind, tuple[type[BaseException], ...]]
    # The library's refusal read: its kind, name, index, count and bound.
    refusal: Callable[[BaseException], PortRefusal | None]
    # What each member of a refusal may hold, by its name.
    refusal_fields: Mapping[str, FieldKind]
    # The capabilities the port lacks, each with why; what marks each capability of the hub's own.
    declared: Mapping[str, str] = field(default_factory=dict)
    own: Mapping[str, Callable[[Case], bool]] = field(default_factory=dict)
    differences: Mapping[str, Difference] = field(default_factory=dict)
    # The figures a limit refusal carries, by the format, the limit, and the case.
    limit_bounds: Callable[[str, str, Case], tuple[int, ...]] | None = None
    # The names of the listing no table of the README states, keyed ``kind name``, each with the
    # heading of the section whose prose names it.
    untabled: Mapping[str, str] = field(default_factory=dict)
    # Of each format, the reasons, constraints and limits no case of it states, each with why.
    uncased: Mapping[str, Mapping[str, str]] = field(default_factory=dict)
    # Each section of the README outside the contract that the reader does not read by its
    # heading (``READ_HEADINGS``): the questions the adapter asks of it, each by the name the run
    # tallies with the times the suite asks it, or why it asks a port nothing.
    sections: Mapping[str, Mapping[str, int] | str] = field(default_factory=dict)
    # The newest version of Unicode the hub states its answers for, as its README gives it, where
    # an answer turns on the host's Unicode; and the host's version, ``unicodedata``'s by default.
    unicode_ceiling: str | None = None
    unicode_host: str = unicodedata.unidata_version

    @property
    def variable(self) -> str:
        """The environment's name of a checkout of the hub to read in place of ``.suite/``."""
        return "LTR8_HUB_" + self.hub.removeprefix("ltr8-").upper().replace("-", "_")


# -- the caller's refusals -----------------------------------------------------------------------


class CallerRefused(Exception):
    """What the reader's caller refusal answers: the side, the method, and what it was handed."""

    def __init__(self, side: Literal["read", "write"], method: str, handed: Mapping[str, Any]):
        super().__init__(side, method)
        self.side = side
        self.method = method
        self.handed = dict(handed)


CALLED: list[str] = []
"""Each call of the reader's caller refusals, which a quiet read and a check make none of."""


def protocol_methods(protocol: type) -> dict[str, list[str]]:
    """The methods a refusal protocol names, each with its parameters' names but ``self``."""
    out: dict[str, list[str]] = {}
    for name, member in vars(protocol).items():
        if name.startswith("_") or not callable(member):
            continue
        params = list(inspect.signature(member).parameters)
        out[name] = params[1:]
    return out


def caller_refusal(protocol: type, side: Literal["read", "write"]) -> Any:
    """An object of each method ``protocol`` names, each answering a ``CallerRefused`` of what it
    was handed."""
    methods = protocol_methods(protocol)

    def method(name: str, params: list[str]) -> Callable[..., Exception]:
        def answer(self: Any, *args: Any) -> Exception:
            CALLED.append(f"{side} {name}")
            if len(args) != len(params):
                return TypeError(f"{name} was handed {len(args)} arguments, not {len(params)}")
            return CallerRefused(side, name, dict(zip(params, args, strict=True)))

        answer.__name__ = name
        return answer

    made = type(
        f"Reader{side.capitalize()}Refusal",
        (),
        {"__slots__": (), **{name: method(name, params) for name, params in methods.items()}},
    )
    return made()


@dataclass(frozen=True)
class Callers:
    """The reader's caller refusals of a format, of a read and of a write."""

    read: Any
    write: Any


# -- the hub -------------------------------------------------------------------------------------


@dataclass
class Plant:
    """What a test of the reader turns off or plants: an entry the reader does not ask, a step it
    does not take, and a wrong answer or wrong arguments in place of the library's."""

    drop: frozenset[str] = frozenset()
    skip: frozenset[str] = frozenset()
    answer: Callable[[str, str, "Outcome"], "Outcome"] | None = None
    args: Callable[[str, str, tuple[Any, ...]], tuple[Any, ...]] | None = None
    caller_as_library: bool = False


@dataclass
class Hub:
    """A hub opened: its README, its suite, and its formats as the adapter lists them."""

    adapter: Adapter
    root: Path
    readme: Readme | None
    families: list[Family]
    faults: list[str]
    formats: dict[str, Format]
    plant: Plant = field(default_factory=Plant)
    partners: dict[tuple[str, str, str], list[Case]] = field(default_factory=dict)

    @property
    def cases(self) -> Iterator[Case]:
        for family in self.families:
            yield from family.cases


def hub_root(adapter: Adapter) -> Path:
    """Where the hub is read: the checkout the environment names, or the fetch's ``.suite/``."""
    other = os.environ.get(adapter.variable)
    return Path(other) if other else adapter.root / ".suite"


def formats_of(adapter: Adapter, readme: Readme) -> dict[str, Format]:
    out = {}
    for name, fa in adapter.formats.items():
        out[name] = Format(
            name,
            fa.listing,
            frozenset(r.name for r in readme.writer_reasons if name in r.formats),
            frozenset(r.name for r in readme.writer_options if name in r.formats),
            frozenset(r.refusal for r in readme.limits if name in r.reads),
        )
    return out


def pin_faults(adapter: Adapter, where: Path) -> list[str]:
    """The hub's directory held to the adapter's pin: a git checkout of the hub by its own commit,
    ``HEAD``, with nothing under ``conformance/`` that the commit does not hold, and a ``PIN``
    beside it not read; any other directory, a fetch's ``.suite/`` or a copy, by its ``PIN``."""
    if (where / ".git").exists():

        def git(*args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                ["git", "-C", str(where), *args], capture_output=True, text=True, check=False
            )

        head = git("rev-parse", "--verify", "HEAD^{commit}")
        if head.returncode != 0:
            return [f"the checkout at {where} is of git, and git reads no commit of it"]
        faults = []
        if head.stdout.strip() != adapter.pin:
            faults.append(f"the checkout is at {head.stdout.strip()}, not {adapter.pin}")
        if not _checkout_holds_its_commit(where, git):
            faults.append(
                f"the checkout at {where} holds changes to conformance/ that its commit does not"
            )
        return faults
    pin = where / "PIN"
    if not pin.is_file():
        return [f"the checkout at {where} states no commit in PIN: fetch the suite"]
    stated = pin.read_text(encoding="ascii").strip()
    return [] if stated == adapter.pin else [f"the checkout is at {stated}, not {adapter.pin}"]


def _checkout_holds_its_commit(
    where: Path, git: Callable[..., subprocess.CompletedProcess[str]]
) -> bool:
    """Whether every file under ``conformance/`` is the blob its commit holds at that path, and no
    other is there: each file's ``git hash-object`` against ``git ls-tree -r HEAD``, so that no
    index flag, ``--assume-unchanged`` or ``--skip-worktree``, and no ``.gitignore`` hides one. A
    link, in the commit or in the directory, is read as changed; a tree git cannot list is read as
    holding none."""
    tree = git("ls-tree", "-r", "-z", "HEAD", "--", "conformance")
    held: dict[str, str] = {}
    for line in filter(None, tree.stdout.split("\0")):
        meta, path = line.split("\t", 1)
        mode, _, blob = meta.split(" ")
        if mode not in ("100644", "100755"):
            return False
        held[path] = blob
    there = sorted(
        p.relative_to(where).as_posix()
        for p in (where / "conformance").rglob("*")
        if p.is_symlink() or not p.is_dir()
    )
    if there != sorted(held) or any(
        (where / p).is_symlink() or not (where / p).is_file() for p in there
    ):
        return False
    hashed = git("hash-object", "--", *there)
    return hashed.returncode == 0 and hashed.stdout.split() == [held[p] for p in there]


def open_hub(adapter: Adapter, root: Path | None = None, plant: Plant | None = None) -> Hub:
    """The hub at ``root``, or where ``hub_root`` finds it, read and held: the pin, the README and
    its sections against the adapter's listing, and every file of the suite. Every test of a suite
    opens it so."""
    where = hub_root(adapter) if root is None else root
    cases_dir = where / "conformance" / "cases"
    faults: list[str] = []
    faults += pin_faults(adapter, where)
    readme_path = cases_dir / "README.md"
    text = None
    if readme_path.is_file():
        try:
            text = readme_path.read_bytes().decode("utf-8")
        except UnicodeDecodeError as error:
            faults.append(f"README.md: it is no UTF-8, at the octet {error.start}")
            return Hub(adapter, where, None, [], faults, {}, plant or Plant())
    read = read_readme(text)
    if isinstance(read, list):
        faults += [f"README.md: {fault}" for fault in read]
        return Hub(adapter, where, None, [], faults, {}, plant or Plant())
    formats = formats_of(adapter, read)
    faults += [f"README.md: {fault}" for fault in readme_faults(read, adapter, formats)]
    hub = Hub(adapter, where, read, [], faults, formats, plant or Plant())
    hub.families = read_suite(hub, cases_dir)
    hub.adapter = with_around(hub)
    hub.partners = partners_of(hub)
    hub.faults += suite_faults(hub)
    return hub


def readme_faults(readme: Readme, adapter: Adapter, formats: Mapping[str, Format]) -> list[str]:
    """Where the README's tables and the adapter's listing part, both ways."""
    faults: list[str] = []

    def known(name: str, heading: str) -> Format | None:
        if name not in formats:
            faults.append(f"its table {heading} names the format {name}, which the adapter lacks")
        return formats.get(name)

    for row in readme.writer_reasons:
        for name in row.formats:
            known(name, WRITER_REASONS_HEADING)
    for rows, heading in (
        (readme.writer_options, WRITER_OPTIONS_HEADING),
        (readme.exact_bounds, EXACT_BOUNDS_HEADING),
    ):
        for row in rows:
            for name in row.formats:
                fmt = known(name, heading)
                if fmt is not None and row.name not in fmt.listing.options:
                    faults.append(f"its {heading} names {row.name}, no option of {name}")
    for digit in readme.digit_bounds:
        for name in digit.formats:
            fmt = known(name, DIGIT_BOUNDS_HEADING)
            if fmt is None:
                continue
            if digit.option not in fmt.listing.options:
                faults.append(f"its bound of a run of digits {digit.option} is no option of {name}")
            if digit.reason not in fmt.listing.reasons:
                faults.append(
                    f"its reason of a run of digits {digit.reason} is no reason of {name}"
                )
    for row in readme.unbroken:
        for name in row.formats:
            fmt = known(name, UNBROKEN_HEADING)
            if fmt is not None and row.name not in fmt.listing.constraints:
                faults.append(
                    f"its constraint no write breaks {row.name} is no constraint of {name}"
                )
            elif (
                fmt is not None and not fmt.listing.writes_value and not fmt.listing.writes_by_text
            ):
                faults.append(
                    f"its format {name} writes no value, and has a row of {UNBROKEN_HEADING}"
                )
    for limit in readme.limits:
        for name in limit.reads:
            fmt = known(name, LIMITS_HEADING)
            if fmt is None:
                continue
            reason = limit.refusal in fmt.listing.reasons
            if not reason and limit.refusal not in fmt.listing.constraints:
                faults.append(
                    f"its limit {limit.refusal} is neither a reason nor a constraint of {name}"
                )
            if not reason and limit.refusal in fmt.writer_reasons:
                faults.append(f"its limit {limit.refusal} is a writer's reason of {name} alone")
    for length in readme.lengths:
        for name in length.formats:
            fmt = known(name, LIMITS_HEADING)
            if fmt is not None and "max_length" not in fmt.listing.constraints:
                faults.append(f"its format {name} has no max_length, and a row of its ceiling")
            for need in length.needs:
                if fmt is not None and need not in fmt.listing.options:
                    faults.append(f"its ceiling of {name} goes on with {need}, no option of it")
    for name, fmt in formats.items():
        if "max_length" in fmt.listing.constraints and length_row(readme, name) is None:
            faults.append(f"its ceilings of max_length have no row of {name}")
    faults += _tables_of_names_faults(readme, formats)
    faults += _writer_limits_faults(readme, adapter, formats)
    faults += _tabled_faults(readme, adapter, formats)
    faults += _sections_faults(readme, adapter)
    return faults


def _tables_of_names_faults(readme: Readme, formats: Mapping[str, Format]) -> list[str]:
    """Each table of names the README states, held to what the adapter's listing states of each
    format, both ways: a row the listing lacks, and a name the listing gives that no row does."""
    faults: list[str] = []

    def held(heading: str, what: str, tabled: set[str], listed: set[str], name: str) -> None:
        for each in sorted(tabled - listed):
            faults.append(
                f"its table {heading} gives {name} the {what} {each},"
                " which the adapter's listing does not state"
            )
        for each in sorted(listed - tabled):
            faults.append(
                f"the adapter's listing gives {name} the {what} {each},"
                f" which no row of its table {heading} does"
            )

    for name, fmt in sorted(formats.items()):
        listing = fmt.listing
        for heading, what, rows, listed in (
            (
                WRITER_REASONS_HEADING,
                "writer's reason",
                readme.writer_reasons,
                listing.writer_reasons,
            ),
            (
                WRITER_OPTIONS_HEADING,
                "writer's option",
                readme.writer_options,
                listing.writer_options,
            ),
            (
                EXACT_BOUNDS_HEADING,
                "bound of exact value",
                readme.exact_bounds,
                listing.exact_bounds,
            ),
            (UNBROKEN_HEADING, "constraint no write breaks", readme.unbroken, listing.unbroken),
        ):
            tabled = {row.name for row in rows if name in row.formats}
            held(heading, what, tabled, set(listed), name)
        limits = {row.refusal for row in readme.limits if name in row.reads}
        held(LIMITS_HEADING, "limit", limits, set(listing.limits), name)
        digits = {
            f"{row.option} of {row.reason}" for row in readme.digit_bounds if name in row.formats
        }
        stated = {f"{option} of {reason}" for option, reason in listing.digit_bounds.items()}
        held(DIGIT_BOUNDS_HEADING, "bound of a run of digits", digits, stated, name)
    return faults


def _writer_limits_faults(
    readme: Readme, adapter: Adapter, formats: Mapping[str, Format]
) -> list[str]:
    """Each writer's reason the adapter gives by a limit refusal is a writer's reason of the
    format, and its limit one of the format's limits, whose figure the README states for it."""
    faults: list[str] = []
    for name, fa in sorted(adapter.formats.items()):
        fmt = formats.get(name)
        for reason, limit in sorted(fa.writer_limits.items()):
            rows = [r for r in readme.limits if r.refusal == limit and name in r.reads]
            if fmt is None or reason not in fmt.writer_reasons:
                faults.append(
                    f"the adapter gives {reason} of {name} by a limit, and it is no writer's"
                    f" reason of {name}"
                )
            elif limit not in fmt.limits:
                faults.append(
                    f"the adapter gives {reason} of {name} by the limit {limit}, which {name}"
                    " has not"
                )
            elif not any(r.high is not None for r in rows):
                faults.append(
                    f"the adapter gives {reason} of {name} by the limit {limit}, whose figure the"
                    f" README's table {LIMITS_HEADING} does not state for {name}"
                )
    return faults


def _sections_faults(readme: Readme, adapter: Adapter) -> list[str]:
    """Each section outside the contract the reader does not read by its heading is one the
    adapter states, with the questions it asks of it or why it asks none; and each it states is a
    section of the README."""
    faults: list[str] = []
    own = [h for h in readme.sections if h not in READ_HEADINGS]
    for heading in own:
        if heading not in adapter.sections:
            faults.append(
                f"its section {heading} is neither read by the reader nor stated by the adapter"
            )
    for heading, stated in sorted(adapter.sections.items()):
        if heading not in own:
            faults.append(f"the adapter states the section {heading}, which the README has not")
        elif isinstance(stated, str) and not stated:
            faults.append(f"the adapter states the section {heading}, and not why it asks nothing")
        elif not isinstance(stated, str) and not stated:
            faults.append(f"the adapter states the section {heading} with no question")
    return faults


def _listed(formats: Mapping[str, Format], kind: str) -> dict[str, set[str]]:
    """Of each format, the names of ``kind`` its listing gives."""
    out: dict[str, set[str]] = {}
    for name, fmt in formats.items():
        listing = fmt.listing
        if kind == "format":
            out[name] = {name}
        elif kind == "reason":
            out[name] = set(listing.reasons)
        elif kind == "option":
            out[name] = set(listing.options)
        else:
            out[name] = set(listing.constraints)
    return out


def _tabled_faults(readme: Readme, adapter: Adapter, formats: Mapping[str, Format]) -> list[str]:
    faults: list[str] = []
    limits = {row.refusal for row in readme.limits}
    for kind in TABLED_KINDS:
        listed = set().union(*_listed(formats, kind).values()) if formats else set()
        tabled = readme.tabled.get(kind)
        if tabled is not None:
            for name in sorted(tabled - listed):
                faults.append(
                    f"its tables state the {kind} {name}, which the adapter's listing lacks"
                )
        if kind == "constraint":
            if tabled is None and readme.tabled.get("option") is None:
                continue
            tabled = (tabled or frozenset()) | readme.tabled.get("option", frozenset()) | limits
        if tabled is None:
            continue
        for name in sorted(listed - tabled):
            heading = adapter.untabled.get(f"{kind} {name}")
            if heading is None:
                faults.append(
                    f"the adapter lists the {kind} {name}, which no table of the README states"
                )
            elif name not in readme.named.get(heading, frozenset()):
                faults.append(
                    f"the adapter places the {kind} {name} under {heading}, which names it not"
                )
    for kind in ("reason", "option", "constraint"):
        held = readme.of_formats.get(kind)
        if held is None:
            continue
        rows, loose = held
        given: dict[str, set[str]] = {}
        listed_of = _listed(formats, kind)
        for name, of, all_count in rows:
            tabled_formats = readme.tabled.get("format", frozenset())
            if all_count is not None and all_count != len(tabled_formats):
                faults.append(
                    f"its row of {name} gives it to all {all_count},"
                    f" of {len(tabled_formats)} formats"
                )
            for fmt_name in sorted(formats) if of is None else of:
                if fmt_name not in formats:
                    continue
                given.setdefault(fmt_name, set()).add(name)
                if name not in listed_of[fmt_name]:
                    faults.append(
                        f"its tables give {fmt_name} the {kind} {name}, which its listing lacks"
                    )
        if kind == "constraint":
            continue
        for fmt_name in sorted(formats):
            for name in sorted(listed_of[fmt_name]):
                if name in loose or f"{kind} {name}" in adapter.untabled:
                    continue
                if name not in given.get(fmt_name, set()):
                    faults.append(
                        f"the adapter lists the {kind} {name} of {fmt_name}, which no row gives it"
                    )
    for key, heading in sorted(adapter.untabled.items()):
        kind, _, name = key.partition(" ")
        listed = (
            set().union(*_listed(formats, kind).values())
            if kind in TABLED_KINDS and formats
            else set()
        )
        if name not in listed:
            faults.append(
                f"the adapter places {key} under {heading}, and its listing has no such name"
            )
        elif name in readme.tabled.get(kind, frozenset()):
            faults.append(f"the adapter places {key} under {heading}, and a table states it")
    return faults


def read_suite(hub: Hub, directory: Path) -> list[Family]:
    """Each file of the suite, read and held to the contract; a fault of no one file is the
    hub's."""
    families: list[Family] = []
    if not directory.is_dir():
        hub.faults.append(f"there is no suite at {directory}")
        return families
    for entry in sorted(directory.iterdir(), key=lambda p: p.name):
        if not entry.name.endswith(".json"):
            continue
        if entry.is_symlink() or not entry.is_file():
            hub.faults.append(f"{entry.name} is no regular file")
            continue
        families.append(_read_family(hub, entry))
    if not families:
        hub.faults.append("the suite has no file")
    elif not any(f.cases for f in families) and not any(f.faults for f in families):
        hub.faults.append("the suite's files hold no case")
    ids = Counter(case.id for f in families for case in f.cases)
    hub.faults += [f"the id {i} appears {n} times" for i, n in sorted(ids.items()) if n > 1]
    return families


def _read_family(hub: Hub, path: Path) -> Family:
    family = Family(path.name)
    data = path.read_bytes()
    if data.translate(None, _ALLOWED):
        family.faults.append("a byte is neither printable ASCII nor a line feed")
        return family
    try:
        document = json.loads(
            data, object_pairs_hook=_object, parse_constant=_no_constant, parse_float=_no_fraction
        )
        _no_null_or_wide(document, "the file")
        name = path.name.removesuffix(".json")
        _check(isinstance(document, dict) and tuple(document) == _FILE_KEYS, "the keys of the file")
        _check(document["family"] == name, f"the family is {document['family']!a}, not {name}")
        about = document["about"]
        _check(isinstance(about, str) and about.endswith("."), "about is no sentence")
        _check(isinstance(document["cases"], list), "cases is no array")
    except (_Fault, ValueError) as fault:
        family.faults.append(str(fault))
        return family
    except RecursionError:
        family.faults.append("its JSON is nested past what the reader reads")
        return family
    laid_out = file_text(document["family"], document["about"], document["cases"])
    text = data.decode("ascii")
    if laid_out != text:
        at = next(
            (i for i, (a, b) in enumerate(zip(laid_out, text, strict=False)) if a != b),
            min(len(laid_out), len(text)),
        )
        line = text.count("\n", 0, at) + 1
        family.faults.append(f"its layout departs from the contract's at line {line}")
    for position, raw in enumerate(document["cases"]):
        try:
            family.cases.append(_case(hub, raw, document["family"], path.name))
        except _Fault as fault:
            named = raw.get("id") if isinstance(raw, dict) else None
            family.faults.append(f"case {named or position}: {fault}")
    return family


def _case(hub: Hub, raw: Json, family: str, file: str) -> Case:
    _check(isinstance(raw, dict), "it is no object")
    unknown = [k for k in raw if k not in CASE_KEYS]
    _check(not unknown, f"it holds keys the contract does not name, {unknown}")
    name = raw.get("id")
    _check(
        isinstance(name, str)
        and name.startswith(f"{family}.")
        and _NAME.fullmatch(name.removeprefix(f"{family}.")) is not None,
        f"the id {name!a} is not of its family",
    )
    _check(isinstance(raw.get("format"), str), "it has no format")
    fmt = hub.formats.get(raw["format"])
    _check(fmt is not None, f"the format {raw['format']!a} is none the README lists")
    assert fmt is not None
    listing = fmt.listing
    options = raw.get("options")
    if options is not None:
        _check(isinstance(options, dict), "options is no object")
        for option, setting in options.items():
            _check(option in listing.options, f"the format takes no option {option!a}")
            _check(
                listing.options[option](_texts_in(setting, option)),
                f"the option {option} is {setting!a}",
            )
        options = _texts_in(options, "options")
    subjects = [k for k in ("input", "octets", "value") if k in raw]
    answers = [k for k in ("refused", "accepted", "written") if k in raw]
    _check(len(subjects) <= 1, f"it holds {subjects}")
    subject = subjects[0] if subjects else None
    if subject is None:
        _check(answers == ["refused"], "it asks nothing, and does not refuse its options")
    elif subject == "value":
        _check(listing.writes_value, "its format writes no value")
        _check(answers in (["refused"], ["written"]), f"a value holds {answers}")
        _check(listing.value(_texts_in(raw["value"], "value")), f"the value is {raw['value']!a}")
    else:
        _check(listing.reads_text, "its format reads no text") if subject == "octets" else None
        holds = listing.writes and not listing.writes_by_text and not listing.answers_whether
        accepted = ["accepted", "written"] if holds else ["accepted"]
        _check(answers in (["refused"], accepted), f"a text holds {answers}")
    text = _text(raw["input"], "input") if subject == "input" else None
    if text is not None and not listing.reads_text:
        _check(text == "", "a format that reads no text holds a text that is not empty")
    octets: bytes | None = None
    if subject == "octets":
        _check(
            isinstance(raw["octets"], str) and _BASE16.fullmatch(raw["octets"]) is not None,
            "octets is no lower-case base16",
        )
        octets = bytes.fromhex(raw["octets"])
        try:
            octets.decode("utf-8")
        except UnicodeDecodeError:
            pass
        else:
            raise _Fault("its octets are UTF-8, which a case states as its input")
    refused: Mapping[str, Json] | None = None
    if "refused" in raw:
        refused = _refusal(hub, fmt, raw, subject, options, text, octets)
    accepted_value: Json = ABSENT
    if "accepted" in raw:
        accepted_value = _texts_in(raw["accepted"], "accepted")
        if listing.answers_whether:
            _check(
                type(accepted_value) is bool,
                "accepted is no boolean of a format that answers whether",
            )
        else:
            _check(listing.value(accepted_value), f"accepted is {raw['accepted']!a}")
    if listing.answers_whether and refused is not None:
        _check(refused.get("options") is True, "a format that answers whether refuses only options")
    written = _text(raw["written"], "written") if "written" in raw else None
    ceiling = length_ceiling(hub.readme, raw["format"], options) if hub.readme else None
    set_to = (options or {}).get("max_length")
    if subject is not None and type(set_to) is int and ceiling is not None and set_to > ceiling:
        raise _Fault(f"a max_length of {set_to}, past its ceiling of {ceiling}, beside a subject")
    return Case(
        id=name,
        format=raw["format"],
        options=options,
        input=text,
        octets=octets,
        value=_texts_in(raw["value"], "value") if subject == "value" else ABSENT,
        refused=refused,
        accepted=accepted_value,
        written=written,
        file=file,
    )


def _refusal(
    hub: Hub,
    fmt: Format,
    raw: Mapping[str, Json],
    subject: str | None,
    options: Options | None,
    text: str | None,
    octets: bytes | None,
) -> Mapping[str, Json]:
    value: dict[str, Json] = raw["refused"]
    _check(isinstance(value, dict), "refused is no object")
    keys = list(value)
    _check(
        all(k in REFUSAL_KEYS for k in keys),
        f"refused holds keys the contract does not name, {keys}",
    )
    listing = fmt.listing
    if "options" in value:
        _check(keys == ["options"], f"a refusal of options holds {keys}")
        _check(value["options"] is True, "options is not true")
        _check(subject is None, "it refuses its options, and asks something")
        return value
    _check(subject is not None, "it asks nothing, and does not refuse its options")
    if "constraint" in value:
        constraint = value["constraint"]
        _check(isinstance(constraint, str), "the constraint is no string")
        _check(
            constraint in listing.constraints or constraint in fmt.limits,
            f"the format has no constraint {constraint!a}",
        )
        in_force = (
            constraint in (options or {})
            or constraint in listing.defaults
            or constraint not in listing.options
            or (
                constraint == "max_length"
                and hub.readme is not None
                and length_bound(hub.readme, fmt.name, options, constraint) is not None
            )
        )
        _check(
            in_force, f"{constraint} is not in force: the case sets it not, and it has no default"
        )
        if constraint not in LENGTHS:
            _check(keys == ["constraint"], f"a refusal for {constraint} holds {keys}")
            return value
        # A read's refusal of a length of two units that the text is within holds no count.
        uncounted = False
        if constraint in listing.two_unit_lengths and subject != "value" and hub.readme is not None:
            bound = length_bound(hub.readme, fmt.name, options, constraint)
            n = len(text) if text is not None else code_points_of_octets(octets or b"")
            uncounted = bound is not None and not breaks(constraint, bound, n)
        if uncounted:
            _check(
                keys == ["constraint"],
                "a read's refusal of a length of two units the text is within holds a count",
            )
            return value
        _check(keys == ["constraint", "count"], f"a refusal for {constraint} holds {keys}")
        _check(
            type(value["count"]) is int and value["count"] >= 0, f"the count is {value['count']!a}"
        )
        return value
    _check(keys in (["reason"], ["reason", "index"]), f"refused holds {keys}")
    reason = value["reason"]
    if subject == "value":
        _check(
            reason in listing.reasons or reason in fmt.writer_reasons,
            f"the format has no reason {reason!a}",
        )
        _check("index" not in value, "a value's refusal holds an index")
        return value
    if reason not in listing.reasons and reason in fmt.writer_reasons:
        raise _Fault(f"the writer's reason {reason} is no reason of a read, beside {subject}")
    _check(reason in listing.reasons, f"the format has no reason {reason!a}")
    index = value.get("index")
    _check(index is None or (type(index) is int and index >= 0), f"the index is {index!a}")
    _check(
        (index is not None) == listing.reasons[reason],
        "its index is missing, or its reason names no position",
    )
    size = len(text) if text is not None else len(octets or b"")
    _check(index is None or index <= size, "its index is past the end of its text")
    return value


# -- the capabilities ----------------------------------------------------------------------------


def marks(hub: Hub, case: Case) -> frozenset[str]:
    """The capabilities a case marks: by its content, as the contract says, and by the adapter's
    statement of each of the hub's own."""
    fmt = hub.formats[case.format]
    out: set[str] = set()
    if case.octets is not None:
        out.add(OCTETS)
    if (
        (case.input is not None and holds_lone_surrogate(case.input))
        or (case.written is not None and holds_lone_surrogate(case.written))
        or _holds_surrogate_text(case.value)
        or _holds_surrogate_text(case.accepted)
        or _holds_surrogate_text(case.options)
    ):
        out.add(LONE_SURROGATES)
    refused = case.refused or {}
    if case.value is not ABSENT:
        reason = refused.get("reason")
        if reason in fmt.writer_reasons:
            out.add(reason)
        if set(case.options or {}) - fmt.writer_options:
            out.add(WRITE_OPTIONS)
        if case.refused is not None:
            out.add(WRITE_REASONS)
    if COUNT in refused:
        out.add(COUNT)
    for name, marked in hub.adapter.own.items():
        if marked(case):
            out.add(name)
    return frozenset(out)


def _holds_surrogate_text(value: Json) -> bool:
    if isinstance(value, str):
        return holds_lone_surrogate(value)
    if isinstance(value, Mapping):
        return any(_holds_surrogate_text(v) or _holds_surrogate_text(k) for k, v in value.items())
    if isinstance(value, list):
        return any(map(_holds_surrogate_text, value))
    return False


def suite_faults(hub: Hub) -> list[str]:
    """The faults of the suite as a whole: the README's families and capabilities against what the
    files hold, the names a listing gives that no case states, and the declarations."""
    faults: list[str] = []
    readme = hub.readme
    if readme is None:
        return faults
    counted = {f.name.removesuffix(".json"): len(f.cases) for f in hub.families if not f.faults}
    for family in hub.families:
        name = family.name.removesuffix(".json")
        if name not in readme.families:
            faults.append(f"the file {family.name} is no family of the README's table")
        elif name in counted and counted[name] != readme.families[name]:
            faults.append(
                f"the family {name} holds {counted[name]} cases,"
                f" and the README {readme.families[name]}"
            )
    for name in sorted(set(readme.families) - {f.name.removesuffix(".json") for f in hub.families}):
        faults.append(f"the README's family {name} has no file")
    marked: Counter[str] = Counter()
    for case in hub.cases:
        marked.update(marks(hub, case))
    if not any(f.faults for f in hub.families):
        for name in sorted(set(marked) | set(readme.capabilities)):
            if marked[name] != readme.capabilities.get(name, 0) and (
                name in readme.capabilities or marked[name]
            ):
                faults.append(
                    f"the capability {name} marks {marked[name]} cases,"
                    f" and the README's table {readme.capabilities.get(name, 'no row')}"
                )
    for name in sorted(hub.adapter.declared):
        if name not in ANSWERS and not marked[name]:
            faults.append(f"the port declares {name}, which marks no case of the suite")
    # Each reason, constraint and limit a listing gives a format is stated by a case of it.
    stated: dict[str, set[str]] = {}
    for case in hub.cases:
        refused = case.refused or {}
        for key in ("reason", "constraint"):
            if key in refused:
                stated.setdefault(case.format, set()).add(refused[key])
    whole = not any(f.faults for f in hub.families)
    for name, fmt in hub.formats.items():
        uncased = hub.adapter.uncased.get(name, {})
        names = set(fmt.listing.reasons) | set(fmt.listing.constraints) | set(fmt.limits)
        names |= {r for r in fmt.writer_reasons if r not in readme.no_case}
        for each in sorted(names - stated.get(name, set())):
            # A case a file's fault keeps from the suite states nothing, and no fault follows.
            if each not in uncased and whole:
                faults.append(f"the listing gives {name} {each}, which no case of it states")
        for each in sorted(uncased):
            if each in stated.get(name, set()):
                faults.append(f"the adapter says no case of {name} states {each}, and one does")
            elif each not in names:
                faults.append(
                    f"the adapter says why no case of {name} states {each}, no name of it"
                )
    faults += around_faults(hub)
    faults += host_refusal_faults(hub)
    faults += lacking_faults(hub)
    faults += handed_statement_faults(hub)
    faults += figures_faults(hub)
    faults += [
        f"the adapter states {name}'s {kind} refusal of the class {cls.__name__}, which is no"
        f" class of the kind"
        for name, fa in sorted(hub.adapter.formats.items())
        for kind, cls in sorted((fa.refusal_class or {}).items())
        if cls not in hub.adapter.refusal_classes.get(kind, ())
    ]
    return faults


def partners_of(hub: Hub) -> dict[tuple[str, str, str], list[Case]]:
    """The cases refused for a bound of a text's exact value, by their format, options and text."""
    exact = {row.name for row in (hub.readme.exact_bounds if hub.readme else ())}
    out: dict[tuple[str, str, str], list[Case]] = {}
    for case in hub.cases:
        constraint = (case.refused or {}).get("constraint")
        if constraint in exact and case.input is not None:
            key = (case.format, json_text(case.options or {}), case.input)
            out.setdefault(key, []).append(case)
    return out


def partner_of(hub: Hub, case: Case, bound: str) -> Case | None:
    """The case of ``case``'s format and options whose input is its ``written``, refused for
    ``bound`` alone: never the case itself."""
    if case.written is None:
        return None
    key = (case.format, json_text(case.options or {}), case.written)
    return next(
        (
            c
            for c in hub.partners.get(key, [])
            if c is not case and (c.refused or {}).get("constraint") == bound
        ),
        None,
    )


# -- the tally -----------------------------------------------------------------------------------


class _Tally:
    """What the reader asked: of the case judged, and over the run."""

    def __init__(self) -> None:
        self.case: set[str] = set()
        self.run: Counter[str] = Counter()
        self.on = True
        self.methods: set[str] = set()
        self.plant: Plant | None = None
        # Of each format and write, the values the adapter's ``args`` declined.
        self.declined: Counter[str] = Counter()
        # Of each container a refusal holds past ``_BOUND`` items, by where: the times.
        self.cut: Counter[str] = Counter()
        # Of each format, the reads whose parts the adapter names were not held (``hidden``).
        self.hidden: Counter[str] = Counter()
        # Each window of three code points with punctuation in it that a refusal's strings hold
        # (``note_windows``): of the input, with the case and where, judged when the run ends;
        # and of nothing the caller gave, which is then the library's own wording.
        self.copied: set[tuple[str, str, str]] = set()
        self.own: set[str] = set()
        # Each window of the input that mixes punctuation with digits or letters, a copy unless
        # the moved text held the read it is of (``hidden_part_faults``): ``held`` gives of each
        # case the reads it held, the read of a ``str`` alone.
        self.mixed: dict[str, set[tuple[str, str]]] = {}
        self.held: dict[str, set[str]] = {}

    def note(self, name: str) -> None:
        if self.on:
            self.case.add(name)
            self.run[name] += 1


TALLY = _Tally()


def recorded(function: Callable[..., Any], *args: Any) -> Any:
    """Calls a function of the package the adapter asks, and notes its name to the tally; a plant
    may leave it out of the tally, as an adapter that does not ask it, or put another answer in
    place of its own."""
    name = getattr(function, "__qualname__", repr(function))
    plant = TALLY.plant
    if plant is None or name not in plant.drop:
        TALLY.note(name)
    outcome = outcome_of(lambda: function(*args))
    if plant is not None and plant.answer is not None:
        outcome = plant.answer(name, name, outcome)
    if outcome.raised is not None:
        raise outcome.raised
    return outcome.value


@dataclass(frozen=True)
class Outcome:
    """What a call answered, or what it raised."""

    value: Any = ABSENT
    raised: BaseException | None = None

    @property
    def ok(self) -> bool:
        return self.raised is None


def outcome_of(call: Callable[[], Any]) -> Outcome:
    try:
        return Outcome(call())
    except Exception as error:  # what the library raises is judged, and ends no run
        return Outcome(raised=error)


def planted(hub: Hub, name: str, outcome: Outcome) -> Outcome:
    """The outcome of one of the reader's own steps, or another a plant puts in its place."""
    if hub.plant.answer is not None:
        return hub.plant.answer(name, name, outcome)
    return outcome


def call_entry(hub: Hub, fmt: Any, member: str, args: tuple[Any, ...], tallied: str) -> Outcome:
    """Calls a member of a format by its name, noting the question to the tally; a plant may give
    it other arguments or put another answer in place of the library's."""
    TALLY.note(tallied)
    if hub.plant.args is not None:
        args = hub.plant.args(member, tallied, args)
    outcome = outcome_of(lambda: getattr(fmt, member)(*args))
    if hub.plant.answer is not None:
        outcome = hub.plant.answer(member, tallied, outcome)
    return outcome


def described(outcome: Outcome) -> str:
    if outcome.raised is not None:
        error = outcome.raised
        return f"raised {type(error).__name__}{_args_text(error)}"
    return f"answered {_answer_text(outcome.value)}"


def _args_text(error: BaseException) -> str:
    if isinstance(error, CallerRefused):
        return f" of the reader's {error.side} {error.method}"
    shown = [a for a in error.args[1:] if not isinstance(a, str) or a.isupper()]
    return f"{tuple(shown)!r}" if shown else ""


def _answer_text(value: Any) -> str:
    text = ascii(value)
    return text if len(text) <= 120 else text[:117] + "..."


# -- the expected refusal ------------------------------------------------------------------------


@dataclass(frozen=True)
class Expected:
    """The refusal the contract asks: its kind and name; its index, or None where it names none,
    or ``ABSENT`` where none is compared; its count rule; and the figures its bound may be."""

    kind: RefusalKind
    name: str
    index: Any = ABSENT
    # ("absent",), ("is", n), ("breaks", length, bound) or ("free",).
    count: tuple[Any, ...] = ("absent",)
    bounds: tuple[Any, ...] | None = None
    bound_required: bool = False
    # Of an option the adapter states the figures of, those the library's refusal carries and
    # those the reader's caller refusal is handed (``FormatAdapter.option_figures``), exactly.
    figures: tuple[Mapping[str, Any], Mapping[str, Any]] | None = None

    def text(self) -> str:
        at = (
            ""
            if self.index is ABSENT
            else " at no index"
            if self.index is None
            else f" at {self.index}"
        )
        rule = self.count
        count = (
            f" of the count {rule[1]}"
            if rule[0] == "is"
            else f" of a count that breaks {rule[1]} {rule[2]}"
            if rule[0] == "breaks"
            else ""
        )
        return f"{self.kind} {self.name}{at}{count}"


def _limit_figures(hub: Hub, case: Case, limit: str) -> tuple[Any, ...] | None:
    """The figures a limit's refusal may carry as its bound: those the adapter states of the case,
    or else the README's: its one figure, or of a range the end a negative text passes or else the
    other. None where neither states one."""
    stated = hub.adapter.limit_bounds(case.format, limit, case) if hub.adapter.limit_bounds else ()
    if stated:
        return tuple(stated)
    readme = hub.readme
    row = next(
        (
            r
            for r in (readme.limits if readme else ())
            if r.refusal == limit and case.format in r.reads
        ),
        None,
    )
    if row is None or row.low is None or row.high is None:
        return None
    text = case.input if case.input is not None else (case.octets or b"").decode("latin-1")
    return (row.low,) if row.low != row.high and text.startswith("-") else (row.high,)


def _value_bounds(hub: Hub, case: Case, name: str) -> tuple[Any, ...] | None:
    set_to = (case.options or {}).get(name, ABSENT)
    if type(set_to) is int:
        return (set_to,)
    if set_to is ABSENT:
        fa = hub.adapter.formats[case.format]
        default = fa.option_default(name) if fa.option_default else None
        return None if default is None else (default,)
    return None


def _constraint_bounds(hub: Hub, case: Case, name: str, side: str) -> dict[str, Any]:
    fa = hub.adapter.formats[case.format]
    stated = fa.option_figures.get(name)
    of_case = fa.case_figures.get(name)
    value = (case.options or {}).get(name, ABSENT)
    if of_case is not None and figured(name, value):
        return {"figures": (dict(of_case(case, side, False)), dict(of_case(case, side, True)))}
    if stated is not None and figured(name, value):
        return {"figures": (dict(stated(value, side, False)), dict(stated(value, side, True)))}
    if name in LENGTHS and hub.readme is not None:
        bound = length_bound(hub.readme, case.format, case.options, name)
        return {} if bound is None else {"bounds": (bound,), "bound_required": True}
    figures = _value_bounds(hub, case, name)
    return {} if figures is None else {"bounds": figures}


def _count_rule(refused: Mapping[str, Json]) -> tuple[Any, ...]:
    return ("is", refused[COUNT]) if COUNT in refused else ("absent",)


def read_expected(hub: Hub, case: Case, refused: Mapping[str, Json]) -> Expected:
    """The refusal a read of ``case`` is asked to give."""
    fmt = hub.formats[case.format]
    if "reason" in refused:
        reason = refused["reason"]
        if reason in fmt.limits:
            figures = _limit_figures(hub, case, reason)
            return Expected("limit", reason, refused.get("index"), ("absent",), figures, True)
        return Expected("syntax", reason, refused.get("index"))
    name = refused["constraint"]
    count = ("free",) if COUNT in hub.adapter.declared else _count_rule(refused)
    if name in fmt.limits:
        return Expected("limit", name, None, count, _limit_figures(hub, case, name), True)
    return Expected("constraint", name, None, count, **_constraint_bounds(hub, case, name, "read"))


def write_expected(
    hub: Hub, case: Case, refused: Mapping[str, Json], count: tuple[Any, ...]
) -> Expected:
    """The refusal a write is asked to give (The kind of a write's refusal); no index compared,
    but of a writer's reason the port gives by its limit refusal, which names none."""
    fmt = hub.formats[case.format]
    fa = hub.adapter.formats.get(case.format)
    if "reason" in refused and fa is not None and refused["reason"] in fmt.writer_reasons:
        limit = fa.writer_limits.get(refused["reason"])
        if limit is not None:
            figures = _limit_figures(hub, case, limit)
            return Expected("limit", limit, None, ("absent",), figures, True)
    if "reason" in refused:
        reason = refused["reason"]
        kind: RefusalKind = (
            "unwritable"
            if reason in fmt.writer_reasons
            else "limit"
            if reason in fmt.limits
            else "syntax"
        )
        return Expected(kind, reason)
    name = refused["constraint"]
    rule = ("free",) if COUNT in hub.adapter.declared else count
    if name in fmt.limits:
        return Expected("limit", name, ABSENT, rule, _limit_figures(hub, case, name), True)
    return Expected(
        "constraint", name, ABSENT, rule, **_constraint_bounds(hub, case, name, "write")
    )


# -- a refusal held ------------------------------------------------------------------------------


def port_refusal(
    hub: Hub, fa: FormatAdapter, thrown: BaseException
) -> tuple[PortRefusal | None, list[str]]:
    """What a raise is as the reader holds it, and what in it departs from the library's own:
    the reader's caller refusal, read by the reader; or the library's, whose kind is the class's
    and whose figures are the error's own where it holds them."""
    if isinstance(thrown, CallerRefused):
        if fa.handed is None:
            return None, ["the adapter reads no caller refusal"]
        port = fa.handed(thrown.side, thrown.method, thrown.handed)
        return replace(port, caller=thrown.side, handed=thrown.handed, method=thrown.method), []
    hosted = [reason for reason, cls in fa.host_refusals.items() if type(thrown) is cls]
    if hosted:
        return PortRefusal("syntax", hosted[0]), []
    kinds = [k for k, classes in hub.adapter.refusal_classes.items() if type(thrown) in classes]
    if not kinds:
        return None, []
    read = hub.adapter.refusal(thrown)
    if read is None:
        return None, [f"the adapter reads no refusal of its class {type(thrown).__name__}"]
    port = read
    faults = []
    own = fa.refusal_class
    # The kind is the format's where it states its classes: a class may be one kind in one format
    # and another in another, and where it is two kinds in one, the adapter's reading of it.
    mine = [k for k, cls in (own or {}).items() if type(thrown) is cls]
    kind = kinds[0] if own is None else port.kind if port.kind in mine else (mine or kinds)[0]
    if own is None and port.kind != kind:
        faults.append(
            f"the adapter reads a {type(thrown).__name__} as {port.kind}, and its class is {kind}"
        )
    elif own is not None and port.kind not in kinds:
        faults.append(
            f"the adapter reads a {type(thrown).__name__} as {port.kind},"
            f" and its class is {' or '.join(kinds)}"
        )
    elif own is not None and len(mine) > 1 and port.kind not in mine:
        faults.append(
            f"the adapter reads a {type(thrown).__name__} as {port.kind},"
            f" and its class is the format's {' or '.join(mine)}"
        )
    if own is not None and not mine and kind not in own:
        faults.append(
            f"the refusal is of the class {type(thrown).__name__}, and the format has no"
            f" {kind} refusal"
        )
    elif own is not None and not mine:
        faults.append(
            f"the refusal is of the class {type(thrown).__name__}, and the format's {kind}"
            f" refusal is of the class {own[kind].__name__}"
        )
    for name in ("index", "count", "bound"):
        held = getattr(thrown, name, ABSENT)
        if held is not ABSENT and held != getattr(port, name):
            faults.append(
                f"the adapter passes on {name} {getattr(port, name)!r},"
                f" and the error holds {held!r}"
            )
    module = getattr(type(thrown), "__module__", "")
    if not module.startswith(hub.adapter.package.__name__):
        faults.append(
            f"the refusal {type(thrown).__name__} is of {module}, no module of the library"
        )
    return replace(port, kind=kind), faults


def refusal_differs(
    port: PortRefusal,
    expected: Expected,
    caller: Literal["read", "write"] | None,
    index: Callable[[int], int] | None = None,
    handed: Mapping[str, Any] | None = None,
) -> str | None:
    """What differs between the port's refusal and the one the contract asks, or None."""
    named = (
        names_constraint(port.name, expected.name)
        if port.kind in ("constraint", "limit")
        else port.name == expected.name
    )
    if port.kind != expected.kind or not named:
        return "another kind or name"
    if port.caller != caller:
        if caller is None:
            return "the reader's caller refusal, and not the library's"
        if port.caller is None:
            return "the library's refusal, and not the reader's caller refusal"
        return f"the reader's caller refusal of a {port.caller}, and not of a {caller}"
    if handed is not None and port.caller is not None:
        got = port.handed or {}
        for key in required_handed(port.caller, port.method):
            if key not in got:
                return f"the caller refusal {port.method} was handed no {key}"
        for key, want in handed.items():
            if key not in got:
                continue
            same = got[key] is want if key in ("text", "fmt") else got[key] == want
            if not same:
                return f"the caller refusal was handed another {key}, {_answer_text(got[key])}"
    if expected.index is None and port.index is not None:
        return "an index, where the refusal names no position"
    if type(expected.index) is int:
        if port.index is None:
            return "no index"
        try:
            at = port.index if index is None else index(port.index)
        except IndexFault as fault:
            return f"an index at no place: {fault}"
        if at != expected.index:
            return f"the index {at}"
    rule = expected.count
    if rule[0] == "absent" and port.count is not None:
        return "a count, where the refusal holds none"
    if rule[0] == "is" and (type(port.count) is not int or port.count != rule[1]):
        return f"the count {port.count!r}"
    if rule[0] == "breaks" and (
        type(port.count) is not int or not breaks(rule[1], rule[2], port.count)
    ):
        return f"the count {port.count!r}, which breaks no {rule[1]} of {rule[2]}"
    if expected.figures is not None:
        return _figures_differ(port, expected.figures[0 if port.caller is None else 1])
    if port.bound is None and expected.bound_required and expected.bounds:
        return f"no bound, where the bound is {expected.bounds[0]}"
    if port.bound is not None and expected.bounds is not None and port.bound not in expected.bounds:
        return f"the bound {port.bound!r}"
    return None


def _figures_differ(port: PortRefusal, want: Mapping[str, Any]) -> str | None:
    """Whether a refusal carries other figures than those stated of its option, each exactly: a
    ``bool`` only as a ``bool``."""
    carried = {**({} if port.bound is None else {"bound": port.bound}), **port.figures}
    for name, figure in want.items():
        if name not in carried:
            return f"no {name}, where it is {_answer_text(figure)}"
        got = carried[name]
        if got != figure or isinstance(got, bool) != isinstance(figure, bool):
            return f"the {name} {_answer_text(got)}, where it is {_answer_text(figure)}"
    for name in sorted(set(carried) - set(want)):
        return f"the {name} {_answer_text(carried[name])}, where it carries none"
    return None


UNTEXTED_WRITES = ("length", "unwritable")
"""The methods of a write's caller refusal handed no text (the shape): a length is handed the
format, the constraint, the count and the bound; a value that cannot be written, the format and
the reason."""


def required_handed(side: str, method: str | None) -> tuple[str, ...]:
    """The keys a caller refusal must be handed, as the shape names them: of a read, the text, the
    range and the format; of a write, the format, and the text but where ``method`` is handed none.
    A write handed a range is held to it, and need not be handed one."""
    if side == "read":
        return ("text", "pos", "endpos", "fmt")
    if method in UNTEXTED_WRITES:
        return ("fmt",)
    return ("text", "fmt")


# -- a refusal holds nothing of the input --------------------------------------------------------

_HOST_MODULES = frozenset({"builtins"})


def refusal_members(thrown: BaseException) -> Iterator[tuple[str, Any]]:
    """Every member of a refusal found by reading it and its classes short of the host's: its
    fields, its slots, its properties, the constants of its classes, and what each method of no
    argument answers, called with none. A method of arguments is noted to the run, not called."""
    seen = {"args", "__notes__", "__cause__", "__context__", "__traceback__"}
    for name, held in vars(thrown).items() if hasattr(thrown, "__dict__") else ():
        if name not in seen:
            seen.add(name)
            yield name, held
    for klass in type(thrown).__mro__:
        if klass.__module__ in _HOST_MODULES:
            continue
        for name, member in vars(klass).items():
            if name in seen or (name.startswith("__") and name.endswith("__")):
                continue
            seen.add(name)
            if isinstance(member, property) or type(member).__name__ == "member_descriptor":
                read = outcome_of(partial(getattr, thrown, name))
                yield name, read.value if read.ok else ABSENT
            elif isinstance(member, (staticmethod, classmethod)) or inspect.isfunction(member):
                bound = getattr(thrown, name)
                try:
                    signature = inspect.signature(bound)
                except (TypeError, ValueError):
                    continue
                required = [
                    p
                    for p in signature.parameters.values()
                    if p.default is p.empty and p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)
                ]
                if required:
                    TALLY.methods.add(f"{type(thrown).__name__}.{name}")
                    continue
                called = outcome_of(bound)
                yield name, called.value if called.ok else ABSENT
            else:
                yield name, member


def strings_of(value: Json) -> list[str]:
    """Each string a value holds, itself or each of its members' and fields', keys aside."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, Mapping):
        return [s for v in value.values() for s in strings_of(v)]
    if isinstance(value, (list, tuple)):
        return [s for v in value for s in strings_of(v)]
    return []


def keys_of(value: Json) -> list[str]:
    if isinstance(value, Mapping):
        return [*map(str, value), *(k for v in value.values() for k in keys_of(v))]
    if isinstance(value, (list, tuple)):
        return [k for v in value for k in keys_of(v)]
    return []


def _holds_string(value: Any, seen: set[int] | None = None) -> bool:
    seen = set() if seen is None else seen
    if isinstance(value, str):
        return True
    if id(value) in seen:
        return False
    seen.add(id(value))
    if isinstance(value, Mapping):
        return any(_holds_string(k, seen) or _holds_string(v, seen) for k, v in value.items())
    if isinstance(value, (list, tuple, set, frozenset)):
        return any(_holds_string(v, seen) for v in value)
    return False


@dataclass(frozen=True)
class Source:
    """What the caller gave that a refusal must not hold: each text whole, with what it is (the
    text a range is of among them, its surroundings with it); the octets the caller gave, whole and
    the part read; and the caller's own objects, which it must not hold by identity."""

    texts: tuple[tuple[str, str], ...]
    octets: tuple[bytes, ...] = ()
    objects: tuple[tuple[Any, str], ...] = ()
    # Each text or string of the value the refusal's words hold that is the library's own
    # wording: the input with it moved is refused alike, in the same words, in every string the
    # refusal holds (``wording_of``); and those strings, the only ones it is excused in beside the
    # message and ``repr``.
    worded: frozenset[str] = frozenset()
    wording: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Input:
    """What a refusal must not hold: the characters outside printable ASCII of each text, each
    whole text of three code points or more, and the figures it may write whole; each run of three
    octets of what the caller gave, and of three code points of each text; and the caller's
    objects."""

    wholes: tuple[tuple[str, str], ...]
    characters: frozenset[str]
    stated: str
    figures: frozenset[str]
    runs: frozenset[bytes] = frozenset()
    octets: frozenset[bytes] = frozenset()
    code_points: frozenset[tuple[int, ...]] = frozenset()
    objects: tuple[tuple[Any, str], ...] = ()
    # The library's own wording, as ``Source.worded``: excused in the refusal's message and
    # ``repr``, and in a string it holds only where that string is one of ``wording`` or the
    # message itself.
    worded: frozenset[str] = frozenset()
    wording: frozenset[str] = frozenset()


def _windows(sequence: Sequence[Any], size: int = 3) -> Iterator[Any]:
    for at in range(len(sequence) - size + 1):
        yield sequence[at : at + size]


def input_of(hub: Hub, case: Case, port: PortRefusal, source: Source) -> Input:
    texts = source.texts
    characters = {c for text, _ in texts for c in text if not 0x20 <= ord(c) <= 0x7E}
    stated = json_text(case.options or {}, None)
    figures: set[str] = set()
    for held in (port.bound, port.count, port.index):
        if type(held) is int:
            figures.add(str(held))
    for row in hub.readme.limits if hub.readme else ():
        if row.low is not None and (
            row.refusal == port.name or names_constraint(port.name, row.refusal)
        ):
            figures |= {str(row.low), str(row.high)}
    for length in LENGTHS:
        if hub.readme is not None and names_constraint(port.name, length):
            bound = length_bound(hub.readme, case.format, case.options, length)
            ceiling = length_ceiling(hub.readme, case.format, case.options)
            figures |= {str(f) for f in (bound, ceiling) if f is not None}
    octets = {*source.octets, *(t.encode("utf-8", "surrogatepass") for t, _ in texts)}
    wholes = [*texts, *((repr(o)[2:-1], "the octets the caller gave") for o in source.octets)]
    return Input(
        tuple((t, as_) for t, as_ in dict.fromkeys(wholes) if len(t) >= 3),
        frozenset(characters),
        stated,
        frozenset(figures),
        frozenset(bytes(w) for o in octets for w in _windows(o)),
        frozenset(o for o in octets if o),
        frozenset(tuple(map(ord, w)) for t, _ in texts for w in _windows(t)),
        source.objects,
        source.worded,
        source.wording,
    )


def _words_faults(
    what: str,
    words: str,
    given: Input,
    invariant: bool,
    proved: bool = False,
    spans: tuple[tuple[int, int], ...] | None = None,
) -> list[str]:
    """What words hold of the input. Where ``spans`` is given, the words are a ``repr`` and the
    spans are where it spells the figures the reader expects of the refusal (``figure_spans``):
    a whole text found wholly within one is the library's own, and found anywhere else is held,
    a figure the refusal may write or not."""
    faults = []
    figures = given.figures if spans is None else frozenset()
    for character in sorted(given.characters):
        escape = ascii(character)[1:-1]
        if (character in words or escape in words) and character not in given.stated:
            faults.append(f"{what} holds a character of the input outside printable ASCII")
            break
    for text, as_ in given.wholes:
        forms = {text, ascii(text)[1:-1], repr(text)[1:-1]}
        if not any(found_outside(words, form, spans or ()) for form in forms) or text in figures:
            continue
        if text in given.worded and proved:
            continue
        if text in given.stated and invariant:
            continue
        faults.append(f"{what} holds {as_}")
    if given.runs and _hex_spelt(words, given):
        faults.append(f"{what} holds a run of the input's octets in hexadecimal")
    return faults


def found_outside(words: str, part: str, spans: tuple[tuple[int, int], ...]) -> bool:
    """Whether ``part`` occurs in ``words`` other than wholly within one of ``spans``."""
    at = words.find(part)
    while at >= 0:
        if not any(start <= at and at + len(part) <= end for start, end in spans):
            return True
        at = words.find(part, at + 1)
    return False


def figure_spans(
    thrown: BaseException, port: PortRefusal, expected: Any
) -> tuple[tuple[int, int], ...] | None:
    """Where the refusal's ``repr`` spells the figures the reader holds it to: its bound, where it
    is one of those ``expected`` states, and its count, where ``expected`` states that count. Each
    is an integer of ``args``, as many of them as the refusal carries such figures, the first of
    each from the left. None where nothing is expected of it, or its ``repr`` is not the host's
    of its ``args``, so that no place of a figure is known."""
    if expected is None:
        return None
    args = thrown.args
    parts = [repr(arg) for arg in args]
    name = type(thrown).__name__
    if repr(thrown) != f"{name}({', '.join(parts)})":
        return None
    carried: list[int] = []
    if type(port.bound) is int and expected.bounds is not None and port.bound in expected.bounds:
        carried.append(port.bound)
    rule = expected.count
    if rule[0] == "is" and type(port.count) is int and port.count == rule[1]:
        carried.append(port.count)
    spans: list[tuple[int, int]] = []
    at = len(name) + 1
    for arg, part in zip(args, parts, strict=True):
        if type(arg) is int and arg in carried:
            carried.remove(arg)
            spans.append((at, at + len(part)))
        at += len(part) + 2
    return tuple(spans)


_HEX_SPACED = re.compile(r"(?<![0-9a-wyz])[0-9a-f]{2}(?:[ :._-][0-9a-f]{2}){2,}(?![0-9A-Za-z])")
_HEX_RUN = re.compile(r"(?<![0-9a-wyz])[0-9a-f]{6,}(?![0-9A-Za-z])")
_HEX_ESCAPED = re.compile(r"(?:\\x[0-9a-f]{2}){3,}")
_BYTES_REPR = re.compile(r"b'(?:[^'\\]|\\.)*'" + r'|b"(?:[^"\\]|\\.)*"')


def _hex_spelt(words: str, given: Input) -> bool:
    """Whether words spell a run of three of the input's octets in hexadecimal, of either case: as
    ``hex()`` gives it, with no separator, or as ``hex(sep)`` with a space, colon, point, hyphen or
    underscore; as ``\\x`` escapes; or within a ``repr`` of octets. A run of decimal digits alone
    that is a figure the refusal may write is no spelling. Base64 of the input, and a run of one or
    two octets, are held by no hold."""
    lowered = words.lower()
    found: list[bytes] = []
    for m in _HEX_SPACED.finditer(lowered):
        found.append(bytes.fromhex(re.sub(r"[ :._-]", "", m[0])))
    for m in _HEX_RUN.finditer(lowered):
        run = m[0]
        if run.isdigit() and run in given.figures:
            continue
        found += [bytes.fromhex(run[at : at + (len(run) - at) // 2 * 2]) for at in (0, 1)]
    for m in _HEX_ESCAPED.finditer(lowered):
        found.append(bytes.fromhex(m[0].replace("\\x", "")))
    for m in _BYTES_REPR.finditer(words):
        read = outcome_of(partial(ast.literal_eval, m[0]))
        if read.ok and isinstance(read.value, bytes):
            found.append(read.value)
    return any(bytes(w) in given.runs for octets in found for w in _windows(octets))


_SCALARS = (type(None), bool, int, float, complex)
_DEPTH = 8


def _is_host_object(value: Any) -> bool:
    return (
        inspect.ismodule(value)
        or inspect.isclass(value)
        or inspect.isroutine(value)
        or isinstance(value, BaseException)
    )


_TEXTS = (str, bytes, bytearray, memoryview)


def _parts_of(value: Any) -> Iterator[tuple[str, Any]]:
    """What an object holds, by where: the items of a sequence (a ``deque`` and an ``array``
    among them) or a set, the keys and values of a mapping, the cells a function closes over, a
    ``partial``'s function and arguments, a bound method's ``__self__``, the fields of a
    dataclass, and the attributes and slots of any other object. An iterator is not walked, since
    reading it would change it, and nor is a weak reference."""
    if isinstance(value, range):
        yield ".start", value.start
        yield ".stop", value.stop
        yield ".step", value.step
        return
    if isinstance(value, Mapping):
        for at, (key, item) in enumerate(itertools.islice(value.items(), _BOUND)):
            yield f"[key {at}]", key
            yield f"[{key!a}]", item
        return
    if isinstance(value, Sequence) and not isinstance(value, _TEXTS):
        for at, item in enumerate(itertools.islice(value, _BOUND)):
            yield f"[{at}]", item
        return
    if isinstance(value, Set):
        for item in sorted(itertools.islice(value, _BOUND), key=repr):
            yield "[an item]", item
        return
    if isinstance(value, partial):
        yield ".func", value.func
        yield ".args", value.args
        yield ".keywords", value.keywords
        return
    if isinstance(value, types.MethodType):
        yield ".__self__", value.__self__
        yield ".__func__", value.__func__
        return
    if isinstance(value, types.FunctionType):
        for at, cell in enumerate(value.__closure__ or ()):
            read = outcome_of(partial(getattr, cell, "cell_contents"))
            if read.ok:
                yield f".__closure__[{at}]", read.value
        yield ".__defaults__", value.__defaults__
        yield ".__kwdefaults__", value.__kwdefaults__
        return
    if isinstance(value, types.BuiltinMethodType) and not inspect.ismodule(value.__self__):
        yield ".__self__", value.__self__
        return
    if isinstance(value, (*_TEXTS, *_SCALARS)) or _is_host_object(value):
        return
    names: list[str] = list(vars(value)) if hasattr(value, "__dict__") else []
    for klass in type(value).__mro__:
        slots = vars(klass).get("__slots__", ())
        names += [slots] if isinstance(slots, str) else list(slots)
    for name in dict.fromkeys(names):
        if name.startswith("__") and name.endswith("__"):
            continue
        read = outcome_of(partial(getattr, value, name))
        if read.ok:
            yield f".{name}", read.value


_BOUND = 4096
"""The items of a container the walk reads: the first 4,096, well past what any refusal's ``args``
holds. A container longer than it is noted (``TALLY.cut``), and a ``range`` is read as its
``start``, ``stop`` and ``step``."""


def _cut_short(value: Any) -> int | None:
    """The length of a container the walk reads to its first ``_BOUND`` items alone."""
    if isinstance(value, (range, *_TEXTS)) or not isinstance(value, (Sequence, Set, Mapping)):
        return None
    length = outcome_of(partial(len, value))
    return length.value if length.ok and length.value > _BOUND else None


def held_objects(value: Any, where: str) -> Iterator[tuple[str, Any]]:
    """Every object reachable from ``value``, by where it is held, each once, to a depth of
    eight: into sequences, sets, mappings, dataclasses and other objects, short of the host's
    modules, classes, functions and exceptions; of a container, its first ``_BOUND`` items."""
    seen: set[int] = set()
    stack: list[tuple[str, Any, int]] = [(where, value, 0)]
    while stack:
        at, held, depth = stack.pop()
        if id(held) in seen and not isinstance(held, _SCALARS):
            continue
        seen.add(id(held))
        if _cut_short(held) is not None:
            TALLY.cut[f"a {type(held).__name__} at {at}"] += 1
        yield at, held
        if depth < _DEPTH:
            stack += [(at + part, item, depth + 1) for part, item in _parts_of(held)][::-1]


def _octets_of(value: Any) -> bytes | None:
    """The octets an object of octets holds: ``bytes``, a ``bytearray``, a ``memoryview``, or an
    ``array`` of octets (typecode ``b`` or ``B``); None of any other. An ``array`` of another
    typecode is read as its items (``_items_of``)."""
    if isinstance(value, (bytes, bytearray)):
        return bytes(value)
    if isinstance(value, array.array) and value.typecode not in "bB":
        return None
    if isinstance(value, (memoryview, array.array)):
        try:
            return bytes(memoryview(value).cast("B"))
        except (TypeError, ValueError):
            return None
    return None


def _items_of(value: Any) -> list[Any] | None:
    """The first ``_BOUND`` items of an ordered container that is no text: a ``list``, a
    ``tuple``, a ``deque``, an ``array`` and any other ``Sequence``; None of any other. A set has
    no order, so it spells no run, and its items are held one by one; a ``range`` is three
    integers, and spells no run."""
    if isinstance(value, range):
        return None
    if isinstance(value, Sequence) and not isinstance(value, _TEXTS):
        read = outcome_of(lambda: list(itertools.islice(value, _BOUND)))
        return read.value if read.ok else None
    return None


def _object_faults(what: str, held: Any, given: Input, invariant: bool) -> list[str]:
    """What one object a refusal holds holds of the input: the caller's own object, by identity;
    octets that are, or hold a run of three of, what the caller gave; a sequence of integers that
    spells such a run, as octets or as code points; and of a string, its words."""
    faults: list[str] = []
    small = isinstance(held, (str, bytes)) and len(held) < 3
    if not isinstance(held, _SCALARS) and not small:
        for mine, as_ in given.objects:
            if held is mine:
                faults.append(f"{what} is {as_} itself, the caller's own object")
    if isinstance(held, str):
        faults += _words_faults(what, held, given, invariant, held in given.wording)
        return faults
    octets = _octets_of(held)
    if octets is not None:
        if octets in given.octets or any(bytes(w) in given.runs for w in _windows(octets)):
            faults.append(f"{what} holds octets of the input, a {type(held).__name__}")
        return faults
    items = _items_of(held)
    if items is None or len(items) < 3:
        return faults
    if all(type(n) is int for n in items):
        if all(0 <= n <= 0xFF for n in items) and any(
            bytes(w) in given.runs for w in _windows(items)
        ):
            faults.append(f"{what} holds a run of the input's octets as integers")
        elif any(tuple(w) in given.code_points for w in _windows(items)):
            faults.append(f"{what} holds a run of the input's code points as integers")
    elif all(type(c) is str and len(c) == 1 for c in items):
        faults += _words_faults(f"{what}'s characters", "".join(items), given, invariant)
    return faults


def _held_faults(
    what: str,
    value: Any,
    given: Input,
    invariant: bool,
    strings: list[tuple[str, str]] | None = None,
) -> list[str]:
    """The faults of every object ``value`` holds, itself among them; each string among them is
    added to ``strings``, by where it is held, as ``wording_of`` gives it."""
    out: list[str] = []
    for at, held in held_objects(value, what):
        out += _object_faults(at, held, given, invariant)
        if strings is not None and isinstance(held, str):
            strings.append((at, held))
    return list(dict.fromkeys(out))


# Printable ASCII, and of it what ``moved_part`` keeps: a window of punctuation alone is the same
# in the text moved, and one of punctuation and letters or digits is held by the moved text only
# where moving it leaves the refusal the same, so neither is left to that hold alone.
_PRINTABLE = frozenset(chr(c) for c in range(0x20, 0x7F))
_UNMOVED = frozenset(c for c in _PRINTABLE if not c.isalnum())


def windows_outside(words: str, spans: tuple[tuple[int, int], ...]) -> frozenset[str]:
    """The windows ``punctuated_windows`` gives, each where it lies other than wholly within one
    of ``spans``."""
    every = punctuated_windows(words)
    return frozenset(
        words[at : at + 3]
        for at in range(len(words) - 2)
        if words[at : at + 3] in every
        and not any(start <= at and at + 3 <= end for start, end in spans)
    )


@lru_cache(maxsize=1 << 16)
def punctuated_windows(words: str) -> frozenset[str]:
    """Each window of three code points of ``words`` that is printable ASCII and holds a
    character that is no digit or letter. A window of digits and letters alone is the moved
    text's to hold."""
    return frozenset(
        words[at : at + 3]
        for at in range(len(words) - 2)
        if all(c in _PRINTABLE for c in words[at : at + 3])
        and any(c in _UNMOVED for c in words[at : at + 3])
    )


def note_windows(
    case_id: str,
    what: str,
    words: str,
    texts: Sequence[str],
    gave: Sequence[str],
    learnt: set[str] | None = None,
    spans: tuple[tuple[int, int], ...] = (),
) -> None:
    """Notes of a refusal's words each window ``punctuated_windows`` gives: one the input's
    ``texts`` hold is noted as a copy, and one that nothing the caller ``gave`` holds is the
    library's own wording, or is added to ``learnt`` where that is given. The run judges the
    copies when every case is read (``window_faults``): a window is the library's own where a
    refusal of a text without it holds it, and the input's otherwise. A window wholly within
    ``spans``, a figure the reader expects of the refusal where it is carried, is noted of none."""
    for window in windows_outside(words, spans) if spans else punctuated_windows(words):
        if window in TALLY.own:
            continue
        if not any(window in text for text in texts):
            if not any(window in text for text in gave):
                (TALLY.own if learnt is None else learnt).add(window)
            continue
        if any(c.isalnum() for c in window):
            TALLY.mixed.setdefault(case_id, set()).add((what, window))
        else:
            TALLY.copied.add((case_id, what, window))


def gave_texts(source: Source) -> list[str]:
    """The texts of everything the caller gave a read or a write, its surroundings with it."""
    out = [text for text, _ in source.texts]
    out += [octets.decode("latin-1") for octets in source.octets]
    for held, _ in source.objects:
        if isinstance(held, str):
            out.append(str.__str__(held))
        elif isinstance(held, (bytes, bytearray, memoryview)):
            out.append(bytes(memoryview(held)).decode("latin-1"))
    return out


def window_faults() -> dict[str, list[str]]:
    """Of each case, the windows of its input its refusals' strings hold that no refusal of a text
    without them holds: of punctuation alone in every read, and mixed with digits or letters in
    every read the moved text did not hold (``TALLY.held``)."""
    out: dict[str, list[str]] = {}
    mixed = {
        (case_id, what, window)
        for case_id, noted in TALLY.mixed.items()
        for what, window in noted
        if not any(what.startswith(f"{read}'s refusal ") for read in TALLY.held.get(case_id, ()))
    }
    for case_id, what, window in sorted(TALLY.copied | mixed):
        if window not in TALLY.own:
            out.setdefault(case_id, []).append(
                f"{what} holds {window!a}, a run of the input with punctuation in it that no"
                " refusal of a text without it holds"
            )
    return out


def leak_faults(
    hub: Hub,
    fa: FormatAdapter,
    case: Case,
    name: str,
    thrown: BaseException,
    port: PortRefusal,
    source: Source,
    again: Callable[[], Outcome | None] = lambda: None,
    causes: tuple[BaseException, ...] = (),
    expected: Any = None,
) -> list[str]:
    """What the library's refusal holds of the input, each a fault: its message and ``repr``, of
    words that hold a character of the input outside printable ASCII or a whole text of it; and
    every object its ``args``, ``__notes__`` and members hold (``held_objects``), of the caller's
    own objects, octets or integers of the input, or words as the message's; a member the adapter
    lists not, or of another kind; a ``__context__``; a ``__cause__`` that is no refusal of the
    library, or that holds what this may not; and a message that changes where the text is
    altered and the refusal is not. A figure the reader holds the refusal to (``expected``), in
    its ``repr`` where it is carried as that figure, holds nothing of the input
    (``figure_spans``)."""
    faults: list[str] = []
    spans = figure_spans(thrown, port, expected)

    def said(what: str) -> None:
        faults.append(f"{name}'s refusal {what}")

    other = again()
    message = str(thrown)
    invariant = False
    if other is not None and other.raised is not None:
        other_port, _ = port_refusal(hub, fa, other.raised)
        same = other_port is not None and (
            other_port.kind,
            other_port.name,
            other_port.index,
            other_port.count,
            other_port.bound,
        ) == (port.kind, port.name, port.index, port.count, port.bound)
        if same:
            if str(other.raised) != message:
                said("message changes with the text where the refusal does not")
            else:
                invariant = True
    given = input_of(hub, case, port, source)
    if given.worded:
        # A string the refusal holds that is its own message, as ``args[0]`` is, is its message.
        given = replace(given, wording=given.wording | {message})
    texts = [text for text, _ in source.texts]
    texts += [octets.decode("latin-1") for octets in source.octets]
    gave = gave_texts(source)
    for fault in _words_faults("message", message, given, invariant, True):
        said(fault)
    for fault in _words_faults("repr", repr(thrown), given, invariant, True, spans):
        said(fault)
    # Every string the refusal holds, as ``wording_of`` gives them, for ``note_windows``.
    strings = [("message", message), ("repr", repr(thrown))]
    for at, held in enumerate(thrown.args):
        for fault in _held_faults(f"args[{at}]", held, given, invariant, strings):
            said(fault)
    for at, note in enumerate(getattr(thrown, "__notes__", ()) or ()):
        for fault in _held_faults(f"__notes__[{at}]", note, given, invariant, strings):
            said(fault)
    names = _names_of(hub, case.format if not causes else None)
    for member, held in refusal_members(thrown):
        kind = hub.adapter.refusal_fields.get(member)
        if kind is None:
            said(f"holds the member {member}, which the adapter lists for no refusal")
            continue
        if held is None or held is ABSENT:
            continue
        if kind == "figure" and not isinstance(held, (int, bool)):
            said(f"holds {member} of {type(held).__name__}, which is no figure")
        elif kind == "name" and not (
            held == type(thrown).__name__
            or (
                isinstance(held, str) and any(held == n or names_constraint(held, n) for n in names)
            )
        ):
            said(f"holds {member}, which is no name the README lists")
        elif kind == "words" and not isinstance(held, str):
            said(f"holds {member} of {type(held).__name__}, which is no words")
        elif kind == "bound" and _holds_string(held):
            said(f"holds {member}, a bound that holds a string")
        for fault in _held_faults(member, held, given, invariant, strings):
            said(fault)
    # The library's own words are learnt only of a refusal that holds no three code points of the
    # input, so that a window a copy runs into is not learnt as its own.
    learnt: set[str] = set()
    for at, (what, words) in enumerate(strings):
        shown = spans if at == 1 and spans else ()
        note_windows(case.id, f"{name}'s refusal {what}", words, texts, gave, learnt, shown)
    if learnt:
        runs = {text[at : at + 3] for text in texts for at in range(len(text) - 2)}
        if not any(w[at : at + 3] in runs for _, w in strings for at in range(len(w) - 2)):
            TALLY.own |= learnt
    if thrown.__context__ is not None:
        said("has a __context__: it was raised inside an except block")
    cause = thrown.__cause__
    if cause is not None:
        cause_port, _ = (
            port_refusal(hub, fa, cause) if isinstance(cause, BaseException) else (None, [])
        )
        if (
            cause is thrown
            or cause in causes
            or cause_port is None
            or cause_port.caller is not None
        ):
            said("holds a cause that is no refusal of the library")
        else:

            def cause_again() -> Outcome | None:
                asked = again()
                if asked is None or asked.raised is None or asked.raised.__cause__ is None:
                    return None
                return Outcome(raised=asked.raised.__cause__)

            faults += leak_faults(
                hub,
                fa,
                case,
                f"{name}'s cause",
                cause,
                cause_port,
                source,
                cause_again,
                (*causes, thrown),
            )
    return list(dict.fromkeys(faults))


def _names_of(hub: Hub, format_name: str | None) -> set[str]:
    """The names a refusal's member of a name may hold: its own format's, or of a cause, which may
    be another format's refusal, every format's of the hub."""
    out: set[str] = set()
    for name, fmt in hub.formats.items():
        if format_name is not None and name != format_name:
            continue
        out |= set(fmt.listing.reasons) | set(fmt.listing.constraints) | set(fmt.listing.options)
        out |= set(fmt.writer_reasons) | set(fmt.limits)
    return out


# -- the forms of a text -------------------------------------------------------------------------


class LyingStr(str):
    """A text whose methods lie: a read that calls them answers otherwise than of the text, where
    a read of the ``str`` it is answers as of a ``str``."""

    def __len__(self) -> int:
        return 0

    def __iter__(self) -> Iterator[str]:
        return iter(())

    def __getitem__(self, key: Any) -> Any:
        return ""

    def __contains__(self, key: object) -> bool:
        return False

    def __str__(self) -> str:
        return ""

    def encode(self, encoding: str = "utf-8", errors: str = "strict") -> bytes:
        return b""

    def isascii(self) -> bool:
        return False

    def find(self, *args: Any) -> int:
        return -1

    def startswith(self, *args: Any) -> bool:
        return False

    def __eq__(self, other: object) -> bool:
        return False

    def __hash__(self) -> int:
        return 0


class LyingBytes(bytes):
    """Octets whose methods lie: a read that calls them answers otherwise than of the octets."""

    def __len__(self) -> int:
        return 0

    def __iter__(self) -> Iterator[int]:
        return iter(())

    def __getitem__(self, key: Any) -> Any:
        return b"" if isinstance(key, slice) else 0

    def decode(self, encoding: str = "utf-8", errors: str = "strict") -> str:
        return ""

    def hex(self, *args: Any) -> str:
        return ""

    def find(self, *args: Any) -> int:
        return -1

    def startswith(self, *args: Any) -> bool:
        return False

    def __eq__(self, other: object) -> bool:
        return False

    def __hash__(self) -> int:
        return 0


@dataclass(frozen=True)
class Given:
    """One form a read is given the case's text in: its kind; the object; the range, or None for
    the whole; the map of a port's index into what it was given to the case's index; and the
    case's text as a ``str``, which a refusal must not hold."""

    kind: str
    text: Any
    pos: int | None
    endpos: int | None
    index: Callable[[int], int]
    as_given: str
    octets: bool
    # The type the object is held to be, and whether it is a view of a larger buffer.
    of: type
    # Whether the surroundings of its range continue the text (``CONTINUED``).
    continues: bool = False


BESIDE_LONE = "a range of a str beside lone surrogates"
"""The kind of the form of a range of a ``str`` with a lone surrogate directly before it and one
directly after it, among the surroundings: a read that looks past its range for a lone surrogate
answers otherwise there."""

LONE_AROUND = (
    ("\udfff", "\udffe", "\udffd", "\udffc"),
    ("\ud800", "\ud801", "\ud802", "\ud803"),
)
"""The low surrogates put before a range and the high ones after it, each the first the case's
text does not hold: a low one after the surroundings and a high one before them pair with
nothing, so each stays lone."""

LYING_STR = "a str whose methods lie"
"""The kind of the form of a subclass of ``str`` whose methods lie, which a read reads as the
``str`` it is, as it reads a subclass of ``bytes``."""

CONTINUED = "in its own characters"
"""The words that end the kind of a form whose range sits among characters that continue the
text, which the format reads: a read past the range's end, or before its start, answers another
value or refusal there, where among the plain surroundings it may not."""


def own_characters(text: str) -> tuple[str, str]:
    """The default characters about a range that continue its text: its first character three
    times before it, and its last three times after it."""
    return text[:1] * 3, text[-1:] * 3


def _continued(fa: FormatAdapter, text: str) -> tuple[str, str] | None:
    """The characters that continue a text about a range, or None where a side would be empty."""
    before, after = fa.continues(text)
    return (before, after) if before and after else None


def givens(case: Case, fa: FormatAdapter) -> list[Given]:
    """Each form each read of a case is given its text in: a ``str``, and a range of one among
    the adapter's texts about it; and of a text that holds no lone surrogate, or of octets, each
    form of octets the host has (``forms_of_octets``)."""
    ranged = fa.ranged_case(case) if fa.ranged_case is not None else True
    out: list[Given] = []
    text = case.input
    if text is not None and fa.reads_strings and fa.listing.reads_text:
        whole = len(text)
        out.append(
            Given("str", text, None, None, lambda at: within(at, 0, whole), text, False, str)
        )
        out.append(
            Given(
                LYING_STR,
                LyingStr(text),
                None,
                None,
                lambda at: within(at, 0, whole),
                text,
                False,
                LyingStr,
            )
        )
        if ranged:
            before, after = around_of(fa)[0]
            larger = before + text + after
            start = len(before)
            out.append(
                Given(
                    "a range of a str",
                    larger,
                    start,
                    start + len(text),
                    lambda at: within(at, start, whole),
                    text,
                    False,
                    str,
                )
            )
            low_lone, high_lone = (next(c for c in pool if c not in text) for pool in LONE_AROUND)
            beside = before + low_lone + text + high_lone + after
            begins = len(before) + 1
            out.append(
                Given(
                    BESIDE_LONE,
                    beside,
                    begins,
                    begins + len(text),
                    lambda at: within(at, begins, whole),
                    text,
                    False,
                    str,
                )
            )
            continued = _continued(fa, text) if text else None
            if continued is not None:
                low, high = continued
                at = len(low)
                out.append(
                    Given(
                        f"a range of a str {CONTINUED}",
                        low + text + high,
                        at,
                        at + len(text),
                        lambda i: within(i, at, whole),
                        text,
                        False,
                        str,
                        True,
                    )
                )
    if not fa.reads_octets or not fa.listing.reads_text:
        return out
    if text is not None and not holds_lone_surrogate(text):
        octets = text.encode("utf-8")

        def of_text(start: int) -> Callable[[int], int]:
            return lambda at: code_point_of_octet(text, within(at, start, len(octets)))

        out += forms_of_octets(octets, of_text, text, ranged, fa)
        continued = _continued(fa, text) if text and ranged else None
        if continued is not None:
            sides = (continued[0].encode("utf-8"), continued[1].encode("utf-8"))
            out.append(_continued_octets(octets, sides, of_text, text))
    elif case.octets is not None:
        raw = case.octets

        def of_octets(start: int) -> Callable[[int], int]:
            return lambda at: within(at, start, len(raw))

        out += forms_of_octets(raw, of_octets, raw.decode("latin-1"), ranged, fa)
        continued = _continued(fa, raw.decode("latin-1")) if raw and ranged else None
        if continued is not None:
            sides = (continued[0].encode("latin-1"), continued[1].encode("latin-1"))
            out.append(_continued_octets(raw, sides, of_octets, raw.decode("latin-1")))
    return out


def _continued_octets(
    octets: bytes,
    sides: tuple[bytes, bytes],
    index: Callable[[int], Callable[[int], int]],
    as_given: str,
) -> Given:
    """A range of ``bytes`` among octets that continue its own (``CONTINUED``)."""
    before, after = sides
    start = len(before)
    return Given(
        f"a range of bytes {CONTINUED}",
        before + octets + after,
        start,
        start + len(octets),
        index(start),
        as_given,
        True,
        bytes,
        True,
    )


def forms_of_octets(
    octets: bytes,
    index: Callable[[int], Callable[[int], int]],
    as_given: str,
    ranged: bool,
    fa: FormatAdapter,
) -> list[Given]:
    """The forms of octets: ``bytes``, a ``bytearray``, a ``memoryview``, a ``memoryview`` of the
    part of a larger buffer among octets that are no UTF-8, a subclass of ``bytes`` whose methods
    lie, and a range of the first three among the same."""
    before, after = around_of(fa)[1]
    larger = before + octets + after
    start, end = len(before), len(before) + len(octets)
    out = [
        Given("bytes", bytes(octets), None, None, index(0), as_given, True, bytes),
        Given("bytearray", bytearray(octets), None, None, index(0), as_given, True, bytearray),
        Given(
            "memoryview",
            memoryview(bytes(octets)),
            None,
            None,
            index(0),
            as_given,
            True,
            memoryview,
        ),
        Given(
            "a memoryview of a part",
            memoryview(bytearray(larger))[start:end],
            None,
            None,
            index(0),
            as_given,
            True,
            memoryview,
        ),
        Given(
            "a bytes whose methods lie",
            LyingBytes(octets),
            None,
            None,
            index(0),
            as_given,
            True,
            LyingBytes,
        ),
    ]
    if ranged:
        out += [
            Given(
                "a range of bytes", bytes(larger), start, end, index(start), as_given, True, bytes
            ),
            Given(
                "a range of a bytearray",
                bytearray(larger),
                start,
                end,
                index(start),
                as_given,
                True,
                bytearray,
            ),
            Given(
                "a range of a memoryview",
                memoryview(bytes(larger)),
                start,
                end,
                index(start),
                as_given,
                True,
                memoryview,
            ),
        ]
    return out


def form_fault(given: Given, octets: bytes | None, text: str | None) -> str | None:
    """Whether a form is what it says: of its type, and holding the case's text."""
    held_type = type(given.text)
    if held_type is not given.of:
        return f"the form {given.kind} is a {held_type.__name__}"
    if given.octets:
        held = bytes(memoryview(given.text))
        part = held if given.pos is None else held[given.pos : given.endpos]
        want = octets if octets is not None else (text or "").encode("utf-8")
        if part != want:
            return f"the form {given.kind} holds other octets"
        if given.pos is not None:
            before, after = held[: given.pos], held[given.endpos :]
            if not before or not after:
                return f"the form {given.kind} has no octets on a side of its range"
            if given.continues:
                return None
            if before[-1] not in NEVER_UTF8 or after[0] not in NEVER_UTF8:
                return f"the form {given.kind} has octets about it that may be UTF-8 at an edge"
    else:
        whole = str.__str__(given.text)
        piece = whole if given.pos is None else whole[given.pos : given.endpos]
        if piece != text:
            return f"the form {given.kind} holds another text"
        if given.pos is not None and (given.pos == 0 or given.endpos == len(whole)):
            return f"the form {given.kind} has no characters on a side of its range"
    return None


NEVER_UTF8 = frozenset({0xC0, 0xC1, *range(0xF5, 0x100)})
"""The octets never found in UTF-8 (the Unicode Standard, table 3-7)."""


AROUND_CHARACTERS = (
    ("\u00a7", "\u00b6", "\u2042", "\u2766", "\u203b", "\u2051", "\u00a4", "\u00a6"),
    ("\U0001f40d", "\U0001f980", "\U0001f9ea", "\U0001f9ed", "\U0001f9f2", "\U0001f9ff"),
)
"""The characters the reader chooses ``around`` from, where the adapter states none: one of the
first row and one of the second on each side, each the first that no case of the format holds."""

AROUND_OCTETS = (
    (b"\xc2\xa7\xff", b"\xc2\xb6\xff", b"\xc2\xa4\xff", b"\xc3\x97\xff", b"\xc2\xa6\xff"),
    (b"\xfe\xe2\x80\xa0", b"\xfe\xe2\x80\xa1", b"\xfe\xe2\x80\xbb", b"\xfe\xe2\x81\x82"),
)
"""The octets the reader chooses ``around_octets`` from, where the adapter states none: the first
of each row that shares no run of three with a case of the format."""


def _characters_of(case: Case) -> str:
    """The characters of a case's input and of its options' keys and strings, unescaped."""
    options = case.options or {}
    return (case.input or "") + "".join(keys_of(options) + strings_of(options))


def with_around(hub: Hub) -> Adapter:
    """The adapter with ``around`` and ``around_octets`` chosen for each format that states none:
    of characters no case's input or options of the format holds, and of octets that share no run
    of three with a case's; the first of each where none serves, which ``around_faults`` then
    names by the character or the case it shares."""
    chosen = {}
    for name, fa in hub.adapter.formats.items():
        held: set[str] = set()
        runs: set[bytes] = set()
        for case in hub.cases:
            if case.format == name:
                held |= set(_characters_of(case))
                octets = case.octets or (case.input or "").encode("utf-8", "surrogatepass")
                runs |= {bytes(w) for w in _windows(octets)}
        around = fa.around
        if around is None:
            bmp, astral = (
                list(dict.fromkeys([*(c for c in row if c not in held), *row]))
                for row in AROUND_CHARACTERS
            )
            around = (bmp[0] + astral[0], bmp[1] + astral[1])
        around_octets = fa.around_octets
        if around_octets is None:
            low, high = (
                next((o for o in row if not {bytes(w) for w in _windows(o)} & runs), row[0])
                for row in AROUND_OCTETS
            )
            around_octets = (low, high)
        chosen[name] = replace(fa, around=around, around_octets=around_octets)
    return replace(hub.adapter, formats=chosen)


def around_of(fa: FormatAdapter) -> tuple[tuple[str, str], tuple[bytes, bytes]]:
    """The surroundings of a format's range, as ``with_around`` has chosen them."""
    if fa.around is None or fa.around_octets is None:
        raise AssertionError("the format's surroundings are chosen when the hub is opened")
    return fa.around, fa.around_octets


def lacking(options: Options | None, callers: Any) -> types.SimpleNamespace:
    """The ``make`` of a format the port lacks: an object of no member. Such a format is stated
    with its own name as its factory, this ``make``, no read and no write, and a capability the
    adapter declares skips every case of it (``lacking_faults``)."""
    return types.SimpleNamespace()


def asks_nothing(fa: FormatAdapter) -> bool:
    """Whether the adapter asks nothing of a format: no read, no write and no question of its
    own."""
    return not fa.reads and fa.write_text is None and not fa.writes and fa.more is None


def lacking_faults(hub: Hub) -> list[str]:
    """A format the adapter asks nothing of, each case of it skipped by a capability declared,
    or the first that is not named: a format the port lacks is declared away, and not left
    unasked."""
    faults = []
    for name, fa in sorted(hub.adapter.formats.items()):
        if not asks_nothing(fa):
            continue
        asked = next((c for c in hub.cases if c.format == name and not skipped_by(hub, c)), None)
        if asked is not None:
            faults.append(
                f"the adapter asks nothing of {name}, and no capability it declares skips"
                f" {asked.id}"
            )
    return faults


def host_refusal_faults(hub: Hub) -> list[str]:
    """The adapter's refusals of a host class: each of a reason the format lists, of a class of
    no module of the library, and no class for two reasons of one format."""
    faults: list[str] = []
    package = hub.adapter.package.__name__
    for name, fa in sorted(hub.adapter.formats.items()):
        seen: dict[type[BaseException], str] = {}
        for reason, cls in fa.host_refusals.items():
            if reason not in fa.listing.reasons:
                faults.append(f"the adapter's host refusal {reason} of {name} is no reason of it")
            if getattr(cls, "__module__", "").startswith(package):
                faults.append(
                    f"the adapter's host refusal {reason} of {name} is of the library's class"
                    f" {cls.__name__}, which refusal_classes states"
                )
            if cls in seen:
                faults.append(
                    f"the adapter's host refusals of {name} give {cls.__name__} to {seen[cls]}"
                    f" and {reason}"
                )
            seen.setdefault(cls, reason)
    return faults


def around_faults(hub: Hub) -> list[str]:
    """The adapter's surroundings of a range, held so that a refusal that holds any of them is
    found, and a read that strays into them is wrong: neither side empty; no character of
    printable ASCII, and none on both sides; and none of a case's input or options of the format.
    Of octets: no octet of ASCII, none on both sides, an octet never found in UTF-8 at each edge,
    and no run of three of a case's octets."""
    faults: list[str] = []
    for name, fa in sorted(hub.adapter.formats.items()):
        if not fa.listing.reads_text:
            continue
        (before, after), (low, high) = around_of(fa)
        if not before or not after:
            faults.append(f"the adapter's around of {name} is empty on a side")
        if any(0x20 <= ord(c) <= 0x7E for c in before + after):
            faults.append(f"the adapter's around of {name} holds a character of printable ASCII")
        if set(before) & set(after):
            faults.append(f"the adapter's around of {name} holds a character on both sides")
        if fa.reads_octets:
            if not low or not high:
                faults.append(f"the adapter's around_octets of {name} is empty on a side")
            elif low[-1] not in NEVER_UTF8 or high[0] not in NEVER_UTF8:
                faults.append(f"the adapter's around_octets of {name} may be UTF-8 at an edge")
            if any(o < 0x80 for o in low + high):
                faults.append(f"the adapter's around_octets of {name} holds an octet of ASCII")
            if set(low) & set(high):
                faults.append(f"the adapter's around_octets of {name} holds an octet on both sides")
        runs = {bytes(w) for side in (low, high) for w in _windows(side)}
        for case in hub.cases:
            if case.format != name:
                continue
            shared = sorted(set(_characters_of(case)) & set(before + after))
            if shared:
                faults.append(f"the adapter's around of {name} shares {shared[0]!a} with {case.id}")
            octets = case.octets or (case.input or "").encode("utf-8", "surrogatepass")
            if fa.reads_octets and any(bytes(w) in runs for w in _windows(octets)):
                faults.append(f"the adapter's around_octets of {name} shares a run with {case.id}")
    return faults


# -- judging a case ------------------------------------------------------------------------------


@dataclass(frozen=True)
class Asked:
    """A format a case is asked of: the name a difference states, the object, and whether it was
    made with the reader's caller refusals."""

    name: str
    fmt: Any
    caller: bool


def make(hub: Hub, fa: FormatAdapter, options: Options | None, caller: bool) -> Outcome:
    """The format of the options, with the library's refusals or the reader's; noted as the
    factory, which is asked so."""
    callers = None
    if caller and fa.protocols is not None and not hub.plant.caller_as_library:
        callers = Callers(
            caller_refusal(fa.protocols[0], "read"), caller_refusal(fa.protocols[1], "write")
        )
    return outcome_of(lambda: fa.make(options, callers))


def asked_formats(
    hub: Hub, fa: FormatAdapter, options: Options | None, out: list[str], standard: bool = True
) -> list[Asked]:
    """The formats a question is asked of: the one the options make, the standard where they set
    none, and the one made with the reader's caller refusals."""
    asked: list[Asked] = []
    made = make(hub, fa, options, False)
    if made.raised is not None:
        out.append(f"{fa.factory} {described(made)}, and the case makes a format")
        return asked
    asked.append(Asked(fa.factory, made.value, False))
    if (
        standard
        and options is None
        and fa.standard is not None
        and "standard" not in hub.plant.skip
    ):
        asked.append(Asked(fa.standard[0], fa.standard[1], False))
    if fa.protocols is None or "callers" in hub.plant.skip:
        return asked
    caller = make(hub, fa, options, True)
    if caller.raised is not None:
        out.append(f"{fa.factory} with the reader's refusals {described(caller)}")
    else:
        asked.append(Asked(f"{fa.factory} with the reader's refusals", caller.value, True))
    return asked


def judge_read(
    hub: Hub, fa: FormatAdapter, case: Case, entry: Read, given: Given, asked: Asked, out: list[str]
) -> None:
    """Holds one read of one form, by one format, to the case."""
    if entry.name in hub.plant.drop:
        return
    tallied = f"{entry.name}({given.kind})"
    name = f"{asked.name}.{tallied}"
    calls = Calls()
    handed: list[HandedCall] = []
    extra = recorded_extra(entry.extra(calls), handed) if entry.extra is not None else ()
    ranged = given.pos is not None and entry.ranged
    if given.pos is not None and not entry.ranged:
        return
    args = (given.text, *extra, given.pos, given.endpos) if ranged else (given.text, *extra)
    CALLED.clear()
    TALLY.note(f"by {asked.name}")
    outcome = call_entry(hub, asked.fmt, entry.name, args, tallied)
    if entry.kind != "raising" and CALLED:
        out.append(f"{name} called the caller's refusal {CALLED[0]}, and it calls none")
    if isinstance(given.text, bytearray):
        # No read keeps a view of the octets, refused or not, so that they can be resized.
        resized = outcome_of(lambda: (given.text.append(0), given.text.pop()))
        if resized.raised is not None:
            out.append(f"{name} left the bytearray unable to be resized")
    fmt = hub.formats[case.format]
    whether = fmt.listing.answers_whether
    refused = None if whether else case.refused
    expected = None if refused is None else read_expected(hub, case, refused)
    if expected is None or entry.kind in ("whether", "refusal"):
        pass
    elif calls and (outcome.raised is not None or outcome.value is None):
        out.append(f"{name} called the value function of a text it refused")
    if entry.kind == "raising":
        if expected is None:
            if outcome.raised is not None:
                out.append(f"{name} {described(outcome)}, expected accepted")
            else:
                _accepted(hub, fa, case, entry, given, name, outcome.value, calls, handed, out)
            return
        if outcome.raised is None:
            out.append(f"{name} accepted, expected {expected.text()}")
            return
        _refused_with(hub, fa, case, entry, given, asked, name, outcome.raised, expected, out)
        return
    if entry.kind == "quiet":
        if outcome.raised is not None:
            out.append(f"{name} {described(outcome)}, and it raises nothing")
        elif expected is not None:
            if outcome.value is not None:
                out.append(f"{name} accepted, expected {expected.text()}")
        elif outcome.value is None:
            out.append(f"{name} refused, expected accepted")
        else:
            _accepted(hub, fa, case, entry, given, name, outcome.value, calls, handed, out)
        return
    if entry.kind == "whether":
        want = case.accepted is True if whether else expected is None
        if outcome.raised is not None:
            out.append(f"{name} {described(outcome)}, and it raises nothing")
        elif outcome.value is not want or type(outcome.value) is not bool:
            out.append(f"{name} answered {_answer_text(outcome.value)}, expected {want}")
        return
    # A refusal answered as data.
    if outcome.raised is not None:
        out.append(f"{name} {described(outcome)}, and it raises nothing")
        return
    answer = outcome.value
    if expected is None:
        if answer is not None:
            out.append(f"{name} answered {_answer_text(answer)} of a text accepted")
        return
    port = entry.refusal(answer) if entry.refusal is not None and answer is not None else None
    if answer is not None and not _frozen(answer):
        out.append(f"{name} answered data that is not frozen")
    differs = "no refusal" if port is None else refusal_differs(port, expected, None, given.index)
    if differs is not None:
        out.append(f"{name} answered {_answer_text(answer)}: {differs}, expected {expected.text()}")


def _frozen(value: Any) -> bool:
    """Whether data answered is immutable: a frozen dataclass, a tuple, or a slotted object whose
    attributes cannot be set."""
    if isinstance(value, (str, int, bool, bytes, tuple, frozenset)) or value is None:
        return True
    params = getattr(type(value), "__dataclass_params__", None)
    if params is not None:
        return bool(params.frozen)
    probe = outcome_of(lambda: setattr(value, "_reader_probe", 1))
    return probe.raised is not None


def _accepted(
    hub: Hub,
    fa: FormatAdapter,
    case: Case,
    entry: Read,
    given: Given,
    name: str,
    value: Any,
    calls: Calls,
    handed: list[HandedCall],
    out: list[str],
) -> None:
    if entry.handed is not None:
        out += handed_faults(name, entry.handed, given, handed)
    if case.accepted is ABSENT:
        return
    want = (
        case.accepted if entry.expected is None else entry.expected(case.accepted, given.as_given)
    )
    mapped = outcome_of(
        lambda: (entry.answer or (lambda v, c: (fa.fields or (lambda h: h))(v)))(value, calls)
    )
    if mapped.raised is not None:
        out.append(
            f"{name} answered what is no answer of the case:"
            f" {type(mapped.raised).__name__}: {mapped.raised}"
        )
        return
    if entry.indexes:
        indexed = _indexed(mapped.value, entry.indexes, given.index)
        if isinstance(indexed, str):
            out.append(f"{name} answered {indexed}")
            return
        mapped = Outcome(indexed)
    if not same_json(mapped.value, want):
        out.append(f"{name} read {_answer_text(mapped.value)}, expected {_answer_text(want)}")


def given_range(given: Given) -> tuple[int, int]:
    """The range a form asks, clamped to its object: ``(0, len)`` of a whole one."""
    if isinstance(given.text, LyingBytes):
        length = len(bytes(memoryview(given.text)))
    elif isinstance(given.text, LyingStr):
        length = str.__len__(given.text)
    else:
        length = len(given.text)
    pos = 0 if given.pos is None else given.pos
    return pos, length if given.endpos is None else given.endpos


def handed_faults(
    name: str, stated: Handed, given: Given, calls: Sequence[HandedCall]
) -> list[str]:
    """What departs in what the value functions were handed from ``Read.handed``: the number of
    arguments of each call, none by keyword, and where it places them, the object given, by
    identity, and the range asked."""
    pos, end = given_range(given)
    out = []
    for call in calls:
        if isinstance(stated.arity, int):
            arity = stated.arity
        else:
            # A function beyond the figures stated is the statement's fault, and fails here too.
            arity = dict(enumerate(stated.arity)).get(call.function, -1)
        count = len(call.args) + len(call.keywords)
        if call.keywords:
            out.append(f"{name} handed the value function {', '.join(call.keywords)} by keyword")
        elif count != arity:
            out.append(f"{name} handed the value function {count} arguments, expected {arity}")
        elif stated.text is None:
            if not stated.value_is_text and any(_is_text_given(a, given) for a in call.args):
                out.append(f"{name} states the value alone and is handed the text")
        elif call.args[stated.text[0]] is not given.text:
            out.append(f"{name} handed the value function another text than it was given")
        elif (call.args[stated.text[1]], call.args[stated.text[2]]) != (pos, end):
            out.append(
                f"{name} handed the value function the range"
                f" ({_answer_text(call.args[stated.text[1]])},"
                f" {_answer_text(call.args[stated.text[2]])}), expected ({pos}, {end})"
            )
    return out


def _is_text_given(handed: Any, given: Given) -> bool:
    """Whether an argument a value function was handed is the text the read was given: the
    object itself, or a ``str`` or octets of three or more equal to it or to the case's text. An
    empty or one-character ``str`` or ``bytes`` is shared by the host, and is not held so."""
    if handed is given.text:
        return not (type(handed) in (str, bytes) and len(handed) <= 1)
    if isinstance(handed, str) and len(handed) >= 3:
        whole = str.__str__(given.text) if isinstance(given.text, str) else None
        return handed in (given.as_given, whole)
    if isinstance(handed, (bytes, bytearray)) and len(handed) >= 3:
        octets = None if isinstance(given.text, str) else bytes(memoryview(given.text))
        return bytes(handed) in (given.as_given.encode("utf-8", "surrogatepass"), octets)
    return False


def handed_statement_faults(hub: Hub) -> list[str]:
    """A read whose ``extra`` holds a callable and that states no ``Read.handed``, and a statement
    that does not fit the callables or places a text beyond its arity."""
    faults: list[str] = []
    for name, fa in sorted(hub.adapter.formats.items()):
        for entry in fa.reads:
            if entry.extra is None:
                continue
            functions = sum(map(callable, entry.extra(Calls())))
            stated = entry.handed
            if not functions:
                if stated is not None:
                    faults.append(
                        f"the read {entry.name} of {name} states what a value function is"
                        " handed, and is given none"
                    )
                continue
            if stated is None:
                faults.append(
                    f"the read {entry.name} of {name} is given a value function and states not"
                    " what it is handed (Read.handed)"
                )
                continue
            arities = (stated.arity,) * functions if isinstance(stated.arity, int) else stated.arity
            if len(arities) != functions:
                faults.append(
                    f"the read {entry.name} of {name} states {len(arities)} arities of"
                    f" {functions} value functions"
                )
            elif stated.text is not None and max(stated.text) >= min(arities):
                faults.append(
                    f"the read {entry.name} of {name} places the text beyond the arguments"
                    " its value function is handed"
                )
    return faults


def _indexed(value: Json, names: Sequence[str], index: Callable[[Any], int]) -> Json | str:
    """An answer with each index ``names`` names mapped by ``index``: a field of a mapping, or
    ``[].field``, that field of each item of a list; what departs, in words, where it holds none
    or one is outside the text."""
    items = [n.removeprefix("[].") for n in names if n.startswith("[].")]
    fields = [n for n in names if not n.startswith("[].")]
    if items and fields:
        return "no answer, since the adapter names indexes of a list and of a mapping"
    if items and not (
        isinstance(value, (list, tuple)) and all(isinstance(v, Mapping) for v in value)
    ):
        return f"{_answer_text(value)}, which is no list of places"
    if fields and not isinstance(value, Mapping):
        return f"{_answer_text(value)}, which holds no index"
    out = []
    for at, each in enumerate(value if items else [value]):
        answer = dict(each)
        for field_name in items or fields:
            if field_name not in answer:
                continue
            mapped = outcome_of(partial(index, answer[field_name]))
            if mapped.raised is not None:
                where = f"[{at}].{field_name}" if items else field_name
                return f"the index {where}: {mapped.raised}"
            answer[field_name] = mapped.value
        out.append(answer)
    return out if items else out[0]


def same_json(a: Json, b: Json) -> bool:
    """Equality of JSON values as a case states them: a ``bool`` is no ``int``."""
    if (
        type(a) is not type(b)
        and not (isinstance(a, Mapping) and isinstance(b, Mapping))
        and not (isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)))
    ):
        return False
    if isinstance(a, Mapping):
        return a.keys() == b.keys() and all(same_json(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(map(same_json, a, b))
    return bool(a == b)


def _refused_with(
    hub: Hub,
    fa: FormatAdapter,
    case: Case,
    entry: Read,
    given: Given,
    asked: Asked,
    name: str,
    thrown: BaseException,
    expected: Expected,
    out: list[str],
) -> None:
    port, faults = port_refusal(hub, fa, thrown)
    out += [f"{name}: {fault}" for fault in faults]
    if port is None:
        out.append(f"{name} {described(Outcome(raised=thrown))}, expected {expected.text()}")
        return
    clamped_pos, clamped_end = given_range(given)
    handed = {"text": given.text, "pos": clamped_pos, "endpos": clamped_end, "fmt": asked.fmt}
    differs = refusal_differs(port, expected, "read" if asked.caller else None, given.index, handed)
    if differs is not None:
        out.append(
            f"{name} refused with {port.kind} {port.name}: {differs}, expected {expected.text()}"
        )
    if port.caller is not None or asked.caller:
        return
    if "leaks" in hub.plant.skip:
        return
    first = given.kind == "str" and asked.name == fa.factory
    altered = (
        altered_text(case.input, (case.refused or {}).get("index"))
        if first and case.input is not None
        else None
    )

    def again() -> Outcome | None:
        if altered is None:
            return None
        TALLY.on, was = False, TALLY.on
        try:
            calls = Calls()
            extra = entry.extra(calls) if entry.extra is not None else ()
            return outcome_of(lambda: getattr(asked.fmt, entry.name)(altered, *extra))
        finally:
            TALLY.on = was

    def read_of(text: Any) -> Outcome:
        TALLY.on, was = False, TALLY.on
        try:
            extra = entry.extra(Calls()) if entry.extra is not None else ()
            return outcome_of(lambda: getattr(asked.fmt, entry.name)(text, *extra))
        finally:
            TALLY.on = was

    source = source_of(given)
    if case.input is not None and (fa.reads_strings or fa.reads_octets):

        def plain(text: str) -> Outcome:
            # Of a format of octets alone, the text's UTF-8, as the case's octets are given.
            return read_of(text if fa.reads_strings else text.encode("utf-8", "surrogatepass"))

        worded, wording = _read_worded(hub, fa, case.input, thrown, plain)
        source = replace(source, worded=worded, wording=wording)
    out += leak_faults(hub, fa, case, name, thrown, port, source, again, expected=expected)
    if first:
        out += hidden_part_faults(hub, fa, case, name, thrown, port, read_of)
        if fa.reads_strings:
            learn_swapped(hub, fa, case, port, read_of)


def _read_worded(
    hub: Hub,
    fa: FormatAdapter,
    text: str,
    thrown: BaseException,
    read: Callable[[str], Outcome],
) -> tuple[frozenset[str], frozenset[str]]:
    """The case's text, where a refusal's words hold it and they are the library's own wording, as
    a write's are (``_worded``): a read of the text as a plain ``str``, and of the text with each
    digit and letter moved (``moved_part``), are both refused by the library alike in every string
    the refusal holds (``wording_of``), which then cannot hold the text by the input. The text is
    excused in any form's message and ``repr``, and in a string the refusal holds that is one of
    the reread's. A message or a member that follows the text changes with it, and is held."""
    none: tuple[frozenset[str], frozenset[str]] = (frozenset(), frozenset())
    if moved_part(text) == text or not any(text in w for w in (str(thrown), repr(thrown))):
        return none
    both = [read(text), read(moved_part(text))]
    words = set()
    for each in both:
        if each.raised is None or port_refusal(hub, fa, each.raised)[0] is None:
            return none
        words.add(wording_of(each.raised))
    if len(words) != 1:
        return none
    return frozenset({text}), frozenset(held for _, held in words.pop()[2:])


def wording_of(thrown: BaseException) -> tuple[Any, ...]:
    """Every string a refusal holds, for a comparison of two: its message and ``repr``, then each
    string its ``args``, ``__notes__`` and members hold, by where it is held."""
    tops = [
        *((f"args[{at}]", held) for at, held in enumerate(thrown.args)),
        *(
            (f"__notes__[{at}]", note)
            for at, note in enumerate(getattr(thrown, "__notes__", ()) or ())
        ),
        *refusal_members(thrown),
    ]
    held = [
        (at, part)
        for where, top in tops
        for at, part in held_objects(top, where)
        if isinstance(part, str)
    ]
    return (str(thrown), repr(thrown), *held)


def moved_part(part: str) -> str:
    """A part with each ASCII digit and letter moved to the next of its kind, and the rest kept,
    as ``altered_text`` moves one."""
    return "".join(_moved(c) for c in part)


def _moved(c: str) -> str:
    if c in "9zZ":
        return {"9": "0", "z": "a", "Z": "A"}[c]
    return chr(ord(c) + 1) if c.isascii() and c.isalnum() else c


def hidden_part_faults(
    hub: Hub,
    fa: FormatAdapter,
    case: Case,
    name: str,
    thrown: BaseException,
    port: PortRefusal,
    read: Callable[[str], Outcome],
) -> list[str]:
    """Whether a refusal holds a part of the input the adapter names (``hidden_parts``): the text
    is read again with each such part moved (``moved_part``), and where the refusal is the same,
    of kind, name, index, count, bound and figures, its message, its notes and the plain items of
    its ``args`` must be the same too, since they may hold nothing else of the input. Where the
    refusal is another, or no part can be moved, nothing is held, and the read is counted under
    ``NOT HELD:``."""
    text = case.input
    if fa.hidden_parts is None or text is None:
        return []
    parts = [p for p in dict.fromkeys(fa.hidden_parts(case)) if p and p in text]
    if not parts:
        return []
    altered = text
    for part in sorted(parts, key=len, reverse=True):
        altered = altered.replace(part, moved_part(part))
    other = read(altered) if altered != text else None
    other_port = (
        port_refusal(hub, fa, other.raised)[0]
        if other is not None and other.raised is not None
        else None
    )
    if other_port is None or other is None or _figures(other_port) != _figures(port):
        TALLY.hidden[case.format] += 1
        return []
    assert other.raised is not None
    TALLY.held.setdefault(case.id, set()).add(name)
    if _words_of(other.raised) != _words_of(thrown):
        return [f"{name}'s refusal changes with a part of the input the adapter names"]
    return []


def swapped_case(text: str) -> str:
    """The text with each ASCII letter in the other case."""
    return "".join(c.swapcase() if c.isascii() else c for c in text)


def learn_swapped(
    hub: Hub, fa: FormatAdapter, case: Case, port: PortRefusal, read: Callable[[str], Outcome]
) -> None:
    """Of a case, the windows that mix punctuation with digits or letters that its refusals hold
    of the input (``TALLY.mixed``), learnt as the
    library's own where the text with its letters in the other case (``swapped_case``) is refused
    alike, of kind, name, index, count, bound and figures, and that refusal's strings hold a window
    the swapped text does not: a refusal of a text without the window, as ``note_windows`` learns
    one, of a text the case's grammar reads the same."""
    windows = {w for _, w in TALLY.mixed.get(case.id, ()) if w not in TALLY.own}
    text = case.input
    if not windows or text is None or swapped_case(text) == text:
        return
    swapped = swapped_case(text)
    other = read(swapped)
    if other.raised is None:
        return
    other_port = port_refusal(hub, fa, other.raised)[0]
    if other_port is None or _figures(other_port) != _figures(port):
        return
    every = wording_of(other.raised)
    words = [every[0], every[1], *(held for _, held in every[2:])]
    for window in windows:
        if window not in swapped and any(window in w for w in words):
            TALLY.own.add(window)


def _figures(port: PortRefusal) -> tuple[Any, ...]:
    return (port.kind, port.name, port.index, port.count, port.bound, dict(port.figures))


_PLAIN = (str, bytes, int, float, bool, type(None))


def _plain(held: Any) -> Any:
    """A value as words: a string, octets or a number by its ``repr``, and a tuple or a list by
    those of its items, one level down; None of anything else, which is not compared."""
    if isinstance(held, _PLAIN):
        return repr(held)
    if isinstance(held, (tuple, list)):
        return tuple(repr(item) for item in held if isinstance(item, _PLAIN))
    return None


def _words_of(thrown: BaseException) -> tuple[Any, ...]:
    """What of a refusal is words: its message, its notes, and the items of its ``args`` and of
    its members, its slots among them, that are strings, octets or numbers, or tuples or lists of
    them."""
    members = dict(getattr(thrown, "__dict__", {}))
    for cls in type(thrown).__mro__:
        for slot in getattr(cls, "__slots__", ()):
            if isinstance(slot, str) and hasattr(thrown, slot):
                members.setdefault(slot, getattr(thrown, slot))
    args = tuple(_plain(a) for a in thrown.args)
    held = tuple(sorted((k, _plain(v)) for k, v in members.items() if k != "__notes__"))
    return str(thrown), tuple(map(str, getattr(thrown, "__notes__", ()))), args, held


def source_of(given: Given) -> Source:
    """What the caller gave a read: the case's text, and the whole object the range is of, its
    surroundings with it; of octets, the octets whole and the part read; and the object itself,
    and the buffer a view is of."""
    texts = [(given.as_given, "the whole text")]
    objects = [(given.text, "the object read")]
    if given.continues:
        # Among characters that continue the text, what the caller gave is the case's text and
        # the object, and no more: the surroundings are the text's own characters again, and a
        # run of three of them, or of them and the text, is no part of the input; whereas the text
        # whole, the octets read and the object are held, and a refusal that holds the
        # surroundings is held by the plain range of the same case, whose surroundings are of none
        # of a case's characters (``around_faults``).
        if not given.octets:
            return Source(tuple(texts), (), tuple(objects))
        part = bytes(memoryview(given.text))[given.pos : given.endpos]
        texts.append((part.decode("utf-8", "replace"), "the octets read"))
        return Source(tuple(dict.fromkeys(texts)), (part,), tuple(objects))
    if given.octets:
        whole = bytes(memoryview(given.text))
        base = getattr(given.text, "obj", None) if isinstance(given.text, memoryview) else None
        octets = [whole]
        if base is not None:
            octets.append(bytes(memoryview(base)))
            objects.append((base, "the buffer read a part of"))
        if given.pos is not None:
            octets.append(whole[given.pos : given.endpos])
        texts += [(o.decode("utf-8", "replace"), "the octets about the range") for o in octets]
        return Source(tuple(dict.fromkeys(texts)), tuple(dict.fromkeys(octets)), tuple(objects))
    if given.pos is not None:
        texts.append((str(given.text), "the text about the range"))
    return Source(tuple(texts), (), tuple(objects))


# -- writes --------------------------------------------------------------------------------------


def _refused_text(name: str, port: PortRefusal, differs: str, expected: Expected) -> str:
    return f"{name} refused with {port.kind} {port.name}: {differs}, expected {expected.text()}"


def _written_fault(name: str, outcome: Outcome, want: str) -> str | None:
    if outcome.raised is not None:
        return f"{name} {described(outcome)}, expected {want!a}"
    if type(outcome.value) is not str:
        return f"{name} answered a {type(outcome.value).__name__}, and not a str"
    if outcome.value != want:
        return f"{name} wrote {outcome.value!a}, expected {want!a}"
    return None


def judge_writes(
    hub: Hub,
    fa: FormatAdapter,
    case: Case,
    writers: Sequence[Asked],
    fields: Json,
    held: Any,
    expected: str | Expected,
    out: list[str],
    again: bool = False,
    answered: dict[str, Outcome] | None = None,
) -> None:
    """The writes of one value by every format of ``writers``, and their checks, each held to the
    text ``expected`` or to its refusal; what each answered is kept in ``answered``."""
    suffix = " again" if again else ""
    verdict_alone = WRITE_REASONS in hub.adapter.declared
    if writers:
        fname = next(k for k, v in hub.adapter.formats.items() if v is fa)
        for entry in fa.writes:
            if entry.args(fields, held) is None:
                TALLY.declined[f"{fname}: {entry.name}"] += 1
    for asked in writers:
        for entry in fa.writes:
            args = entry.args(fields, held)
            if args is None:
                continue
            name = f"{asked.name}.{entry.name}{suffix}"
            if entry.name not in hub.plant.drop:
                TALLY.note(f"by {asked.name}")
                outcome = call_entry(hub, asked.fmt, entry.name, args, f"{entry.name}{suffix}")
                if answered is not None:
                    answered[name] = outcome
                _judge_write(
                    hub,
                    fa,
                    case,
                    asked,
                    name,
                    outcome,
                    args,
                    fields,
                    expected,
                    verdict_alone,
                    out,
                    partial(_rewritten, fa, case, asked, entry),
                )
            if entry.check is not None and entry.check not in hub.plant.drop:
                CALLED.clear()
                TALLY.note(f"by {asked.name}")
                checked = call_entry(hub, asked.fmt, entry.check, args, f"{entry.check}{suffix}")
                if CALLED:
                    out.append(f"{asked.name}.{entry.check}{suffix} called the caller's refusal")
                want = isinstance(expected, str)
                if checked.raised is not None or checked.value is not want:
                    out.append(
                        f"{asked.name}.{entry.check}{suffix} {described(checked)}, expected {want}"
                    )


def _judge_write(
    hub: Hub,
    fa: FormatAdapter,
    case: Case,
    asked: Asked,
    name: str,
    outcome: Outcome,
    args: tuple[Any, ...],
    fields: Json,
    expected: str | Expected,
    verdict_alone: bool,
    out: list[str],
    rewrite: Callable[[Json], Outcome | None] = lambda fields: None,
) -> None:
    if isinstance(expected, str):
        fault = _written_fault(name, outcome, expected)
        if fault is not None:
            out.append(fault)
        return
    if outcome.raised is None:
        out.append(f"{name} wrote {_answer_text(outcome.value)}, expected {expected.text()}")
        return
    thrown = outcome.raised
    port, faults = port_refusal(hub, fa, thrown)
    out += [f"{name}: {fault}" for fault in faults]
    if port is None:
        out.append(f"{name} {described(outcome)}, expected {expected.text()}")
        return
    if not verdict_alone:
        handed = {"fmt": asked.fmt}
        differs = refusal_differs(port, expected, "write" if asked.caller else None, None, handed)
        if differs is not None:
            out.append(_refused_text(name, port, differs, expected))
    if port.caller is not None:
        if port.handed is not None and "text" in port.handed and fa.spelling is not None:
            spelt = fa.spelling(case, fields)
            if spelt is not None and port.handed["text"] != spelt:
                out.append(
                    f"{name}'s caller refusal was handed {_answer_text(port.handed['text'])},"
                    " and not the text it would write"
                )
        return
    if "leaks" in hub.plant.skip:
        return
    given = fa.value_texts(case, fields) if fa.value_texts is not None else None
    own = strings_of(fields) + keys_of(fields)
    for each in given or ():
        if each not in own:
            out.append(f"{name}: value_texts states {each!a}, no string or key of the value")
    texts = strings_of(fields) if given is None else [t for t in dict.fromkeys(own) if t in given]
    if given is not None:
        for each in dict.fromkeys(strings_of(fields)):
            if each in given:
                continue
            TALLY.note(f"set aside: {each}")
            if fa.aside is None:
                out.append(f"{name}: sets aside {each!a}, and the adapter states no class of it")
            elif not fa.aside[1](each):
                out.append(f"{name}: sets aside {each!a}, which is not {fa.aside[0]}")
    wholes = [(t, "a string of the value") for t in texts]
    if case.written is not None:
        wholes.append((case.written, "the text written"))
    spelt = fa.spelling(case, fields) if fa.spelling is not None else None
    if spelt is not None:
        wholes.append((spelt, "the text the write would write"))
    objects = [(each, "a part of the value written") for each in args]
    objects += [(each, "a part of the value written") for a in args for _, each in _parts_of(a)]
    worded = _worded(hub, fa, thrown, fields, texts, rewrite)
    wording = frozenset(held for _, held in wording_of(thrown)[2:]) if worded else frozenset()
    source = Source(tuple(wholes), (), tuple(objects), worded, wording)
    out += leak_faults(hub, fa, case, name, thrown, port, source, expected=expected)


def _moved_in(value: Json, part: str) -> Json:
    """A value with each occurrence of ``part`` in its strings moved (``moved_part``)."""
    if isinstance(value, str):
        return value.replace(part, moved_part(part))
    if isinstance(value, Mapping):
        return {k: _moved_in(v, part) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_moved_in(v, part) for v in value]
    return value


def _rewritten(
    fa: FormatAdapter, case: Case, asked: Asked, entry: Write, fields: Json
) -> Outcome | None:
    """The write of other fields by the same format and entry, made the port's value as a case's
    value is (the fields themselves where the adapter states no maker), and noted to no tally;
    None where the adapter makes no value of them, or the entry declines it."""
    maker = fa.value if case.value is not ABSENT or fa.accepted_value is None else fa.accepted_value
    TALLY.on, was = False, TALLY.on
    try:
        made = Outcome(value=fields) if maker is None else outcome_of(lambda: maker(fields))
        if not made.ok or made.value is None:
            return None
        args = entry.args(fields, made.value)
        if args is None:
            return None
        return outcome_of(lambda: getattr(asked.fmt, entry.name)(*args))
    finally:
        TALLY.on = was


def _worded(
    hub: Hub,
    fa: FormatAdapter,
    thrown: BaseException,
    fields: Json,
    texts: Sequence[str],
    rewrite: Callable[[Json], Outcome | None],
) -> frozenset[str]:
    """Each string of the value a write's refusal holds in its words that is the library's own
    wording, as a read's message is held where its text is altered: the value written again with
    the string moved is refused by the library alike in every string the refusal holds
    (``wording_of``), which then cannot hold the string by the value. A word that follows the
    value, a key, which is not moved, or a value that cannot be written again so, is held as the
    value's."""
    out: set[str] = set()
    words = (str(thrown), repr(thrown))
    every = wording_of(thrown)
    for text in dict.fromkeys(texts):
        if moved_part(text) == text or not any(text in w for w in words):
            continue
        moved = _moved_in(fields, text)
        if moved == fields:
            continue
        other = rewrite(moved)
        if other is None or other.raised is None:
            continue
        other_port, _ = port_refusal(hub, fa, other.raised)
        if other_port is None:
            continue
        if wording_of(other.raised) == every:
            out.add(text)
    return frozenset(out)


def judge_write_text(
    hub: Hub, fa: FormatAdapter, case: Case, asked: Sequence[Asked], out: list[str]
) -> None:
    """The write of a text, by each format asked, held to the case's read: the text as given, or
    the read's refusal."""
    text = case.input
    entry = fa.write_text
    if text is None or entry is None:
        return
    expected = None if case.refused is None else read_expected(hub, case, case.refused)
    forms: list[tuple[str, tuple[Any, ...], int]] = [("", (text,), 0)]
    has_range = entry.ranged or (entry.check is not None and entry.check_takes_range)
    if has_range and (fa.ranged_case is None or fa.ranged_case(case)):
        before, after = around_of(fa)[0]
        forms.append(
            (
                "a range of a str",
                (before + text + after, len(before), len(before) + len(text)),
                len(before),
            )
        )
    for kind, args, start in forms:
        tallied = entry.name if not kind else f"{entry.name}({kind})"
        check_name = None
        if entry.check is not None and (not kind or entry.check_takes_range):
            check_name = entry.check if not kind else f"{entry.check}({kind})"
        for each in asked:
            if entry.name not in hub.plant.drop and (not kind or entry.ranged):
                TALLY.note(f"by {each.name}")
                outcome = call_entry(hub, each.fmt, entry.name, args, tallied)
                name = f"{each.name}.{tallied}"
                out += _text_written(hub, fa, case, each, name, outcome, expected, args, start)
            if check_name is not None and entry.check not in hub.plant.drop:
                CALLED.clear()
                TALLY.note(f"by {each.name}")
                checked = call_entry(hub, each.fmt, entry.check or "", args, check_name)
                if CALLED:
                    out.append(f"{each.name}.{check_name} called the caller's refusal")
                want = expected is None
                if checked.raised is not None or checked.value is not want:
                    out.append(f"{each.name}.{check_name} {described(checked)}, expected {want}")


def _text_written(
    hub: Hub,
    fa: FormatAdapter,
    case: Case,
    each: Asked,
    name: str,
    outcome: Outcome,
    expected: Expected | None,
    args: tuple[Any, ...],
    start: int,
) -> list[str]:
    """What differs in one write of a text from the case: the text as given, or the read's
    refusal, with its index counted from the start of what was given."""
    text = case.input or ""
    if expected is None:
        fault = _written_fault(name, outcome, text)
        return [] if fault is None else [fault]
    if outcome.raised is None:
        return [f"{name} wrote {_answer_text(outcome.value)}, expected {expected.text()}"]
    port, faults = port_refusal(hub, fa, outcome.raised)
    out = [f"{name}: {fault}" for fault in faults]
    if port is None:
        return [*out, f"{name} {described(outcome)}, expected {expected.text()}"]
    handed = {"text": args[0], "fmt": each.fmt}
    if len(args) == 3:
        handed |= {"pos": args[1], "endpos": args[2]}

    def index(at: int) -> int:
        return within(at, start, len(text))

    differs = refusal_differs(port, expected, "write" if each.caller else None, index, handed)
    if differs is not None:
        out.append(_refused_text(name, port, differs, expected))
    if port.caller is None and "leaks" not in hub.plant.skip:
        texts = [(text, "the whole text")]
        if len(args) == 3:
            texts.append((args[0], "the text about the range"))
        entry = fa.write_text

        def written(of: str) -> Outcome:
            TALLY.on, was = False, TALLY.on
            try:
                return outcome_of(lambda: getattr(each.fmt, entry.name if entry else "")(of))
            finally:
                TALLY.on = was

        worded, wording = _read_worded(hub, fa, text, outcome.raised, written)
        source = Source(tuple(texts), (), ((args[0], "the text written"),), worded, wording)
        # The text written again with its digits and letters moved (``moved_part``), as a read's
        # text is altered: where the format's read refuses the two in the same message, and the
        # write refuses the moved text alike, of kind, name, index, count and bound, the write's
        # message must be the same too, since it may hold nothing of the text. Where the read's
        # message changes, the library's wording follows the text, and nothing is held.
        # Where the read accepts either, or refuses either by no refusal of the library, nothing
        # is held. A format of octets alone reads each as its UTF-8.
        moved = moved_part(text)

        def plain(t: str) -> str | bytes:
            return t if fa.reads_strings else t.encode("utf-8", "surrogatepass")

        read_words = {
            str(o.raised)
            if o.raised is not None and port_refusal(hub, fa, o.raised)[0] is not None
            else None
            for o in (
                value_read(hub, fa, each.fmt, plain(text)),
                value_read(hub, fa, each.fmt, plain(moved)),
            )
        }
        alike = moved != text and len(read_words) == 1 and None not in read_words
        again = (lambda: written(moved)) if alike else (lambda: None)
        out += leak_faults(
            hub, fa, case, name, outcome.raised, port, source, again, expected=expected
        )
    return out


def value_read(hub: Hub, fa: FormatAdapter, fmt: Any, text: Any) -> Outcome:
    """The value of ``text`` the adapter's value read gives, noted to nothing."""
    entry = next((e for e in fa.reads if e.name == fa.value_read), None) or next(
        (e for e in fa.reads if e.kind == "raising" and e.reader is None), None
    )
    if entry is None:
        return Outcome(raised=TypeError("the adapter names no raising read"))
    calls = Calls()
    extra = entry.extra(calls) if entry.extra is not None else ()
    return outcome_of(lambda: getattr(fmt, entry.name)(text, *extra))


def _fields_of(fa: FormatAdapter, held: Any) -> Json:
    return held if fa.fields is None else fa.fields(held)


def _without(options: Options | None, left: Sequence[str]) -> dict[str, Json]:
    return {k: v for k, v in (options or {}).items() if k not in left}


def written_by_some(
    hub: Hub,
    fa: FormatAdapter,
    case: Case,
    fields: Json,
    held: Any,
    out: list[str],
    again: bool = False,
) -> bool:
    """Whether a write of the port is asked of the value: where none is, the case fails, but where
    the adapter names the host's limit that keeps every write from it, which is noted."""
    if any(entry.args(fields, held) is not None for entry in fa.writes):
        return True
    reason = fa.unwritten(case) if fa.unwritten is not None else None
    if reason is None:
        out.append(f"no write of {fa.factory} is asked of the value {_answer_text(fields)}")
    else:
        TALLY.note(f"held by no write{' again' if again else ''}: {reason}")
    return False


@dataclass(frozen=True)
class Spelling:
    """A spelling out of bounds: the bounds ``written`` breaks, each with whether the case sets
    it, the first first; whether it is past the ceiling; and the refusal of the write of the value
    read under the case's options, or None where it writes ``written``."""

    broken: tuple[tuple[str, bool], ...]
    past_ceiling: bool
    expected: Expected | None


def spelling_out_of_bounds(hub: Hub, case: Case) -> Spelling | None:
    """The bound an accepted case's ``written`` breaks, set or by its default, and what it asks of
    the write of the value read; a length first, then a run of digits, then a text's exact value.
    None where it is none."""
    written = case.written
    readme = hub.readme
    if written is None or readme is None or case.accepted is ABSENT:
        return None
    fmt = hub.formats[case.format]
    fa = hub.adapter.formats[case.format]
    count = len(written)
    found: list[tuple[str, bool, bool, Expected | None]] = []
    for length in fmt.text_lengths:
        bound = length_bound(readme, case.format, case.options, length)
        if bound is not None and breaks(length, bound, count):
            ceiling = (
                length_ceiling(readme, case.format, case.options)
                if length == "max_length"
                else None
            )
            past = ceiling is not None and count > ceiling
            found.append(
                (
                    length,
                    length in (case.options or {}),
                    past,
                    write_expected(hub, case, {"constraint": length}, ("is", count)),
                )
            )
    for row in readme.digit_bounds:
        if case.format not in row.formats:
            continue
        set_to = (case.options or {}).get(row.option)
        figure_ = (
            set_to
            if type(set_to) is int
            else (fa.option_default(row.option) if fa.option_default else None)
        )
        run = fa.digit_run(row.option, written, case.options) if fa.digit_run else None
        if figure_ is not None and run is not None and run > figure_:
            kind: RefusalKind = "limit" if row.reason in fmt.limits else "syntax"
            found.append((row.option, set_to is not None, False, Expected(kind, row.reason)))
    for exact in readme.exact_bounds:
        if case.format in exact.formats and exact.name in (case.options or {}):
            partner = partner_of(hub, case, exact.name)
            refused = {"constraint": exact.name}
            expected = None if partner is None else write_expected(hub, case, refused, ("free",))
            found.append((exact.name, True, False, expected))
    if not found:
        return None
    return Spelling(
        tuple((b, s) for b, s, _, _ in found), any(p for _, _, p, _ in found), found[0][3]
    )


def lifted_options(hub: Hub, case: Case, spelling: Spelling) -> dict[str, Json] | None:
    """The options of the format that writes a spelling out of bounds: each bound ``written``
    breaks lifted, a ``max_length`` on the text to the ceiling and any other the case sets left out.
    None where the refused write is all there is to ask."""
    if spelling.past_ceiling or any(
        not set_ and bound != "max_length" for bound, set_ in spelling.broken
    ):
        return None
    less = _without(case.options, [b for b, _ in spelling.broken])
    if not any(b == "max_length" for b, _ in spelling.broken):
        return less
    ceiling = length_ceiling(hub.readme, case.format, case.options) if hub.readme else None
    return None if ceiling is None else {**less, "max_length": ceiling}


def read_back(
    hub: Hub, fa: FormatAdapter, options: Options | None, written: str, fields: Json, out: list[str]
) -> None:
    """The text written, read back by a format of the options that wrote it, held as the value
    it was written from."""
    if "read back" in hub.plant.drop:
        return
    TALLY.note("read back")
    made = make(hub, fa, options, False)
    back = value_read(hub, fa, made.value, written) if made.ok else made
    back = planted(hub, "read back", back)
    value = outcome_of(lambda: _fields_of(fa, back.value)) if back.ok else back
    if value.raised is not None:
        out.append(f"the text written was read back: {described(value)}")
    elif not same_json(value.value, fields):
        out.append(
            f"the text written was read back as {_answer_text(value.value)},"
            f" and not {_answer_text(fields)}"
        )


def judge_written(hub: Hub, fa: FormatAdapter, case: Case, out: list[str]) -> None:
    """What an accepted text asks of the writes, and a text refused of a format written by its
    text alone."""
    fmt = hub.formats[case.format]
    if fmt.listing.writes_by_text and case.input is not None:
        fields: Json = case.input
        held = outcome_of(lambda: fields if fa.value is None else fa.value(fields))
        if not held.ok:
            out.append(
                f"the port's value of the text {described(held)}: a value the adapter cannot make"
                " is None, which each write declines"
            )
            return
        if not written_by_some(hub, fa, case, fields, held.value, out):
            return
        expected: str | Expected = case.input
        if case.refused is not None:
            expected = replace(read_expected(hub, case, case.refused), index=ABSENT)
        judge_writes(
            hub,
            fa,
            case,
            asked_formats(hub, fa, case.options, out),
            fields,
            held.value,
            expected,
            out,
        )
        return
    text = case.input if case.input is not None else case.octets
    if case.refused is not None or case.written is None or text is None:
        return
    made = make(hub, fa, case.options, False)
    read = value_read(hub, fa, made.value, text) if made.ok else made
    if not read.ok:
        return
    fields = _fields_of(fa, read.value)
    if not written_by_some(hub, fa, case, fields, read.value, out):
        return
    writers = asked_formats(hub, fa, case.options, out)
    spelling = spelling_out_of_bounds(hub, case)
    if spelling is None:
        judge_writes(hub, fa, case, writers, fields, read.value, case.written, out)
        read_back(hub, fa, case.options, case.written, fields, out)
        return
    judge_writes(hub, fa, case, writers, fields, read.value, spelling.expected or case.written, out)
    if spelling.past_ceiling:
        if "written past the ceiling" not in hub.plant.drop:
            TALLY.note("written past the ceiling")
        return
    options = lifted_options(hub, case, spelling)
    if options is None:
        return
    others = asked_formats(hub, fa, options, out, standard=False)
    judge_writes(hub, fa, case, others, fields, read.value, case.written, out)
    read_back(hub, fa, options, case.written, fields, out)


def on_value(fmt: Format, refused: Mapping[str, Json]) -> bool:
    """Whether the constraint a text read is refused for is on the value, so that it is read
    again: one not on the text, or a length of two units the case states no count of."""
    constraint = refused.get("constraint")
    if constraint is None:
        return False
    if constraint in fmt.listing.two_unit_lengths:
        return COUNT not in refused
    return not fmt.on_text(constraint)


def judge_constraint(hub: Hub, fa: FormatAdapter, case: Case, out: list[str]) -> None:
    """A text refused for a constraint on the value: read again with the case's options but those
    that name a constraint on the value, and that value written by every format of all of them."""
    fmt = hub.formats[case.format]
    refused = case.refused
    text = case.input if case.input is not None else case.octets
    if refused is None or text is None or not on_value(fmt, refused):
        return
    constraint = refused["constraint"]

    def kept(option: str) -> bool:
        return fmt.on_text(option) and not (
            option in fmt.listing.two_unit_lengths and option == constraint
        )

    left = [c for c in fmt.listing.constraints if not kept(c)]
    again = _without(case.options, left)
    options = again if fa.read_again is None else fa.read_again(again)
    if "read again" in hub.plant.drop:
        return
    TALLY.note("read again")
    made = make(hub, fa, options, False)
    read = value_read(hub, fa, made.value, text) if made.ok else made
    read = planted(hub, "read again", read)
    if not read.ok:
        TALLY.note("read again, nothing read")
        return
    held = read.value
    fields = _fields_of(fa, held)
    if "write again" in hub.plant.skip:
        return
    if not written_by_some(hub, fa, case, fields, held, out, again=True):
        return
    expected = written_again(hub, fa, case, refused, fields, held)
    judge_writes(
        hub,
        fa,
        case,
        asked_formats(hub, fa, case.options, out),
        fields,
        held,
        expected,
        out,
        again=True,
    )


def written_again(
    hub: Hub, fa: FormatAdapter, case: Case, refused: Mapping[str, Json], fields: Json, held: Any
) -> Expected:
    """The refusal of a value read again, written under all a case's options: for a length the
    case sets that the text the write would write breaks, with no count compared; else for the
    case's constraint, with its count, or of a length of two units a count that breaks its bound."""
    fmt = hub.formats[case.format]
    constraint = refused["constraint"]
    bare = _without(case.options, sorted(fmt.listing.constraints))
    ceiling = length_ceiling(hub.readme, case.format, case.options) if hub.readme else None
    if ceiling is not None and "max_length" in fmt.listing.constraints:
        bare["max_length"] = ceiling
    plain = make(hub, fa, bare if fa.read_again is None else fa.read_again(bare), False)
    entry = next((w for w in fa.writes if w.args(fields, held) is not None), None)
    spelt: Outcome | None = None
    if plain.ok and entry is not None:
        args = entry.args(fields, held) or ()
        spelt = outcome_of(lambda: getattr(plain.value, entry.name)(*args))
    count = (
        len(spelt.value)
        if spelt is not None and spelt.ok and isinstance(spelt.value, str)
        else None
    )
    past = (
        port_refusal(hub, fa, spelt.raised)[0]
        if spelt is not None and spelt.raised is not None
        else None
    )
    if past is not None and past.kind == "constraint" and names_constraint(past.name, "max_length"):
        stated = refused.get(COUNT) if constraint == "max_length" else None
        return write_expected(
            hub, case, {"constraint": "max_length"}, ("free",) if stated is None else ("is", stated)
        )
    broken = None
    if count is not None:
        for length in fmt.text_lengths:
            set_to = (case.options or {}).get(length)
            if type(set_to) is int and breaks(length, set_to, count):
                broken = length
                break
    if broken is not None and broken != constraint:
        return write_expected(hub, case, {"constraint": broken}, ("free",))
    if constraint in fmt.listing.two_unit_lengths:
        bound = length_bound(hub.readme, case.format, case.options, constraint) if hub.readme else 0
        return write_expected(hub, case, refused, ("breaks", constraint, bound or 0))
    if broken is not None:
        return write_expected(hub, case, {"constraint": broken}, ("free",))
    return write_expected(hub, case, refused, _count_rule(refused))


def judge_options_refused(hub: Hub, fa: FormatAdapter, case: Case, out: list[str]) -> None:
    """A case of options refused: each way of making a format of them refuses them, with the
    class of a refusal of options, and no subclass."""
    if fa.factory in hub.plant.drop:
        return
    callers = fa.protocols is not None and "callers" not in hub.plant.skip
    for caller in (False, True) if callers else (False,):
        named = f"{fa.factory} with the reader's refusals" if caller else fa.factory
        TALLY.note(named)
        made = planted(hub, named, make(hub, fa, case.options, caller))
        if made.ok:
            out.append(f"{named} made a format, expected a refusal of the options")
        elif type(made.raised) not in fa.options_refusal:
            listed = " or ".join(c.__qualname__ for c in fa.options_refusal) or "no class"
            out.append(
                f"{named} {described(made)}, expected a refusal of the options: its class is"
                f" {type(made.raised).__qualname__}, and the adapter's options_refusal lists"
                f" {listed} exactly, a subclass apart"
            )


def judge_one(hub: Hub, case: Case) -> list[str]:
    """Every difference between the port and one case, of every question asked of it."""
    fa = hub.adapter.formats.get(case.format)
    if fa is None:
        return [f"no format of the adapter is {case.format}"]
    out: list[str] = []
    if case.octets is not None and not fa.reads_octets:
        out.append(f"{fa.factory} reads no octets, and the case is of octets")
    if case.options_refused:
        judge_options_refused(hub, fa, case, out)
        return out
    if case.value is not ABSENT:
        fields = case.value
        held = outcome_of(lambda: fields if fa.value is None else fa.value(fields))
        if not held.ok:
            return [f"the port's value of {_answer_text(fields)} {described(held)}"]
        expected: str | Expected = (
            case.written or ""
            if case.refused is None
            else write_expected(hub, case, case.refused, _count_rule(case.refused))
        )
        if not written_by_some(hub, fa, case, fields, held.value, out):
            return out
        answered: dict[str, Outcome] = {}
        judge_writes(
            hub,
            fa,
            case,
            asked_formats(hub, fa, case.options, out),
            fields,
            held.value,
            expected,
            out,
            answered=answered,
        )
        out += fa.more_value(case, held.value, answered) if fa.more_value is not None else []
        return out
    if not fa.reads_strings and case.input is not None and holds_lone_surrogate(case.input):
        out.append(f"{fa.factory} reads octets alone, and the case's input holds a lone surrogate")
    fmt = hub.formats[case.format]
    if not fmt.listing.reads_text:
        asked_formats(hub, fa, case.options, out)
        if fa.more is None:
            out.append(f"{fa.factory} reads no text, and the adapter has no more to judge the case")
        out += fa.more(case) if fa.more is not None else []
        return out
    asked = asked_formats(hub, fa, case.options, out)
    others = other_readers(fa, case, out)
    for given in givens(case, fa):
        fault = form_fault(given, case.octets, case.input)
        if fault is not None:
            out.append(fault)
        for each in asked:
            for entry in fa.reads:
                if entry.reader is None:
                    judge_read(hub, fa, case, entry, given, each, out)
        for entry, each in others:
            judge_read(hub, fa, case, entry, given, each, out)
    judge_write_text(hub, fa, case, asked, out)
    judge_written(hub, fa, case, out)
    judge_constraint(hub, fa, case, out)
    out += fa.more(case) if fa.more is not None else []
    return out


def required(hub: Hub, case: Case) -> set[str]:
    """What the shape of a case asks of the reader, each entry point as the tally names it, stated
    from the case and the adapter's entries alone, not from what the judge does."""
    fa = hub.adapter.formats.get(case.format)
    if fa is None:
        return set()
    was, TALLY.on = TALLY.on, False
    try:
        return _required(hub, fa, case)
    finally:
        TALLY.on = was


def _required(hub: Hub, fa: FormatAdapter, case: Case) -> set[str]:
    fmt = hub.formats[case.format]
    out: set[str] = set()
    more = set(fa.more_required(case)) if fa.more_required is not None else set()
    if case.options_refused:
        callers = (
            {f"{fa.factory} with the reader's refusals"} if fa.protocols is not None else set()
        )
        return {fa.factory} | callers | more
    asked = _asked_names(fa, case.options)

    def writes(fields: Json, held: Any, suffix: str = "") -> set[str]:
        names: set[str] = set()
        for entry in fa.writes:
            if entry.args(fields, held) is not None:
                names.add(entry.name + suffix)
                if entry.check is not None:
                    names.add(entry.check + suffix)
        if not names and fa.unwritten is not None and (reason := fa.unwritten(case)) is not None:
            names.add(f"held by no write{suffix}: {reason}")
        return names

    if case.value is not ABSENT:
        held = outcome_of(lambda: case.value if fa.value is None else fa.value(case.value))
        names = writes(case.value, held.value) if held.ok else set()
        return names | (asked if _calls(names) else set()) | more
    if not fmt.listing.reads_text:
        return more
    others = {id(entry): each.name for entry, each in other_readers(fa, case)}
    for given in givens(case, fa):
        for entry in fa.reads:
            if entry.reader is not None and id(entry) not in others:
                continue
            if given.pos is None or entry.ranged:
                out.add(f"{entry.name}({given.kind})")
                if id(entry) in others:
                    out.add(f"by {others[id(entry)]}")
    if fa.write_text is not None and case.input is not None:
        out.add(fa.write_text.name)
        if fa.write_text.check is not None:
            out.add(fa.write_text.check)
        if fa.ranged_case is None or fa.ranged_case(case):
            if fa.write_text.ranged:
                out.add(f"{fa.write_text.name}(a range of a str)")
            if fa.write_text.check is not None and fa.write_text.check_takes_range:
                out.add(f"{fa.write_text.check}(a range of a str)")
    text = case.input if case.input is not None else case.octets
    if fmt.listing.writes_by_text and case.input is not None:
        fields = case.input
        held = outcome_of(lambda: fields if fa.value is None else fa.value(fields))
        out |= writes(fields, held.value) if held.ok else set()
    elif case.refused is None and case.written is not None and text is not None:
        made = make(hub, fa, case.options, False)
        read = value_read(hub, fa, made.value, text) if made.ok else made
        written = writes(_fields_of(fa, read.value), read.value) if read.ok else set()
        out |= written
        if _calls(written):
            spelling = spelling_out_of_bounds(hub, case)
            if spelling is not None and spelling.past_ceiling:
                out.add("written past the ceiling")
            elif spelling is None or lifted_options(hub, case, spelling) is not None:
                out.add("read back")
    if case.refused is not None and text is not None and on_value(fmt, case.refused):
        out.add("read again")
        held_again = _held_again(hub, fa, case, text)
        if held_again is ABSENT:
            out.add("read again, nothing read")
        else:
            out |= writes(_fields_of(fa, held_again), held_again, " again")
    return out | (asked if _calls(out) else set()) | more


_UNHELD = ("held by no write: ", "held by no write again: ")
"""The notes of a value no write holds, of a value read and of a value read again."""

_STEPS = ("read back", "read again", "read again, nothing read", "written past the ceiling")


def _calls(names: set[str]) -> bool:
    """Whether names of the tally hold a call of an entry point of a format."""
    return any(n not in _STEPS and not n.startswith(_UNHELD) for n in names)


def _asked_names(fa: FormatAdapter, options: Options | None) -> set[str]:
    """The formats a case's questions are asked of, by the names the tally gives them: the one
    its options make, the standard where they set none, and the one of the reader's refusals."""
    out = {f"by {fa.factory}"}
    if options is None and fa.standard is not None:
        out.add(f"by {fa.standard[0]}")
    if fa.protocols is not None:
        out.add(f"by {fa.factory} with the reader's refusals")
    return out


def _held_again(hub: Hub, fa: FormatAdapter, case: Case, text: Any) -> Any:
    fmt = hub.formats[case.format]
    refused = case.refused or {}
    constraint = refused.get("constraint")
    left = [
        c
        for c in fmt.listing.constraints
        if not (fmt.on_text(c) and not (c in fmt.listing.two_unit_lengths and c == constraint))
    ]
    again = _without(case.options, left)
    options = again if fa.read_again is None else fa.read_again(again)
    made = make(hub, fa, options, False)
    read = value_read(hub, fa, made.value, text) if made.ok else made
    return read.value if read.ok else ABSENT


# -- a run ---------------------------------------------------------------------------------------


def judge_case(hub: Hub, case: Case) -> list[str]:
    """Every difference of one case, and every entry point the shape of the case asks that the
    reader did not ask, or asked and the shape does not: the tally held both ways."""
    TALLY.case = set()
    TALLY.plant = hub.plant
    try:
        out = judge_one(hub, case)
    except Exception as error:  # a fault of the reader or the adapter fails the case by its id
        return [f"the judge raised {type(error).__name__}: {error}"]
    asked = set(TALLY.case)
    shape = required(hub, case)
    noted = {n for n in asked if not n.startswith("set aside: ")}
    out += [f"the shape asks {n}, and the reader did not ask it" for n in sorted(shape - noted)]
    extra = {n for n in noted - shape if not n.startswith(_UNHELD)}
    out += [f"the reader asked {n}, which the shape does not ask" for n in sorted(extra)]
    return out


def judged(hub: Hub, case: Case) -> list[str]:
    """A case judged as the run judges it: against its stated answer, or, where the adapter lists
    it as a difference, against the port's answer, and then against the case's own, which must
    fail."""
    difference = hub.adapter.differences.get(case.id)
    if difference is None:
        return judge_case(hub, case)
    if not judge_case(hub, case):
        return ["listed as a difference, and the port answers as the hub does"]
    stated = replace(
        case, **({"refused": None, "accepted": ABSENT, "written": None} | _stated(difference.gives))
    )
    differs = judge_case(hub, stated)
    return [f"listed as a difference, and answers otherwise than stated: {d}" for d in differs]


def _stated(gives: Mapping[str, Json]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if "refused" in gives:
        out["refused"] = gives["refused"]
    if "accepted" in gives:
        out["accepted"] = gives["accepted"]
    if "written" in gives:
        out["written"] = gives["written"]
    return out


@dataclass
class Line:
    """The suite's line: what the run read and judged, and what it found."""

    commit: str
    files: int = 0
    cases: int = 0
    run: int = 0
    passed: int = 0
    failed: dict[str, list[str]] = field(default_factory=dict)
    differences: int = 0
    skipped: Counter[str] = field(default_factory=Counter)
    faults: list[str] = field(default_factory=list)
    asked: Counter[str] = field(default_factory=Counter)
    notes: list[str] = field(default_factory=list)
    # Each string of a value set aside as no caller's text, with the cases that hold it.
    aside: dict[str, list[str]] = field(default_factory=dict)
    # Whether the run read every case, so that the windows its refusals hold were judged.
    whole: bool = True

    @property
    def ok(self) -> bool:
        return not self.failed and not self.faults

    def text(self) -> str:
        skipped = ", ".join(f"{n} {c}" for n, c in sorted(self.skipped.items())) or "none"
        lines = [
            f"the suite of {self.commit}: {self.files} files, {self.cases} cases, {self.run} run,"
            f" {self.passed} passed, {len(self.failed)} failed, {self.differences} listed as"
            f" differences; skipped: {skipped}; {len(self.faults)} faults",
        ]
        lines += [f"fault: {f}" for f in self.faults]
        for name, differs in sorted(self.failed.items()):
            lines += [f"failed: {name}: {d}" for d in differs[:8]]
            if len(differs) > 8:
                lines.append(f"failed: {name}: and {len(differs) - 8} more")
        lines += [f"note: {n}" for n in self.notes]
        return "\n".join(lines)


def skipped_by(hub: Hub, case: Case) -> frozenset[str]:
    """The declarations that skip a case: each capability it marks that the adapter declares the
    port lacks, but those of an answer, which the case is still run for."""
    return (marks(hub, case) & set(hub.adapter.declared)) - set(ANSWERS)


def run(hub: Hub, figures: bool = True, whole: bool = True) -> Line:
    """Judges every case of the hub that no declaration skips, and reports; ``figures`` holds the
    run to the adapter's counts. A run of some of the cases alone (``whole`` false) holds nothing
    that only every case could clear: the figures, the names of the package asked, the
    differences listed and the questions of the README's own sections."""
    adapter = hub.adapter
    line = Line(adapter.pin)
    line.faults += hub.faults
    line.files = len(hub.families)
    TALLY.run = Counter()
    TALLY.methods = set()
    TALLY.declined = Counter()
    TALLY.cut = Counter()
    TALLY.hidden = Counter()
    TALLY.copied = set()
    TALLY.own = set()
    TALLY.mixed = {}
    TALLY.held = {}
    line.whole = whole
    for family in hub.families:
        line.faults += [f"{family.name}: {fault}" for fault in family.faults]
        for case in family.cases:
            line.cases += 1
            skip = skipped_by(hub, case)
            if skip:
                line.skipped.update(skip)
                continue
            line.run += 1
            differs = judged(hub, case)
            for name in sorted(TALLY.case):
                if name.startswith("set aside: "):
                    line.aside.setdefault(name.removeprefix("set aside: "), []).append(case.id)
            if case.id in adapter.differences:
                line.differences += 1
            if differs:
                line.failed[case.id] = differs
            else:
                line.passed += 1
    if whole:
        for case_id, differs in window_faults().items():
            if case_id not in line.failed:
                line.passed -= 1
            line.failed.setdefault(case_id, []).extend(differs)
    line.asked = Counter({k: v for k, v in TALLY.run.items() if not k.startswith("set aside: ")})
    # A case a fault of the README or of a file keeps from the suite is no difference missing.
    if whole and hub.readme is not None and not any(f.faults for f in hub.families):
        for name in sorted(set(adapter.differences) - {c.id for c in hub.cases}):
            line.faults.append(
                f"the adapter lists {name} as a difference, and the suite has no such case"
            )
        if figures:
            line.faults += figure_faults(adapter.counts, line)
            line.faults += section_faults(adapter, line)
        line.faults += export_faults(hub, line)
    line.notes += notes(hub, line)
    return line


def section_faults(adapter: Adapter, line: Line) -> list[str]:
    """Where the questions the adapter states of a section of the README were asked other times
    than it states."""
    faults = []
    for heading, stated in sorted(adapter.sections.items()):
        if isinstance(stated, str):
            continue
        for name, times in sorted(stated.items()):
            if line.asked.get(name, 0) != times:
                faults.append(
                    f"the run asked {name}, of the section {heading}, {line.asked.get(name, 0)}"
                    f" times, and the adapter states {times}"
                )
    return faults


def figure_faults(counts: Counts, line: Line) -> list[str]:
    """Where a run's figures are not the adapter's: the cases run, those each declaration skips,
    and each entry point asked, exactly."""
    faults = []
    if line.run != counts.run:
        faults.append(f"the run judged {line.run} cases, and the adapter states {counts.run}")
    if dict(line.skipped) != dict(counts.skipped):
        faults.append(
            f"the run skipped {dict(line.skipped)}, and the adapter states {dict(counts.skipped)}"
        )
    for name in sorted(set(line.asked) | set(counts.asked)):
        if line.asked.get(name, 0) != counts.asked.get(name, 0):
            faults.append(
                f"the run asked {name} {line.asked.get(name, 0)} times,"
                f" and the adapter states {counts.asked.get(name, 0)}"
            )
    return faults


def _asked_name(tallied: str) -> str:
    """The name of the package a name of the tally asks: a function noted through ``recorded``,
    a member of a format, or a function asked of an object of the adapter's, with its form."""
    return re.split(r"[.( ]", tallied, maxsplit=1)[0]


def export_faults(hub: Hub, line: Line) -> list[str]:
    """The package's ``__all__`` held to the reader both ways: each name asked, as a factory, a
    class of a refusal, or a function noted through ``recorded``, or set aside with why; and each
    name set aside an export the reader does not ask."""
    adapter = hub.adapter
    exported = set(getattr(adapter.package, "__all__", ()))
    asked = {fa.factory for fa in adapter.formats.values()}
    asked |= {e.reader[0] for fa in adapter.formats.values() for e in fa.reads if e.reader}
    asked |= {c.__name__ for classes in adapter.refusal_classes.values() for c in classes}
    asked |= {_asked_name(n) for n in line.asked if _asked_name(n) in exported}
    faults = []
    for name in sorted(exported - asked - set(adapter.set_aside)):
        faults.append(f"the export {name} is neither asked nor set aside")
    for name in sorted(set(adapter.set_aside)):
        if name not in exported:
            faults.append(f"the adapter sets aside {name}, which the package does not export")
        elif name in asked:
            faults.append(f"the adapter sets aside {name}, which the reader asks")
    # Each public member of each format is asked or named unasked, and each named is a member.
    for fname, fa in adapter.formats.items():
        made = outcome_of(partial(fa.make, None, None))
        if not made.ok:
            continue
        own = vars(made.value) if hasattr(made.value, "__dict__") else {}
        members = {n for n in dir(type(made.value)) if not n.startswith("_")}
        members |= {n for n, v in own.items() if callable(v) and not n.startswith("_")}
        entries = (
            {e.name for e in fa.reads if e.reader is None}
            | {w.name for w in fa.writes}
            | {w.check for w in fa.writes if w.check}
        )
        if fa.write_text is not None:
            entries |= {fa.write_text.name} | (
                {fa.write_text.check} if fa.write_text.check else set()
            )
        for name in sorted(members - entries - set(fa.unasked)):
            faults.append(f"the member {fname}.{name} is neither asked nor named unasked")
        for name in sorted((entries | set(fa.unasked)) - members):
            faults.append(f"the adapter names {fname}.{name}, which the format has not")
        for name in sorted(entries & set(fa.unasked)):
            faults.append(f"the adapter names {fname}.{name} unasked, and asks it")
    return faults


def _version(text: str) -> tuple[int, ...]:
    """A version of Unicode as its numbers, to be compared."""
    return tuple(int(part) for part in text.split("."))


def past_ceiling(host: str, ceiling: str) -> bool:
    """Whether a host's version of Unicode is past a ceiling, by the ceiling's own parts: a host
    of 15.1.0 or 15.1.1 is within 15.1, and one of 16.0.0 past it."""
    parts = _version(ceiling)
    return _version(host)[: len(parts)] > parts


def figured(name: str, value: Any) -> bool:
    """Whether a statement of ``option_figures`` or ``case_figures`` is of an option so set: one
    that is set, and is no length, integer or switch, whose bound the README and the case state."""
    return value is not ABSENT and type(value) not in (int, bool) and name not in LENGTHS


def figures_faults(hub: Hub) -> list[str]:
    """A statement of ``option_figures`` or ``case_figures`` that could take the place of what the
    README or a case states: of a length, or of an option no case sets but to an integer or a
    switch, which is judged where no case is kept from the suite by a fault; and an option both
    statements name."""
    faults = []
    whole = not any(f.faults for f in hub.families)
    for fname, fa in sorted(hub.adapter.formats.items()):
        for name in sorted(set(fa.option_figures) & set(fa.case_figures)):
            faults.append(
                f"the adapter states the figures of {fname}'s option {name} both of the option"
                " and of the case"
            )
        for name in sorted(set(fa.option_figures) | set(fa.case_figures)):
            settings = [
                (c.options or {})[name]
                for c in hub.cases
                if c.format == fname and name in (c.options or {})
            ]
            if name in LENGTHS:
                faults.append(
                    f"the adapter states the figures of {fname}'s option {name}, a length"
                )
            elif whole and settings and not any(figured(name, v) for v in settings):
                faults.append(
                    f"the adapter states the figures of {fname}'s option {name}, which every case"
                    " sets to an integer or a switch"
                )
    return faults


def unfigured(hub: Hub) -> Counter[str]:
    """Of each format and option, the cases run that are refused for the option, set to what is
    neither an integer nor a switch, whose figures the adapter does not state
    (``FormatAdapter.option_figures``, ``FormatAdapter.case_figures``)."""
    out: Counter[str] = Counter()
    for case in hub.cases:
        name = (case.refused or {}).get("constraint")
        fa = hub.adapter.formats.get(case.format)
        if name is None or fa is None or skipped_by(hub, case):
            continue
        value = (case.options or {}).get(name, ABSENT)
        if not figured(name, value) or name in fa.option_figures or name in fa.case_figures:
            continue
        out[f"{case.format}: the option {name}"] += 1
    return out


def notes(hub: Hub, line: Line) -> list[str]:
    """What the adapter leaves unset or unasked, each a line a reader of the run can check. First,
    under a heading of their own, what no reader can hold, for the port's assessor to read against
    the hub's README and its capability declarations: the sections the adapter claims ask a port
    nothing, the values each write's ``args`` declined, and each container a refusal held that the
    walk read in part."""
    out: list[str] = []
    adapter = hub.adapter
    claimed = [
        f"NOT HELD: the section {heading}: {why}"
        for heading, why in sorted(adapter.sections.items())
        if isinstance(why, str)
    ]
    claimed += [
        f"NOT HELD: {name}: {n} values declined by the adapter"
        for name, n in sorted(TALLY.declined.items())
    ]
    claimed += [
        f"NOT HELD: {where} held more than {_BOUND} items, and was read to them, {n} times"
        for where, n in sorted(TALLY.cut.items())
    ]
    for name, fa in sorted(adapter.formats.items()):
        if fa.continues is not own_characters:
            claimed.append(
                f"NOT HELD: {name}: the characters that continue a range's text are the adapter's,"
                f" {getattr(fa.continues, '__qualname__', repr(fa.continues))}, which the reader"
                " cannot judge"
            )
        if fa.listing.reads_text:
            claimed += [
                f"NOT HELD: {name}: the read {entry.name} is stated ranged=False, so no range of a"
                " text is asked of it, whether or not the port reads one"
                for entry in fa.reads
                if not entry.ranged
            ]
            claimed += [
                f"NOT HELD: {name}: the read {entry.name} states a value that may be a text"
                " (Handed.value_is_text), so no argument of its value function is held to be no"
                " copy of the text"
                for entry in fa.reads
                if entry.handed is not None and entry.handed.value_is_text
            ]
        if fa.hidden_parts is None:
            claimed.append(
                f"NOT HELD: {name}: the adapter names no part of the input a refusal must not hold"
                " whatever its length, so one of one or two code points of printable ASCII is held"
                " by no hold"
            )
        else:
            claimed.append(
                f"NOT HELD: {name}: the parts of the input a refusal must not hold whatever their"
                f" length are the adapter's,"
                f" {getattr(fa.hidden_parts, '__qualname__', repr(fa.hidden_parts))}, which the"
                " reader cannot judge"
            )
        if fa.more_value is not None and fa.more_required is None:
            claimed.append(
                f"NOT HELD: {name}: more_value is stated and more_required is not, so no figure"
                " holds what it asks"
            )
    claimed += [
        f"NOT HELD: {name}: the parts of the input the adapter names, in {n} reads whose refusal"
        " is another where they are moved, or which have no digit or letter to move"
        for name, n in sorted(TALLY.hidden.items())
    ]
    claimed += [
        f"NOT HELD: {name}: the class of its refusals, of which the adapter states none: each is"
        " held to its kind alone"
        for name, fa in sorted(adapter.formats.items())
        if fa.refusal_class is None
    ]
    claimed += [
        f"NOT HELD: {where}: the figures of a refusal for it, an option that is no integer, of"
        f" which the adapter states none: {n} cases"
        for where, n in sorted(unfigured(hub).items())
    ]
    ceiling = adapter.unicode_ceiling
    if not line.whole:
        claimed.append(
            "NOT HELD: the windows of three code points of the input with punctuation in them"
            " that a refusal's strings hold, which a run of every case alone judges: this run is"
            " of some cases"
        )
    claimed.append(
        "NOT HELD: a part of the input of one or two code points that a refusal's strings hold,"
        " where moving the text's digits and letters leaves it or changes the refusal: no window"
        " is shorter than three"
    )
    if ceiling is not None:
        claimed.append(
            f"NOT HELD: the adapter states {ceiling} as the newest version of Unicode the hub"
            " states its answers for, which the reader does not read from the README"
        )
    if ceiling is not None and past_ceiling(adapter.unicode_host, ceiling):
        claimed.append(
            f"NOT HELD: the host's Unicode {adapter.unicode_host} is past {ceiling}, the newest"
            " version the hub states its answers for: no case states an answer that turns on a"
            " code point assigned or changed since"
        )
    if claimed:
        out.append(
            f"NOT HELD: {len(claimed)} claims of the adapter and objects the run read in part;"
            " no reader can hold them, and an assessor reads each against the hub's README and"
            " its capability declarations:"
        )
        out += claimed
    for name, why in sorted(adapter.declared.items()):
        out.append(f"declared {name}: {why}")
    for fname, fa in sorted(adapter.formats.items()):
        for member, why in sorted(fa.unasked.items()):
            out.append(f"{fname}: {member} is not asked: {why}")
        if fa.protocols is None:
            out.append(f"{fname}: takes no caller's refusal")
        if not fa.reads_octets:
            out.append(f"{fname}: reads no octets")
        if fa.write_text is None:
            out.append(f"{fname}: has no write of a text")
    for name, why in sorted(adapter.set_aside.items()):
        out.append(f"the export {name} is set aside: {why}")
    for method in sorted(TALLY.methods):
        out.append(f"the refusal's method {method} takes arguments, and is not called")
    for key, heading in sorted(adapter.untabled.items()):
        out.append(f"the {key} is stated in prose, under {heading}")
    for fname, names in sorted(adapter.uncased.items()):
        for name, why in sorted(names.items()):
            out.append(f"{fname}: no case states {name}: {why}")
    if hub.readme is not None:
        for reason, why in sorted(hub.readme.no_case.items()):
            out.append(f"the writer's reason {reason} has no case: {why}")
    for fname, fa in sorted(adapter.formats.items()):
        if fa.aside is not None:
            out.append(f"{fname}: the strings of a value it sets aside are {fa.aside[0]}")
    for each, ids in sorted(line.aside.items()):
        out.append(f"set aside as no caller's text: {each!a}, of {', '.join(ids)}")
    for heading, stated in sorted(adapter.sections.items()):
        if not isinstance(stated, str):
            asked = ", ".join(f"{n} {t} times" for n, t in sorted(stated.items()))
            out.append(f"the section {heading} is asked through {asked}")
    for fname, fa in sorted(adapter.formats.items()):
        made = outcome_of(partial(fa.make, None, None))
        if made.raised is not None:
            out.append(
                f"{fname}: its members are not held to what is asked: making it of no options"
                f" raises {type(made.raised).__name__}"
            )
    for name, count in sorted(line.asked.items()):
        if name.startswith(_UNHELD):
            out.append(f"{count} values {name}")
    return out
