"""
The reader's own tests, over the made-up library of ``made_up.py``: each hold of ``suite.py``, and
each of the contract's "A reader's own tests", fails where it is turned off or planted wrong. Each
test names the hold it expects to fail, by the case or the row and the words of the hold: a plant
caught by another hold than its own fails the test, and so does a fault of the suite beside a
library's plant, or a fault of a hold the test does not name.

One file in every Python port, the same bytes in each (``__init__.py``).
"""

import contextlib
import copy
import inspect
import itertools
import re
import subprocess
import sys
import time
import types
from collections import Counter
from collections.abc import Callable, Iterator, Mapping
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from . import made_up
from .hub_tests import (
    PLANTED_NAME,
    _held_by,
    _may_fail,
    _moved_figure,
    _past_the_end,
    _readme_plants,
    _run_alone,
    asked_first,
    by_faults,
    caller_sample,
    counted,
    expected_of,
    hub_tests,
    left_out,
    planted_none,
    run_tool,
    unplanted,
)
from .made_up import CASES, PIN, adapter, planted, write_hub
from .suite import (
    ABSENT,
    AROUND_CHARACTERS,
    AROUND_OCTETS,
    CONTINUED,
    TALLY,
    Calls,
    Case,
    Counts,
    Difference,
    Expected,
    Given,
    Handed,
    HandedCall,
    Hub,
    IndexFault,
    Input,
    Line,
    LyingStr,
    OfRow,
    Outcome,
    Plant,
    PortRefusal,
    Read,
    Source,
    Write,
    WriteText,
    _held_faults,
    _indexed,
    _words_faults,
    _words_of,
    _writer_limits_faults,
    altered_text,
    around_faults,
    around_of,
    bound_of,
    caller_refusal,
    code_point_of_octet,
    export_faults,
    figure_spans,
    file_text,
    form_fault,
    found_outside,
    gave_texts,
    given_range,
    givens,
    handed_faults,
    held_objects,
    hidden_part_faults,
    input_of,
    judge_case,
    judged,
    lacking,
    lacking_faults,
    leak_faults,
    lifted_options,
    marks,
    moved_part,
    note_windows,
    notes,
    open_hub,
    own_characters,
    partner_of,
    partners_of,
    past_ceiling,
    pin_faults,
    port_refusal,
    punctuated_windows,
    read_expected,
    read_readme,
    recorded,
    recorded_extra,
    refusal_differs,
    required_handed,
    run,
    same_json,
    source_of,
    spelling_out_of_bounds,
    swapped_case,
    value_read,
    window_faults,
    windows_outside,
    with_around,
    within,
)

Cases = dict[str, list[dict[str, Any]]]


def _hub(root: Path, cases: Cases | None = None, **changes: Any) -> Hub:
    write_hub(root, cases)
    return open_hub(adapter(root, **changes), root)


def _line(root: Path, cases: Cases | None = None, **changes: Any) -> Line:
    return run(_hub(root, cases, **changes), figures=False)


def _cases(change: Callable[[Cases], None]) -> Cases:
    changed = copy.deepcopy(CASES)
    change(changed)
    return changed


def _case(cases: Cases, name: str) -> dict[str, Any]:
    return next(c for family in cases.values() for c in family if c["id"] == name)


def _readme(root: Path, change: Callable[[str], str]) -> None:
    path = root / "conformance" / "cases" / "README.md"
    text = path.read_text(encoding="utf-8")
    changed = change(text)
    assert changed != text, "the plant changed nothing"
    path.write_text(changed, encoding="utf-8")


def _formats(root: Path, name: str, **changes: Any) -> dict[str, Any]:
    """The adapter's formats, with ``changes`` in place of some of the statements of ``name``."""
    formats = dict(adapter(root).formats)
    formats[name] = replace(formats[name], **changes)
    return formats


def _fails_by(line: Line, case: str, words: str) -> None:
    """The run fails ``case`` by a difference that holds ``words``, and finds no fault of the
    suite."""
    assert not line.faults, line.faults
    assert case in line.failed, f"{case} passed; failed: {sorted(line.failed)}"
    assert any(words in d for d in line.failed[case]), line.failed[case][:8]


def _faults_by(faults: list[str], *words: str) -> None:
    """The faults are each of a hold ``words`` names, and the first is among them."""
    assert any(words[0] in f for f in faults), faults
    others = [f for f in faults if not any(w in f for w in words)]
    assert not others, others


def test_the_made_up_library_passes(tmp_path: Path) -> None:
    """The control of every test here: the made-up library, as it is, passes its made-up hub,
    whole, with its figures."""
    line = run(_hub(tmp_path, counts=FIGURES))
    assert line.ok, line.text()
    assert line.run == line.cases == sum(len(rows) for rows in CASES.values())
    assert line.differences == 1


# 1. Each comparison, tally, builder and entry point has a planted wrong answer that fails, each
# by the hold that catches it.

PLANTS: dict[str, tuple[str, str]] = {
    # The verdict, the reason, the index, the kind and the class of a refusal.
    "index": ("count-reads.r.1", "read(str) refused with syntax CHARACTER: the index 2"),
    "index-far": ("count-reads.r.1", "read(str) refused with syntax CHARACTER: an index at no"),
    "reason": ("count-reads.r.1", "read(str) refused with syntax EMPTY: another kind or name"),
    "subclass": ("count-reads.r.1", "CountFormat.read(str) raised OtherSyntaxError"),
    "foreign": ("count-reads.r.1", "CountFormat.read(str) raised ValueError"),
    "write-kind": (
        "count-writes.w.2",
        "syntax NEGATIVE: another kind or name, expected unwritable",
    ),
    # The count, its absence, the bound and a limit's figure.
    "count-missing": ("count-options.long.1", "constraint MAX_LENGTH: the count None"),
    "count-wrong": ("count-options.long.1", "constraint MAX_LENGTH: the count 10"),
    "bound-missing": ("count-options.long.1", "no bound, where the bound is 8"),
    "limit-bound": ("count-reads.limit.1", "refused with limit RANGE: the bound 2147483648"),
    # The value read, and the text written.
    "value": ("count-reads.a.1", "CountFormat.read(str) read {'n': 13}, expected {'n': 12}"),
    "bool-for-zero": ("count-reads.a.2", "CountFormat.read(str) read {'n': False}, expected"),
    "value-fn-refused": ("count-reads.r.1", "read_value(str) called the value function of a text"),
    "value-fn-twice": ("count-reads.a.1", "read_value(str) answered what is no answer of the case"),
    "value-fn-more": (
        "count-reads.a.1",
        "read_value(str) handed the value function 2 arguments, expected 1",
    ),
    "write-wrong": ("count-writes.w.1", "CountFormat.write_value wrote '50', expected '5'"),
    "str-subclass": ("count-writes.w.1", "CountFormat.write_value answered a _Str, and not a str"),
    "write-no-length": ("count-writes.w.3", "write_value wrote '123456789', expected constraint"),
    "write-str-wrong": ("count-reads.a.2", "CountFormat.write_str wrote '', expected '0'"),
    "write-str-ignores-pos": (
        "count-reads.a.1",
        "write_str(a range of a str) raised MadeSyntaxError('CHARACTER', 0), expected '12'",
    ),
    # A check, a read that answers whether, and a quiet read.
    "writable-lies": ("count-writes.w.2", "CountFormat.is_writable_value answered True, expected"),
    "valid-int": ("count-reads.r.1", "CountFormat.is_valid(str) answered 0, expected False"),
    "valid-lies": ("count-reads.r.1", "CountFormat.is_valid(str) answered True, expected False"),
    "try-raises": ("count-reads.r.1", "try_read(str) raised MadeSyntaxError('CHARACTER', 1), and"),
    "quiet-calls-refusal": ("count-reads.r.1", "try_read(str) called the caller's refusal read"),
    "check-calls-refusal": ("count-writes.w.2", "is_writable_value called the caller's refusal"),
    "check-text-calls-refusal": ("count-reads.r.1", "is_writable_str called the caller's refusal"),
    # Octets, and a range read from 0 and to the end.
    "octet-index": ("count-reads.octets.1", "read(a range of bytes) refused with syntax CHARACTER"),
    "keeps-view": ("count-reads.a.1", "read(bytearray) left the bytearray unable to be resized"),
    "uses-methods": ("count-reads.a.1", "CountFormat.read(a bytes whose methods lie)"),
    "ignores-pos": (
        "count-reads.a.1",
        "read(a range of a str) raised MadeSyntaxError('CHARACTER', 0), expected accepted",
    ),
    "word-class-in-count": (
        "count-reads.r.1",
        "the refusal is of the class WordSyntaxError, and the format's syntax refusal is of the"
        " class MadeSyntaxError",
    ),
    "count-class-in-word": (
        "words.r.1",
        "the refusal is of the class MadeSyntaxError, and the format's syntax refusal is of the"
        " class WordSyntaxError",
    ),
    "leak-short": ("words.r.1", "WordFormat.read(str)'s refusal changes with a part of the input"),
    "leak-short-note": (
        "words.r.1",
        "WordFormat.read(str)'s refusal changes with a part of the input",
    ),
    "leak-short-member": (
        "words.r.1",
        "WordFormat.read(str)'s refusal changes with a part of the input",
    ),
    "leak-short-tuple": (
        "words.r.1",
        "WordFormat.read(str)'s refusal changes with a part of the input",
    ),
    "leak-short-list": (
        "words.r.1",
        "WordFormat.read(str)'s refusal changes with a part of the input",
    ),
    "lone-after": ("count-reads.a.1", "CountFormat.read(a range of a str beside lone surrogates)"),
    "lone-before": ("count-reads.a.1", "CountFormat.read(a range of a str beside lone surrogates)"),
    "write-str-first": (
        "count-reads.r.1",
        "CountFormat.write_str's refusal message changes with the text where the refusal does not",
    ),
    "one-past-end": (
        "count-options.again.1",
        f"read(a range of a str {CONTINUED}) refused with constraint MAX: the caller refusal was"
        " handed another endpos, 7",
    ),
    "one-before-start": (
        "count-options.digits.1",
        f"CountFormat.read(a range of a str {CONTINUED}) refused with syntax CHARACTER: the index"
        " 1, expected syntax CHARACTER at 2",
    ),
    "past-end": (
        "count-reads.a.1",
        "read(a range of a str) raised MadeSyntaxError('CHARACTER', 4), expected accepted",
    ),
    # The caller's refusal: raised, handed the text, the range and the format, and the format of
    # it held to refuse options and to write.
    "caller-ignored": ("count-reads.r.1", "the library's refusal, and not the reader's caller"),
    "handed-copy": ("count-reads.r.1", "the caller refusal was handed another text"),
    "handed-unclamped": ("count-reads.r.1", "the caller refusal was handed another endpos"),
    "handed-fmt": ("count-reads.r.1", "the caller refusal was handed another fmt"),
    "handed-fmt-write": ("count-writes.w.2", "unwritable NEGATIVE: the caller refusal was handed"),
    "caller-skips-options": ("count-options.bad.1", "with the reader's refusals made a format"),
    "caller-write-wrong": ("count-writes.w.1", "with the reader's refusals.write_value wrote '50'"),
    "options-class": ("count-options.bad.1", "options: its class is MadeError, and the adapter's"),
    "options-subclass": (
        "count-options.bad.1",
        "its class is IncoherentLengths, and the adapter's options_refusal lists ValueError or",
    ),
    # A refusal held whole: its cause and its context.
    "cause-host": ("count-reads.r.1", "read(str)'s refusal holds a cause that is no refusal of"),
    "cause-caller": ("count-reads.r.4", "read(str)'s refusal holds a cause that is no refusal of"),
    "cause-library-leak": ("words.r.3", "read(str)'s cause's refusal message holds the whole"),
    "context": ("count-reads.r.1", "CountFormat.read(str)'s refusal has a __context__"),
    # A refusal holds nothing of the input: its message, repr, args, members, notes, the
    # surroundings of a range, octets and integers, the caller's objects, and a write's text.
    "leak-message": ("words.r.1", "WordFormat.read(str)'s refusal message holds the whole text"),
    "leak-repr": ("words.r.3", "WordFormat.read(str)'s refusal repr holds the whole text"),
    "leak-args": ("words.r.3", "WordFormat.read(str)'s refusal args[3] holds the whole text"),
    "leak-attribute": ("words.r.3", "refusal holds the member text, which the adapter lists"),
    "leak-property": ("words.r.3", "WordFormat.read(str)'s refusal shown holds the whole text"),
    "leak-method": ("words.r.3", "WordFormat.read(str)'s refusal again holds the whole text"),
    "leak-note": ("words.r.3", "WordFormat.read(str)'s refusal __notes__[0] holds the whole"),
    "leak-name": ("words.r.3", "refusal holds label, which is no name the README lists"),
    "leak-bound": ("words.r.3", "refusal holds ceiling, a bound that holds a string"),
    "leak-char": ("count-reads.r.4", "read(str)'s refusal message holds a character of the"),
    "message-varies": ("count-reads.lone.1", "message changes with the text where the refusal"),
    "leak-surroundings": (
        "count-reads.r.1",
        "read(a range of a str)'s refusal __notes__[0] holds a character of the input",
    ),
    "leak-standard": ("count-reads.r.5", "STANDARD.read(str)'s refusal __notes__[0] holds the"),
    "leak-octets": ("count-reads.octets.1", "read(bytes)'s refusal __notes__[0] holds the whole"),
    "leak-object": ("count-reads.octets.1", "args[3]['given'][0] is the object read itself"),
    "leak-memoryview": ("count-reads.octets.1", "args[3] holds octets of the input, a memoryview"),
    "leak-ints": ("count-reads.octets.1", "args[3] holds a run of the input's octets as integers"),
    "leak-code-points": ("count-reads.r.5", "args[3] holds a run of the input's code points as"),
    "leak-deque": ("count-reads.octets.1", "args[3] holds a run of the input's octets as integers"),
    "leak-array-octets": ("count-reads.octets.1", "args[3] holds octets of the input, a array"),
    "leak-bytearray": ("count-reads.octets.1", "args[3] holds octets of the input, a bytearray"),
    "leak-octets-run": ("count-reads.octets.1", "(bytes)'s refusal args[3] holds octets of the"),
    "leak-hex": (
        "count-reads.octets.1",
        "message holds a run of the input's octets in hexadecimal",
    ),
    "leak-hex-spaced": (
        "count-reads.octets.1",
        "__notes__[0] holds a run of the input's octets in",
    ),
    "leak-hex-escaped": (
        "count-reads.octets.1",
        "message holds a run of the input's octets in hex",
    ),
    "leak-hex-repr": (
        "count-reads.r.5",
        "message holds a run of the input's octets in hexadecimal",
    ),
    "leak-octets-about": ("count-reads.octets.1", "__notes__[0] holds the octets about the range"),
    "leak-array-code-points": ("count-reads.r.5", "args[3] holds a run of the input's code points"),
    "leak-characters": ("words.r.3", "args[3]'s characters holds the whole text"),
    "leak-closure": ("words.r.3", "args[3].__closure__[0] holds the whole text"),
    "leak-partial": ("words.r.3", "args[3].args[0] holds the whole text"),
    "leak-bound-method": ("words.r.3", "args[3].__self__.kept holds the whole text"),
    "leak-in-key": ("words.r.3", "args[3][key 0] holds the whole text"),
    "leak-in-set": ("words.r.3", "args[3][an item] holds the whole text"),
    "leak-in-tuple": ("words.r.3", "args[3][1] holds the whole text"),
    "leak-slots": ("words.r.3", "args[3].kept holds the whole text"),
    "leak-fields": ("words.r.3", "args[3].kept holds the whole text"),
    "leak-deep": ("words.r.3", "args[3][0][0][0][0][0][0][0][0] holds the whole text"),
    "write-str-leak": ("count-reads.r.5", "CountFormat.write_str's refusal __notes__[0] holds the"),
    "write-leak": ("count-options.spelt.1", "CountFormat.write's refusal message holds the text"),
    "leak-value": ("words.v.2", "write_value's refusal message holds a string of the value"),
    "leak-value-object": ("count-writes.w.3", "args[4] is a part of the value written itself"),
    # A difference, a format of no text, and a refusal as data.
    "no-difference": ("count-reads.differs.1", "listed as a difference, and the port answers as"),
    "name": ("digit-names.n.1", "digit_name answered 'threes', expected 'three'"),
    "unnamed-mutable": ("digit-names.n.2", "expected a refusal as data"),
    "why-index": ("words.r.1", "index=3): the index 3, expected syntax CHARACTER at 2"),
    "why-mutable": ("words.r.1", "WordFormat.why(str) answered data that is not frozen"),
    "why-accepted": ("words.a.1", "index=0) of a text accepted"),
    "why-raises": (
        "words.a.1",
        "WordFormat.why(str) raised MadeSyntaxError('EMPTY', 0), and it raises nothing",
    ),
    "max-figure-bound": (
        "count-options.max.1",
        "CountFormat.read(str) refused with constraint MAX: the bound 42, where it is 41",
    ),
    "max-figure-inclusive": (
        "count-options.max.1",
        "CountFormat.read(str) refused with constraint MAX: the inclusive False, where it is True",
    ),
    "max-handed-bound": (
        "count-options.max.1",
        "CountFormat with the reader's refusals.read(str) refused with constraint MAX: the bound"
        " -41, where it is 41",
    ),
    "leak-second-reader": (
        "count-options.long.1",
        "DigitReader.read_digits(str)'s refusal __notes__[0] holds the whole text",
    ),
    "write-range-as-limit": (
        "count-writes.w.6",
        "write_value refused with limit RANGE: another kind or name, expected unwritable RANGE",
    ),
    "write-limit-bound": (
        "count-writes.w.6",
        "write_value refused with limit RANGE: another kind or name, expected unwritable RANGE",
    ),
    "write-limit-count": (
        "count-writes.w.6",
        "write_value refused with limit RANGE: another kind or name, expected unwritable RANGE",
    ),
    "end-from-the-range": (
        "count-options.max.2",
        "CountFormat.read_end(a range of a str) read {'n': 0}, expected {'n': 2}",
    ),
}

HANDED_LESS = {
    "hand-no-text": (made_up.ReadRefusalNoText, None, "count-reads.r.1", "was handed no text"),
    "hand-no-range": (made_up.ReadRefusalNoRange, None, "count-reads.r.1", "was handed no pos"),
    "hand-no-fmt": (None, made_up.WriteRefusalNoFormat, "count-writes.w.5", "was handed no fmt"),
}
"""The plants of a library whose protocol names less than the shape: each its protocols, and the
case and the hold that fail."""

ELSEWHERE = {
    "cause-library": "test_a_library_cause_is_held_as_a_refusal_in_turn",
    "name-of-five": "test_a_value_s_case_asks_more_value_after_its_writes",
    "length-bound-off": "test_a_statement_of_figures_takes_no_place_of_the_readme_s_or_the_case_s",
    "max-handed-int-bound": (
        "test_a_statement_of_figures_takes_no_place_of_the_readme_s_or_the_case_s"
    ),
    "leak-key": "test_a_write_s_refusal_holds_nothing_of_the_value",
    "leak-value-note": "test_a_write_s_own_wording_is_no_string_of_the_value",
    "place-item": "test_an_index_of_each_place_of_a_list_is_mapped_from_the_range",
    **dict.fromkeys(
        (
            "leak-punctuation",
            "leak-punctuation-note",
            "leak-mixed",
            "leak-lowered",
            "leak-octets-mixed",
            "leak-straddle",
        ),
        "test_a_run_of_the_input_s_punctuation_a_refusal_holds_is_a_copy",
    ),
    "own-punctuation": "test_a_library_s_own_words_of_punctuation_are_its_own",
    **dict.fromkeys(
        ("own-mixed", "held-mixed"),
        "test_a_library_s_own_words_of_the_text_in_either_case_are_its_own",
    ),
    "str-methods": "test_a_str_whose_methods_lie_is_read_as_the_str_it_is",
    "check-range-ignored": "test_a_check_of_a_write_may_take_a_range_the_write_does_not",
    "handed-copy": "test_what_a_value_function_is_handed_is_held",
    "handed-range": "test_what_a_value_function_is_handed_is_held",
    **dict.fromkeys(
        ("found-figure", "found-handed", "found-figure-write", "found-handed-write"),
        "test_a_figure_of_what_was_found_is_held_as_the_adapter_states_it_of_the_case",
    ),
}


def test_every_plant_of_the_library_has_its_hold() -> None:
    """Each plant of ``made_up.py`` is named here with the hold that catches it, or with the test
    that holds it."""
    source = Path(made_up.__file__).read_text(encoding="utf-8")
    names = set(re.findall(r'bug\("([a-z0-9-]+)"\)', source))
    names |= set(re.findall(r'^ +"(leak-[a-z0-9-]+)": lambda', source, re.MULTILINE))
    assert names == set(PLANTS) | set(HANDED_LESS) | set(ELSEWHERE)


@pytest.mark.parametrize("name", sorted(PLANTS))
def test_each_plant_fails_by_the_hold_that_catches_it(name: str, tmp_path: Path) -> None:
    case, words = PLANTS[name]
    with planted(name):
        line = _line(tmp_path)
    _fails_by(line, case, words)


@pytest.mark.parametrize("name", sorted(HANDED_LESS))
def test_a_caller_refusal_handed_less_than_the_shape_fails(name: str, tmp_path: Path) -> None:
    """A protocol that hands less than the shape names is a fault, not a note: of a read the text,
    the range and the format, of a write the format and the text but where it is handed none."""
    read, write, case, words = HANDED_LESS[name]
    protocols = (read or made_up.CountFormat.ReadRefusal, write or made_up.CountFormat.WriteRefusal)
    formats = _formats(tmp_path, "count", protocols=protocols)
    with planted(name):
        line = _line(tmp_path, formats=formats)
    _fails_by(line, case, words)
    assert required_handed("read", "syntax") == ("text", "pos", "endpos", "fmt")
    assert required_handed("write", "syntax") == ("text", "fmt")
    assert required_handed("write", "bound") == ("text", "fmt")
    assert required_handed("write", "length") == ("fmt",)
    assert required_handed("write", "unwritable") == ("fmt",)


def test_the_planted_answers_are_each_a_fault_of_the_library(tmp_path: Path) -> None:
    """No planted answer is a no-op: each changes an answer of the made-up library."""
    count = made_up.CountFormat()
    assert count.read("12") == made_up.Count(12)
    with planted("index"), pytest.raises(made_up.MadeSyntaxError) as found:
        count.read("1x")
    assert found.value.index == 2


def test_each_entry_alone_wrong_fails(tmp_path: Path) -> None:
    """Each entry point, its answer alone put to another in the first case that asks it, fails
    that case; and so does each of the reader's own steps and each function of the package."""
    hub = _hub(tmp_path)
    first: dict[str, Case] = {}
    for case in hub.cases:
        judged(hub, case)
        for name in TALLY.case:
            first.setdefault(name, case)
    assert {
        "read(str)",
        "write_value",
        "read back",
        "read again",
        "CountFormat",
        "digit_name",
    } <= set(first)
    survivors = []
    for name, case in sorted(first.items()):
        if name.startswith("by "):
            continue

        def flip(member: str, tallied: str, outcome: Outcome, name: str = name) -> Outcome:
            if tallied != name:
                return outcome
            return Outcome(raised=RuntimeError()) if outcome.ok else Outcome(value=object())

        hub.plant = Plant(answer=flip)
        if not judged(hub, case):
            survivors.append(name)
        hub.plant = Plant()
    assert not survivors, survivors


def test_an_entry_left_out_is_a_fault_of_the_reader(tmp_path: Path) -> None:
    """The entry points asked of a case, and the formats each is asked of, are held to those its
    shape requires, both ways."""
    hub = _hub(tmp_path)
    case = next(c for c in hub.cases if c.id == "count-reads.a.1")
    for name in (
        "read",
        "try_read",
        "read_str",
        "write",
        "is_writable_value",
        "read back",
        "write_str",
    ):
        hub.plant = Plant(drop=frozenset({name}))
        differs = judge_case(hub, case)
        assert any(d.startswith(f"the shape asks {name}") for d in differs), (name, differs)
    for step, asked in (("standard", "STANDARD"), ("callers", "CountFormat with the reader's")):
        hub.plant = Plant(skip=frozenset({step}))
        differs = judge_case(hub, case)
        assert any(d.startswith(f"the shape asks by {asked}") for d in differs), differs
    hub.plant = Plant()
    refused = next(c for c in hub.cases if c.id == "count-options.bad.1")
    hub.plant = Plant(skip=frozenset({"callers"}))
    assert judge_case(hub, refused)
    hub.plant = Plant()
    asks_more = adapter(tmp_path).formats["digit-name"]
    more = replace(asks_more, more_required=lambda case: [])
    hub = _hub(tmp_path, formats={**adapter(tmp_path).formats, "digit-name": more})
    case = next(c for c in hub.cases if c.format == "digit-name")
    assert any("which the shape does not ask" in d for d in judge_case(hub, case))


def test_the_value_read_is_of_the_raising_read(tmp_path: Path) -> None:
    """The value a write is asked of is read by the adapter's value read, or the first that
    raises: a text it refuses is no value."""
    hub = _hub(tmp_path)
    fa = hub.adapter.formats["count"]
    refused = value_read(hub, replace(fa, value_read=None), made_up.CountFormat(), "1x")
    assert isinstance(refused.raised, made_up.MadeSyntaxError)
    assert value_read(hub, fa, made_up.CountFormat(), "12").value == made_up.Count(12)


def test_the_read_back_and_the_write_again_are_of_the_case_s_options(tmp_path: Path) -> None:
    """The text written is read back by a format of the options that wrote it, here a
    ``max_length`` of 9 that the default does not admit; and a value read again is written under
    all the case's options, where a length the case sets wins over the constraint refused."""
    hub = _hub(tmp_path)
    by_id = {c.id: c for c in hub.cases}
    assert judge_case(hub, by_id["count-options.long.3"]) == []
    assert judge_case(hub, by_id["count-options.again.1"]) == []
    with planted("write-no-length"):
        line = _line(tmp_path)
    _fails_by(line, "count-options.again.1", "write again refused with constraint MAX: another")


# The figures of the made-up suite, stated by hand, and counted from its cases by a count that
# shares no code with the reader.


def _forms(prefix: str, figure: int, ranged_str: int, empty: int) -> dict[str, int]:
    """A read's times in each form: of a ``str`` and of octets, and among a text's own characters
    less the ``empty`` texts, which have none."""
    out = {f"{prefix}(str)": ranged_str, f"{prefix}(a range of a str)": ranged_str}
    out[f"{prefix}(a str whose methods lie)"] = ranged_str
    out[f"{prefix}(a range of a str beside lone surrogates)"] = ranged_str
    for form in _OCTET_FORMS:
        out[f"{prefix}({form})"] = figure
    out[f"{prefix}(a range of a str {CONTINUED})"] = ranged_str - empty
    out[f"{prefix}(a range of bytes {CONTINUED})"] = figure - empty
    return out


_OCTET_FORMS = (
    "bytes",
    "bytearray",
    "memoryview",
    "a memoryview of a part",
    "a bytes whose methods lie",
    "a range of bytes",
    "a range of a bytearray",
    "a range of a memoryview",
)

FIGURES = Counts(
    run=39,
    skipped={},
    asked={
        "CountFormat": 2,
        "CountFormat with the reader's refusals": 2,
        "by CountFormat": 2357,
        "by CountFormat with the reader's refusals": 2357,
        "by STANDARD": 1363,
        "by WordFormat": 168,
        "by DigitReader": 161,
        "digit_name": 2,
        **_forms("is_valid", 66, 63, 5),
        **_forms("read", 66, 63, 5),
        **_forms("try_read", 58, 55, 3),
        **_forms("read_value", 58, 55, 3),
        **_forms("read_int", 58, 55, 3),
        **_forms("read_str", 58, 55, 3),
        **_forms("read_end", 58, 55, 3),
        **_forms("read_digits", 12, 11, 1),
        **_forms("why", 8, 8, 2),
        "write_str": 55,
        "write_str(a range of a str)": 55,
        "is_writable_str": 55,
        "is_writable_str(a range of a str)": 55,
        "write": 31,
        "is_writable": 31,
        "write_value": 43,
        "is_writable_value": 43,
        "write again": 4,
        "is_writable again": 4,
        "write_value again": 4,
        "is_writable_value again": 4,
        "read back": 9,
        "read again": 2,
    },
)
"""The cases judged and each question's times over the made-up suite, as ``_counted`` counts
them: 21 texts of ``count`` and 4 of ``word``, each asked of two formats or of three where it sets
no option, and the one difference judged twice."""

_READS = {
    "count": ("read", "try_read", "is_valid", "read_value", "read_int", "read_str", "read_end"),
    "word": ("read", "why", "is_valid"),
}
_WRITES = {
    "count": ("write", "is_writable", "write_value", "is_writable_value"),
    "word": ("write_value", "is_writable_value"),
}
_FACTORY = {"count": "CountFormat", "word": "WordFormat"}
_CALLERS = "CountFormat with the reader's refusals"


def _judgments(case: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """A case as each judgment of it states it: the one difference twice, as the hub and the
    port answer it."""
    yield case
    if case["id"] == "count-reads.differs.1":
        port = {k: v for k, v in case.items() if k != "refused"}
        yield {**port, "accepted": {"n": 7}, "written": "7"}


def _counted(cases: Cases) -> Counter[str]:
    """Each question the reader asks of the made-up library, counted from the cases by the rules
    of ``FIGURES``: no function of ``suite.py`` is called."""
    out: Counter[str] = Counter()
    for family in cases.values():
        for raw in family:
            for case in _judgments(raw):
                _count_case(case, out)
    return out


def _count_case(case: dict[str, Any], out: Counter[str]) -> None:
    kind = case["format"]
    options = case.get("options")
    refused = case.get("refused") or {}
    if kind == "digit-name":
        out["digit_name"] += 1
        return
    if refused.get("options"):
        out["CountFormat"] += 1
        out[_CALLERS] += 1
        return
    formats = [_FACTORY[kind]]
    if options is None:
        formats.append("STANDARD")
    if kind == "count":
        formats.append(_CALLERS)

    def ask(name: str, of: list[str] = formats) -> None:
        for each in of:
            out[name] += 1
            out[f"by {each}"] += 1

    if "value" in case:
        n = case["value"].get("n", 0)
        for name in _WRITES[kind]:
            if name in ("write", "is_writable") and not 0 <= n <= made_up.RANGE:
                continue
            ask(name)
        return
    text = case.get("input")
    if isinstance(text, list):
        text = "".join(map(chr, text))
    forms = (
        [
            "str",
            "a str whose methods lie",
            "a range of a str",
            "a range of a str beside lone surrogates",
        ]
        if text is not None
        else []
    )
    forms += [f"a range of a str {CONTINUED}"] if text else []
    lone = text is not None and any(0xD800 <= ord(c) <= 0xDFFF for c in text)
    if "octets" in case or (text is not None and not lone):
        forms += _OCTET_FORMS
        if text if text is not None and not lone else case.get("octets"):
            forms.append(f"a range of bytes {CONTINUED}")
    for form in forms:
        for name in _READS[kind]:
            ask(f"{name}({form})")
        if kind == "count" and options is None:
            ask(f"read_digits({form})", ["DigitReader"])
    if kind == "count" and text is not None:
        for name in ("write_str", "is_writable_str"):
            ask(name)
            ask(f"{name}(a range of a str)")
    if not refused and "written" in case:
        for name in _WRITES[kind]:
            ask(name)
        if _broken(case):
            for name in _WRITES[kind]:
                ask(name, ["CountFormat", _CALLERS])
        out["read back"] += 1
    if refused.get("constraint") == "max":
        out["read again"] += 1
        for name in _WRITES[kind]:
            ask(f"{name} again")


def _broken(case: dict[str, Any]) -> bool:
    """Whether the text written of a count breaks a length its case sets: each such case of the
    made-up suite sets the bound it breaks, so that the bound is lifted and written by two more
    formats."""
    options = case.get("options") or {}
    count = len(case["written"])
    return bool(count < options.get("min_length", 0) or count > options.get("max_length", 8))


def test_the_figures_of_the_made_up_suite_are_counted_by_hand(tmp_path: Path) -> None:
    """The figures stated by hand are those the cases count to, and a run held to figures one off
    them has a fault of each, by its name."""
    assert _counted(CASES) == Counter(FIGURES.asked)
    assert run(_hub(tmp_path, counts=FIGURES)).ok
    for name in sorted(FIGURES.asked)[::5]:
        wrong = replace(FIGURES, asked={**FIGURES.asked, name: FIGURES.asked[name] - 1})
        _faults_by(run(_hub(tmp_path, counts=wrong)).faults, f"the run asked {name} ")
    more = replace(FIGURES, run=FIGURES.run + 1)
    _faults_by(run(_hub(tmp_path, counts=more)).faults, "the run judged 39 cases")
    skipped = replace(FIGURES, skipped={"octets": 2})
    _faults_by(run(_hub(tmp_path, counts=skipped)).faults, "the run skipped {}")
    unasked = replace(FIGURES, asked={**FIGURES.asked, "more": 1})
    _faults_by(run(_hub(tmp_path, counts=unasked)).faults, "the run asked more 0 times")
    # A run of some cases alone holds no figure, no name of the package and no difference.
    hub = _hub(tmp_path, counts=FIGURES)
    for family in hub.families:
        family.cases = family.cases[:1]
    assert run(hub, whole=False).ok


# 2. The README is read, not restated, and held to the listing both ways; the pin.


def _row(old: str, new: str) -> Callable[[str], str]:
    return lambda text: text.replace(old, new)


_DIGITS = "| `max_digits` | `count` | `CHARACTER` |"
_UNBROKEN = "\n## The constraints no write breaks\n\n| Constraint | Of | Why |\n|---|---|---|\n"
README_PLANTS: list[tuple[str, Callable[[str], str], tuple[str, ...]]] = [
    ("another version", _row("version 3 of", "version 2 of"), ("the suite is of version 2",)),
    (
        "no version",
        _row("The cases are written to version 3 of the case format.\n", ""),
        ("the README states 0 versions",),
    ),
    (
        "a capability's count",
        _row("| `octets` | 2 |", "| `octets` | 3 |"),
        ("the capability octets marks 2 cases, and the README's table 3",),
    ),
    (
        "a capability's row",
        _row("| `words` | 6 | made up |\n", ""),
        ("the capability words marks 6 cases, and the README's table no row",),
    ),
    (
        "a family's count",
        lambda t: t.replace(
            "| [`words`](words.json) | 6 |", "| [`words`](words.json) | 5 |"
        ).replace("| Total | 39 |", "| Total | 38 |"),
        ("the family words holds 6 cases, and the README 5",),
    ),
    ("the total", _row("| Total | 39 |", "| Total | 1 |"), ("its families' total is 1",)),
    (
        "a ceiling",
        _row("| `count` | 8 | 64 |", "| `count` | 8 | 63 |"),
        ("the ceiling of max_length of count is 63, not eight times its default 8",),
    ),
    (
        "no ceiling of a max_length",
        _row("| `count` | 8 | 64 |", ""),
        ("its ceilings of max_length have no row of count",),
    ),
    (
        "a limit's bound",
        _row("| a count | 2^31 - 1 |", "| a count | many |"),
        ("its limit RANGE has the bound many, no figure this reader reads",),
    ),
    (
        "a limit's row",
        _row("| `RANGE` | `count` | a count | 2^31 - 1 |\n", "| `RANGE` | `word` | a | 1 |\n"),
        (
            "its table The limits gives word the limit RANGE, which the adapter's listing",
            "the adapter's listing gives count the limit RANGE, which no row of its table",
            "its limit RANGE is neither a reason nor a constraint of word",
            "case count-reads.limit.1: ",
            "the listing gives word RANGE, which no case of it states",
        ),
    ),
    (
        "a limit of a writer's reason alone",
        _row("| `RANGE` | `count` | a count | 2^31 - 1 |\n", "| `NEGATIVE` | `count` | a | 1 |\n"),
        (
            "its limit NEGATIVE is a writer's reason of count alone",
            "its limit NEGATIVE is neither a reason nor a constraint of count",
            "the limit NEGATIVE, which the adapter's listing does not state",
            "the limit RANGE, which no row of its table The limits does",
            "case count-reads.limit.1: ",
        ),
    ),
    (
        "a writer's reason's row",
        _row("| `NEGATIVE` | `count` | a count below zero |\n", ""),
        (
            "the adapter's listing gives count the writer's reason NEGATIVE, which no row",
            "case count-writes.w.2: the format has no reason 'NEGATIVE'",
        ),
    ),
    (
        "a writer's reason's formats",
        _row("| `RANGE` | `count` | a count past", "| `RANGE` | `word` | a count past"),
        (
            "the adapter's listing gives count the writer's reason RANGE, which no row",
            "its table The writer's reasons gives word the writer's reason RANGE",
            "the capability RANGE marks 0 cases",
            "the listing gives word RANGE, which no case of it states",
        ),
    ),
    (
        "a writer's option",
        _row("| `allow_plus` | `count` |\n", "| `allow_plus` | `word` |\n"),
        (
            "its table The writer's options gives word the writer's option allow_plus",
            "the adapter's listing gives count the writer's option allow_plus, which no row",
            "its The writer's options names allow_plus, no option of word",
            "its tables give word the option allow_plus, which its listing lacks",
        ),
    ),
    (
        "a digit bound's row",
        _row(_DIGITS, "| `max` | `count` | `CHARACTER` |"),
        (
            "the adapter's listing gives count the bound of a run of digits max_digits of",
            "its table The bounds of a run of digits gives count the bound of a run of digits max",
        ),
    ),
    (
        "a digit bound's reason",
        _row(_DIGITS, "| `max_digits` | `count` | `OTHER` |"),
        (
            "its reason of a run of digits OTHER is no reason of count",
            "gives count the bound of a run of digits max_digits of OTHER, which the adapter's",
            "the adapter's listing gives count the bound of a run of digits max_digits of CHAR",
            "its tables state the reason OTHER, which the adapter's listing lacks",
            "its tables give count the reason OTHER, which its listing lacks",
        ),
    ),
    (
        "a digit bound of no option",
        _row(_DIGITS, f"{_DIGITS}\n| `max_plus` | `count` | `CHARACTER` |"),
        (
            "its bound of a run of digits max_plus is no option of count",
            "the bound of a run of digits max_plus of CHARACTER, which the adapter's listing",
            "its tables state the option max_plus, which the adapter's listing lacks",
            "its tables give count the option max_plus, which its listing lacks",
        ),
    ),
    (
        "a bound of exact value",
        _row(
            "## The reasons\n",
            "## The bounds of a text's exact value\n\n| Option | Of |\n|---|---|\n"
            "| `max` | `count` |\n\n## The reasons\n",
        ),
        ("its table The bounds of a text's exact value gives count the bound of exact value max",),
    ),
    (
        "a constraint no write breaks",
        _row("## The reasons\n", f"{_UNBROKEN}| `max` | `count` | made up |\n\n## The reasons\n"),
        ("its table The constraints no write breaks gives count the constraint no write breaks",),
    ),
    (
        "a reason's formats",
        _row("| `EMPTY` | `count`, `word` |", "| `EMPTY` | `count` |"),
        ("the adapter lists the reason EMPTY of word, which no row gives it",),
    ),
    (
        "a row given to all, miscounted",
        _row("| `EMPTY` | `count`, `word` |", "| `EMPTY` | all two |"),
        (
            "its row of EMPTY gives it to all 2, of 3 formats",
            "its tables give digit-name the reason EMPTY, which its listing lacks",
        ),
    ),
    (
        "a reason the listing lacks",
        _row(
            "| `EMPTY` | `count`, `word` |", "| `EMPTY` | `count`, `word` |\n| `EXTRA` | `count` |"
        ),
        (
            "its tables state the reason EXTRA, which the adapter's listing lacks",
            "its tables give count the reason EXTRA, which its listing lacks",
        ),
    ),
    (
        "an option's row",
        _row("| `max` | `count` | a count |\n", ""),
        (
            "the adapter lists the option max, which no table of the README states",
            "the adapter lists the constraint max, which no table of the README states",
            "the adapter lists the option max of count, which no row gives it",
        ),
    ),
    (
        "a format's row",
        _row("| `word` | ASCII lower-case letters | `word` |\n", ""),
        ("the adapter lists the format word, which no table of the README states",),
    ),
    (
        "a section neither read nor stated",
        _row("## The names of digits", "## The digits"),
        (
            "its section The digits is neither read by the reader nor stated by the adapter",
            "the adapter states the section The names of digits, which the README has not",
        ),
    ),
    (
        "the contract's markers",
        _row("<!-- common: end -->\n", ""),
        ("it does not hold the contract once, between its two markers",),
    ),
    (
        "a heading twice",
        lambda t: t + "\n## The formats\n",
        ("its heading The formats is given 2 times",),
    ),
]


@pytest.mark.parametrize(
    ("name", "plant", "words"), README_PLANTS, ids=[p[0] for p in README_PLANTS]
)
def test_each_plant_of_the_readme_is_a_fault_of_its_hold(
    name: str, plant: Callable[[str], str], words: tuple[str, ...], tmp_path: Path
) -> None:
    """Each table and figure of the README, planted, is a fault of the hold that reads it, held
    to the adapter's listing or to the suite; any other fault fails the test."""
    write_hub(tmp_path)
    _readme(tmp_path, plant)
    hub = open_hub(adapter(tmp_path), tmp_path)
    faults = run(hub, figures=False).faults
    _faults_by([f.removeprefix("README.md: ") for f in faults], *words)


def test_a_constraint_no_write_breaks_of_a_format_that_writes_no_value_is_a_fault(
    tmp_path: Path,
) -> None:
    write_hub(tmp_path)
    _readme(
        tmp_path,
        _row("## The reasons\n", f"{_UNBROKEN}| `max` | `count` | made up |\n\n## The reasons\n"),
    )
    count = adapter(tmp_path).formats["count"]
    unwritten = replace(count, listing=replace(count.listing, writes_value=False))
    made = adapter(tmp_path, formats={**adapter(tmp_path).formats, "count": unwritten})
    _faults_by(
        open_hub(made, tmp_path).faults,
        "README.md: its format count writes no value, and has a row of The constraints no write",
        "case count-writes.",
        "gives count the constraint no write breaks max, which the adapter's listing does not",
    )


def test_a_readme_that_is_no_utf8_and_a_file_nested_past_reading_are_faults(
    tmp_path: Path,
) -> None:
    write_hub(tmp_path)
    readme = tmp_path / "conformance" / "cases" / "README.md"
    readme.write_bytes(b"\xff" + readme.read_bytes())
    _faults_by(open_hub(adapter(tmp_path), tmp_path).faults, "README.md: it is no UTF-8")
    write_hub(tmp_path)
    nested = tmp_path / "conformance" / "cases" / "words.json"
    nested.write_text("[" * 100_000 + "]" * 100_000 + "\n", encoding="ascii")
    hub = open_hub(adapter(tmp_path), tmp_path)
    file_faults = [f"{family.name}: {f}" for family in hub.families for f in family.faults]
    _faults_by(file_faults, "words.json: its JSON is nested past what the reader reads")


def test_each_section_of_the_readme_is_read_or_stated(tmp_path: Path) -> None:
    """Each section outside the contract the reader does not read by its heading is stated by the
    adapter, with the questions it asks of it, held to the times the run asks them, or why it asks
    none; and each section the adapter states is the README's."""
    sections = dict(adapter(tmp_path).sections)
    fewer = {k: v for k, v in sections.items() if k != "The reasons"}
    _faults_by(
        _hub(tmp_path, sections=fewer).faults,
        "its section The reasons is neither read by the reader nor stated by the adapter",
    )
    absent = {**sections, "The absent": "made up"}
    _faults_by(
        _hub(tmp_path, sections=absent).faults,
        "the adapter states the section The absent, which the README has not",
    )
    unsaid = {**sections, "The reasons": ""}
    _faults_by(_hub(tmp_path, sections=unsaid).faults, "and not why it asks nothing")
    empty = {**sections, "The names of digits": {}}
    _faults_by(_hub(tmp_path, sections=empty).faults, "The names of digits with no question")
    wrong = {**sections, "The names of digits": {"digit_name": 3}}
    _faults_by(
        run(_hub(tmp_path, counts=FIGURES, sections=wrong)).faults,
        "the run asked digit_name, of the section The names of digits, 2 times, and the adapter"
        " states 3",
    )
    fewer = {**sections, "The names of digits": {"digit_name": 1}}
    _faults_by(
        run(_hub(tmp_path, counts=FIGURES, sections=fewer)).faults,
        "the run asked digit_name, of the section The names of digits, 2 times, and the adapter"
        " states 1",
    )
    line = run(_hub(tmp_path, counts=FIGURES))
    assert "the section The names of digits is asked through digit_name 2 times" in line.notes
    claimed = [n for n in line.notes if n.startswith("NOT HELD: ")]
    assert claimed[0].startswith("NOT HELD: 8 claims of the adapter and objects the run read")
    assert "NOT HELD: count: write: 2 values declined by the adapter" in claimed
    assert line.notes[: len(claimed)] == claimed
    assert "NOT HELD: the section The reasons: its table of the reasons, read and held to the" in (
        "\n".join(claimed)
    )


def test_the_listing_is_held_to_the_readme_both_ways(tmp_path: Path) -> None:
    formats = adapter(tmp_path).formats
    count = formats["count"]
    more = replace(count.listing, reasons={**count.listing.reasons, "UNTABLED": True})
    _faults_by(
        _hub(tmp_path, formats={**formats, "count": replace(count, listing=more)}).faults,
        "README.md: the adapter lists the reason UNTABLED, which no table of the README states",
        "README.md: the adapter lists the reason UNTABLED of count, which no row gives it",
        "the listing gives count UNTABLED, which no case of it states",
    )
    # A name the README states in prose, placed under the section that names it, is no fault of the
    # tables; placed under one that names it not, it is.
    write_hub(tmp_path)
    _readme(
        tmp_path, lambda t: t.replace("## The options\n", "## The options\n\n`UNTABLED` too.\n")
    )
    stated = adapter(
        tmp_path,
        formats={**formats, "count": replace(count, listing=more)},
        uncased={"count": {"UNTABLED": "prose"}, "word": {}},
    )
    assert not open_hub(
        replace(stated, untabled={"reason UNTABLED": "The options"}), tmp_path
    ).faults
    _faults_by(
        open_hub(replace(stated, untabled={"reason UNTABLED": "The formats"}), tmp_path).faults,
        "README.md: the adapter places the reason UNTABLED under The formats, which names it not",
    )
    # A name a listing gives that no case of its format states is a fault, but where the adapter
    # says why no case can; and why no case states a name that a case states is a fault.
    fewer = _cases(lambda c: c["count-options"].remove(_case(c, "count-options.max.1")))
    fewer["count-writes"].remove(_case(fewer, "count-writes.w.4"))
    fewer["count-options"].remove(_case(fewer, "count-options.again.1"))
    _faults_by(
        _hub(tmp_path, fewer).faults,
        "the listing gives count max, which no case of it states",
        "the capability write_options marks",
        "the adapter states the figures of count's option max, which every case sets to an",
    )
    said = {"count": {"max": "made up"}, "word": {}}
    _faults_by(
        _hub(tmp_path, uncased=said).faults, "the adapter says no case of count states max, and"
    )
    _faults_by(
        _hub(tmp_path, uncased={"count": {"absent": "made up"}, "word": {}}).faults,
        "the adapter says why no case of count states absent, no name of it",
    )


def test_a_checkout_at_another_commit_or_none_is_a_fault(tmp_path: Path) -> None:
    write_hub(tmp_path, pin="2" * 40)
    _faults_by(open_hub(adapter(tmp_path), tmp_path).faults, "the checkout is at 2222")
    (tmp_path / "PIN").unlink()
    _faults_by(open_hub(adapter(tmp_path), tmp_path).faults, "states no commit in PIN")


def test_a_git_checkout_is_held_by_its_own_commit(tmp_path: Path) -> None:
    """A git checkout of the hub, as the environment may name, is held by its ``HEAD`` and holds
    no ``PIN``: a ``PIN`` beside it is not read, a ``HEAD`` other than the pin is a fault though
    a ``PIN`` states the pin, and so is a change under ``conformance/`` that the commit does not
    hold, tracked or not, ignored, or hidden from ``git status`` by an index flag; a checkout whose
    commit git cannot read is a fault."""
    root = write_hub(tmp_path / "hub")
    (root / "PIN").unlink()

    def git(*args: str) -> str:
        done = subprocess.run(
            ["git", "-c", "user.name=reader", "-c", "user.email=reader", "-C", str(root), *args],
            capture_output=True,
            text=True,
            check=True,
        )
        return done.stdout.strip()

    git("init", "-q")
    git("add", "-A")
    git("commit", "-q", "--no-gpg-sign", "-m", "the made-up suite")
    head = git("rev-parse", "HEAD")
    made = adapter(tmp_path, pin=head)
    assert pin_faults(made, root) == []
    assert not [f for f in open_hub(made, root).faults if "checkout" in f]
    (root / "PIN").write_text("1" * 40 + "\n", encoding="ascii")
    assert pin_faults(made, root) == []
    assert pin_faults(adapter(tmp_path, pin="1" * 40), root) == [
        f"the checkout is at {head}, not {'1' * 40}"
    ]
    readme = root / "conformance" / "cases" / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    changed = f"the checkout at {root} holds changes to conformance/ that its commit does not"
    assert pin_faults(made, root) == [changed]
    git("checkout", "-q", "--", ".")
    (root / "conformance" / "cases" / "more.json").write_text("{}", encoding="ascii")
    assert pin_faults(made, root) == [changed]
    (root / "conformance" / "cases" / "more.json").unlink()
    assert pin_faults(made, root) == []
    # A change that an index flag or an ignore hides from ``git status`` is a change still.
    for flag in ("--assume-unchanged", "--skip-worktree"):
        git("update-index", flag, "conformance/cases/README.md")
        readme.write_text(readme.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        assert git("status", "--porcelain", "--", "conformance") == ""
        assert pin_faults(made, root) == [changed]
        git("update-index", flag.replace("--", "--no-", 1), "conformance/cases/README.md")
        git("checkout", "-q", "--", ".")
    assert pin_faults(made, root) == []
    (root / ".gitignore").write_text("*.extra\n", encoding="ascii")
    (root / "conformance" / "cases" / "more.extra").write_text("{}", encoding="ascii")
    assert pin_faults(made, root) == [changed]
    (root / "conformance" / "cases" / "more.extra").unlink()
    assert pin_faults(made, root) == []
    # A link committed, with a file of its target's text in its place, is a change still.
    link = root / "conformance" / "cases" / "link"
    link.symlink_to("README.md")
    git("add", "-A")
    git("commit", "-q", "--no-gpg-sign", "-m", "a link")
    linked = adapter(tmp_path, pin=git("rev-parse", "HEAD"))
    assert pin_faults(linked, root) == [changed]
    link.unlink()
    link.write_text("README.md", encoding="ascii")
    git("update-index", "--assume-unchanged", "conformance/cases/link")
    assert pin_faults(linked, root) == [changed]
    git("update-index", "--no-assume-unchanged", "conformance/cases/link")
    git("rm", "-q", "-f", "conformance/cases/link")
    git("commit", "-q", "--no-gpg-sign", "-m", "no link")
    unlinked = adapter(tmp_path, pin=git("rev-parse", "HEAD"))
    assert pin_faults(unlinked, root) == []
    # A file made a link to a copy of itself outside conformance/ is a change too.
    (root / "README.copy").write_bytes(readme.read_bytes())
    git("update-index", "--assume-unchanged", "conformance/cases/README.md")
    readme.unlink()
    readme.symlink_to(root / "README.copy")
    assert pin_faults(unlinked, root) == [changed]
    readme.unlink()
    git("update-index", "--no-assume-unchanged", "conformance/cases/README.md")
    git("checkout", "-q", "--", ".")
    assert pin_faults(unlinked, root) == []
    # A file git cannot read to hash is not read as the commit's.
    readme.chmod(0)
    try:
        assert pin_faults(unlinked, root) == [changed]
    finally:
        readme.chmod(0o644)
    bare = tmp_path / "bare"
    (bare / ".git").mkdir(parents=True)
    assert pin_faults(made, bare) == [
        f"the checkout at {bare} is of git, and git reads no commit of it"
    ]


def test_the_environment_names_the_checkout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_hub(tmp_path / "there")
    made = adapter(tmp_path / "here")
    monkeypatch.setenv(made.variable, str(tmp_path / "there"))
    assert made.variable == "LTR8_HUB_MADE_UP"
    assert not open_hub(made).faults
    monkeypatch.delenv(made.variable)
    assert open_hub(made).faults


def test_the_readme_s_figures_are_read_as_the_hub_s_tool_reads_them() -> None:
    assert bound_of("2^63 - 1") == (2**63 - 1, 2**63 - 1)
    assert bound_of("nine digits") == (9, 9)
    assert bound_of("-6176 to 6144") == (-6176, 6144)
    assert bound_of("-2^63 to 2^63 - 1") == (-(2**63), 2**63 - 1)
    assert bound_of("many") is None
    assert bound_of("9 to 1") is None


# 3. A refusal held whole.


def test_a_library_cause_is_held_as_a_refusal_in_turn(tmp_path: Path) -> None:
    with planted("cause-library"):
        line = _line(tmp_path)
    assert line.ok, line.text()


def test_the_adapter_s_reading_of_a_refusal_is_held_to_its_class(tmp_path: Path) -> None:
    def misread(thrown: BaseException) -> PortRefusal | None:
        read = made_up._refusal(thrown)
        return (
            None
            if read is None
            else replace(read, kind="limit" if read.kind == "syntax" else read.kind)
        )

    _fails_by(_line(tmp_path, refusal=misread), "count-reads.r.1", "as limit, and its class is")

    def other_index(thrown: BaseException) -> PortRefusal | None:
        read = made_up._refusal(thrown)
        return None if read is None or read.index is None else replace(read, index=read.index - 1)

    _fails_by(_line(tmp_path, refusal=other_index), "count-reads.r.1", "and the error holds 1")


def test_a_refusal_of_no_module_of_the_library_fails(tmp_path: Path) -> None:
    syntax = (made_up.MadeSyntaxError, made_up.WordSyntaxError, ValueError)
    classes = {**adapter(tmp_path).refusal_classes, "syntax": syntax}

    def read(thrown: BaseException) -> PortRefusal | None:
        if type(thrown) is ValueError:
            return PortRefusal("syntax", "CHARACTER", index=1)
        return made_up._refusal(thrown)

    with planted("foreign"):
        line = _line(tmp_path, refusal_classes=classes, refusal=read)
    _fails_by(line, "count-reads.r.1", "the refusal ValueError is of builtins, no module of")


def test_refusal_differs_holds_each_part() -> None:
    port = PortRefusal("constraint", "MAX_LENGTH", count=9, bound=8)
    exact = Expected("constraint", "max_length", None, ("is", 9), (8,), True)
    assert refusal_differs(port, exact, None) is None
    assert refusal_differs(port, Expected("constraint", "max_length", None, ("is", 8), (8,)), None)
    assert refusal_differs(port, Expected("constraint", "max_length", None, ("is", 9), (7,)), None)
    assert refusal_differs(port, Expected("constraint", "min_length", None, ("is", 9)), None)
    assert refusal_differs(port, Expected("syntax", "MAX_LENGTH"), None)
    assert refusal_differs(
        replace(port, count=None), Expected("constraint", "max_length", None, ("is", 9)), None
    )
    assert refusal_differs(port, Expected("constraint", "max_length", None, ("absent",)), None)
    breaking = Expected("constraint", "max_length", None, ("breaks", "max_length", 8))
    assert refusal_differs(port, breaking, None) is None
    assert refusal_differs(
        port, Expected("constraint", "max_length", None, ("breaks", "max_length", 9)), None
    )
    assert refusal_differs(replace(port, bound=None), exact, None)
    syntax = PortRefusal("syntax", "CHARACTER", index=3)
    assert refusal_differs(syntax, Expected("syntax", "CHARACTER", 3), None) is None
    assert refusal_differs(syntax, Expected("syntax", "CHARACTER", 2), None)
    assert refusal_differs(syntax, Expected("syntax", "CHARACTER", None), None)
    assert refusal_differs(replace(syntax, index=None), Expected("syntax", "CHARACTER", 3), None)
    assert refusal_differs(syntax, Expected("syntax", "CHARACTER", ABSENT), None) is None
    assert refusal_differs(syntax, Expected("syntax", "CHARACTER", 3), "read")


# 4. A refusal holds nothing of the input.


def test_a_member_the_adapter_lists_for_no_refusal_fails(tmp_path: Path) -> None:
    fields = {k: v for k, v in adapter(tmp_path).refusal_fields.items() if k != "index"}
    line = _line(tmp_path, refusal_fields=fields)
    _fails_by(line, "count-reads.r.1", "holds the member index, which the adapter lists for no")
    fields = {**adapter(tmp_path).refusal_fields, "reason": "figure"}
    _fails_by(_line(tmp_path, refusal_fields=fields), "count-reads.r.1", "holds reason of str")
    fields = {**adapter(tmp_path).refusal_fields, "index": "words"}
    _fails_by(
        _line(tmp_path, refusal_fields=fields), "count-reads.r.1", "holds index of int, which is no"
    )


def test_the_input_s_octets_spelt_in_hexadecimal_are_found() -> None:
    """A run of three of the input's octets in a refusal's words is found in hexadecimal of either
    case, whole, separated, escaped, from an odd place as an integer's hexadecimal leaves it, and
    in a ``repr`` of octets; a run of decimal digits that is a figure the refusal carries is none,
    and neither is a run of two octets or a run the input does not hold."""
    octets = b"\x01\xff\x32\x10"
    runs = frozenset(octets[at : at + 3] for at in range(len(octets) - 2))
    given = Input((), frozenset(), "{}", frozenset(), runs=runs)
    held = "message holds a run of the input's octets in hexadecimal"
    for words in (
        f"near {octets.hex()}",
        f"near {octets.hex().upper()}",
        f"near {octets.hex(' ')}",
        f"near {octets.hex(':').upper()}",
        f"near 0x{octets.hex()}",
        f"near {int.from_bytes(octets, 'big'):x}",
        "near " + "".join(f"\\x{o:02x}" for o in octets),
        f"near {octets!r}",
        f"near {octets[1:]!r}",
    ):
        assert _words_faults("message", words, given, False) == [held], words
    for words in (f"near {octets[:2].hex()}", "near 01ff33", "near 01-ff", "near b'\\x01'"):
        assert _words_faults("message", words, given, False) == [], words
    digits = Input((), frozenset(), "{}", frozenset({"123456"}), runs=frozenset({b"\x12\x34\x56"}))
    assert _words_faults("message", "at 123456", digits, False) == []
    assert _words_faults("message", "at 123456", replace(digits, figures=frozenset()), False)


def test_a_figure_of_the_refusal_is_no_leak_of_the_text() -> None:
    """A text that is the figure the refusal carries is set aside by whole equality alone; a
    string the options state, by a message the same for the text altered; a whole text is found
    as written, and as its escapes write it."""
    given = Input((("123", "the whole text"),), frozenset(), "{}", frozenset({"123"}))
    assert not _words_faults("message", "bound 123", given, False)
    assert _words_faults("message", "bound 123", replace(given, figures=frozenset({"12"})), False)
    stated = replace(given, figures=frozenset(), stated='{"max": "123"}')
    assert _words_faults("message", "max 123", stated, False)
    assert not _words_faults("message", "max 123", stated, True)
    lone = Input((), frozenset({"\u00e9"}), "{}", frozenset())
    assert _words_faults("message", "at \u00e9", lone, False)
    assert _words_faults("message", "at \\xe9", lone, False)
    assert not _words_faults("message", "at 1", lone, False)
    escaped = Input((("1\\2x", "the whole text"),), frozenset(), "{}", frozenset())
    assert _words_faults("message", repr("1\\2x"), escaped, False) == [
        "message holds the whole text"
    ]


def _punctuated(cases: Cases) -> None:
    """Words refused at their first character that is no letter: the text of one holds a run of
    three characters of punctuation, ``~/%``, and the fixed words ``'~/'`` of one plant; the other
    begins with the part the adapter names, of punctuation that moving keeps, so that the moved
    text holds none of its reads, and it mixes punctuation with letters."""
    cases["words"].append(
        {
            "id": "words.r.4",
            "format": "word",
            "input": "ab~/%c'~/'",
            "refused": {"reason": "CHARACTER", "index": 2},
        }
    )
    cases["words"].append(
        {
            "id": "words.r.5",
            "format": "word",
            "input": "~/ab~%x",
            "refused": {"reason": "CHARACTER", "index": 0},
        }
    )
    cases["words"].append(
        {
            "id": "words.r.6",
            "format": "word",
            "input": "~/1~x",
            "refused": {"reason": "CHARACTER", "index": 0},
        }
    )
    cases["words"].append(
        {
            "id": "words.r.7",
            "format": "word",
            "input": " ~/x",
            "refused": {"reason": "CHARACTER", "index": 0},
        }
    )
    cases["words"].append(
        {
            "id": "words.r.8",
            "format": "word",
            "input": "~/\u00e9",
            "refused": {"reason": "CHARACTER", "index": 0},
        }
    )


def test_a_run_of_the_input_s_punctuation_a_refusal_holds_is_a_copy(tmp_path: Path) -> None:
    """A window of three code points of the input that no letter or digit is in, which moving the
    text's letters keeps, is a copy where the refusal's words hold it and no refusal of a text
    without it does: judged when the run ends, and the case leaves the cases passed."""
    cases = _cases(_punctuated)
    assert _line(tmp_path, cases).ok
    with planted("leak-punctuation"):
        line = _line(tmp_path, cases)
    _fails_by(line, "words.r.4", "holds '~/%', a run of the input with punctuation in it")
    assert line.passed == line.run - len(line.failed)
    assert set(line.failed) == {"words.r.4"}
    assert _line(tmp_path, cases).ok
    with planted("leak-punctuation-note"):
        noted = _line(tmp_path, cases)
    _fails_by(noted, "words.r.4", "refusal __notes__[0] holds '~/%', a run of the input")
    with planted("leak-mixed"):
        mixed = _line(tmp_path, cases)
    _fails_by(mixed, "words.r.5", "refusal message holds '~/a', a run of the input")
    _fails_by(mixed, "words.r.6", "refusal message holds '~/1', a run of the input")
    with planted("leak-lowered"):
        lowered = _line(tmp_path, cases)
    _fails_by(lowered, "words.r.5", "refusal message holds 'ab~', a run of the input")
    _fails_by(mixed, "words.r.4", "refusal changes with a part of the input the adapter names")
    with planted("leak-straddle"):
        straddled = _line(tmp_path, cases)
    _fails_by(straddled, "words.r.7", "refusal message holds ' ~/', a run of the input")
    with planted("leak-octets-mixed"):
        octets = _line(tmp_path, cases)
    _fails_by(octets, "words.r.4", "(bytes)'s refusal message holds 'ab~', a run of the input")


def test_a_library_s_own_words_of_punctuation_are_its_own(tmp_path: Path) -> None:
    """Words of the library's that hold punctuation are its own where a refusal of a text without
    them holds them, though the case's text holds them too; and a reason or a figure of letters
    and digits that the text holds is left to the hold of the text moved."""
    cases = _cases(_punctuated)
    with planted("own-punctuation"):
        assert _line(tmp_path, cases).ok


def test_a_library_s_own_words_of_the_text_in_either_case_are_its_own(tmp_path: Path) -> None:
    """Words of the library's that mix punctuation with letters, which every refusal of the case's
    text in either case holds, are its own: the text with its letters in the other case is refused
    alike and its words hold a window it does not; and a run past the part the adapter names is
    left to the hold of the moved text in the read it holds, and judged in every other."""
    cases = _cases(_punctuated)
    with planted("own-mixed"):
        assert _line(tmp_path, cases).ok
    with planted("held-mixed"):
        held = _line(tmp_path, cases)
    assert set(held.failed) == {"words.r.4"}
    _fails_by(held, "words.r.4", "STANDARD.read(str)'s refusal message holds \"c'~\"")
    assert not any("WordFormat.read(str)'s" in fault for fault in held.failed["words.r.4"])


def test_a_run_of_some_cases_judges_no_window_and_says_so(tmp_path: Path) -> None:
    """A run of some cases cannot tell the library's own words, so it judges no window, and its
    notes say so under NOT HELD."""
    hub = _hub(tmp_path, _cases(_punctuated))
    with planted("leak-punctuation"):
        line = run(hub, figures=False, whole=False)
    assert "words.r.4" not in line.failed
    assert any("NOT HELD: the windows of three code points" in n for n in line.notes)
    whole = _line(tmp_path).notes
    assert not any("NOT HELD: the windows" in n for n in whole)
    assert any("NOT HELD: a part of the input of one or two code points" in n for n in whole)


def test_a_window_is_of_printable_ascii_with_punctuation_in_it() -> None:
    """The windows of words judged: three code points each of printable ASCII, of which one at
    least is no letter or digit, so that a window of punctuation and letters is held where the
    moved text cannot hold it; a window of what the caller gave beside the input is neither a copy
    nor the library's own."""
    assert punctuated_windows("1, '~'") == frozenset({"1, ", ", '", " '~", "'~'"})
    assert punctuated_windows("abc 123 \u00e9") == frozenset({"bc ", "c 1", " 12", "23 "})
    TALLY.copied, TALLY.own, TALLY.mixed, TALLY.held = set(), set(), {}, {}
    note_windows("c", "r's refusal w", "x/a%", ["q/a%r"], ["q/a%r"])
    assert TALLY.copied == set()
    assert TALLY.mixed == {"c": {("r's refusal w", "/a%")}}
    assert TALLY.own == {"x/a"}
    assert window_faults() == {
        "c": [
            "r's refusal w holds '/a%', a run of the input with punctuation in it that no refusal"
            " of a text without it holds"
        ]
    }
    TALLY.held = {"c": {"v"}}
    assert "c" in window_faults()
    TALLY.held = {"c": {"r"}}
    assert window_faults() == {}
    assert swapped_case("xN--\u00e9") == "Xn--\u00e9"
    TALLY.mixed, TALLY.held = {}, {}
    TALLY.copied, TALLY.own = set(), set()
    note_windows("c", "w", "x ~/% y", ["a~"], ["a~/%"])
    assert TALLY.copied == set()
    assert "~/%" not in TALLY.own
    note_windows("c", "w", "x ~/% y", ["a~/%b"], ["a~/%b"])
    assert TALLY.copied == {("c", "w", "~/%")}
    note_windows("c", "w", "x ~/% y", ["ab"], ["ab"])
    assert {"~/%", " ~/", "/% "} <= TALLY.own
    TALLY.copied, TALLY.own = set(), set()
    note_windows("c", "w", "x '~/' y", ["a'~/'b"], ["a'~/'b"])
    assert window_faults() == {
        "c": [
            f"w holds {w!a}, a run of the input with punctuation in it that no refusal of a text"
            " without it holds"
            for w in ("'~/", "~/'")
        ]
    }
    note_windows("d", "w", "x '~/' y", ["zz"], ["zz"])
    assert window_faults() == {}
    given = Source((("a~", "the whole text"),), (b"o%%",), (("x~/%y", "the object read"),))
    assert {"x~/%y", "o%%"} <= set(gave_texts(given))
    viewed = Source((), (), ((memoryview(b"/~~"), "the object read"),))
    assert gave_texts(viewed) == ["/~~"]


def test_a_message_the_same_is_held_only_of_the_same_refusal(tmp_path: Path) -> None:
    """The text altered past the index is asked again: where its refusal is the same and its
    message is not, that is a fault; where its refusal is another, no message is compared."""
    hub = _hub(tmp_path)
    fa = hub.adapter.formats["count"]
    case = next(c for c in hub.cases if c.id == "count-reads.r.1")
    thrown = made_up.MadeSyntaxError("refused for CHARACTER at 1", "CHARACTER", 1)
    port = PortRefusal("syntax", "CHARACTER", index=1)
    source = Source((("1x", "the whole text"),))

    def again(message: str, reason: str) -> Callable[[], Outcome]:
        return lambda: Outcome(raised=made_up.MadeSyntaxError(message, reason, 1))

    other = again("refused for EMPTY", "EMPTY")
    assert leak_faults(hub, fa, case, "r", thrown, port, source, other) == []
    varies = again("refused for CHARACTER at one", "CHARACTER")
    assert leak_faults(hub, fa, case, "r", thrown, port, source, varies) == [
        "r's refusal message changes with the text where the refusal does not"
    ]


class _Bounded(ValueError):
    """A refusal made by hand: its message, its name, its bound and its count, in ``args``."""

    def __str__(self) -> str:
        return str(self.args[0])


class _Shown(_Bounded):
    """A refusal whose ``repr`` is its own: the host's spelling, with the input in the place of
    its bound."""

    def __repr__(self) -> str:
        return f"{type(self).__name__}('below min', 'min', -1659578234, None)"


class _Worded(_Bounded):
    """A refusal whose message is spelled apart from ``args[0]``: the input where the ``repr``
    of a refusal of the same figures spells its bound."""

    def __str__(self) -> str:
        return " " * repr(self).index(str(self.args[2])) + "-1659578234"


def test_a_figure_the_reader_expects_is_the_library_s_own_where_it_is_carried(
    tmp_path: Path,
) -> None:
    """The bound and the count the reader holds a refusal to, where its ``repr`` spells them as
    the integers of ``args`` they are, hold nothing of the input, though their digits are the
    input's; the input anywhere else in the refusal, or in a figure the reader does not expect,
    is held."""
    hub = _hub(tmp_path)
    fa = hub.adapter.formats["count"]
    case = next(c for c in hub.cases if c.id == "count-reads.r.1")
    text = "-1659578234"
    source = Source(((text, "the whole text"),))
    bound = -1659578233
    port = PortRefusal("constraint", "min", bound=bound)
    expected = Expected("constraint", "min", None, ("absent",), (bound,))

    def faults(
        thrown: BaseException, held: PortRefusal, want: Any, given: Source = source
    ) -> list[str]:
        TALLY.copied, TALLY.own, TALLY.mixed, TALLY.held = set(), set(), {}, {}
        out = leak_faults(hub, fa, case, "r", thrown, held, given, expected=want)
        return out + [w for found in window_faults().values() for w in found]

    window = (
        "r's refusal repr holds '-16', a run of the input with punctuation in it that no refusal"
        " of a text without it holds"
    )
    # (a) The bound shares the input's first characters, and the refusal carries it alone.
    carried = _Bounded("below min", "min", bound, None)
    assert faults(carried, port, expected) == []
    assert faults(carried, port, None) == [window]
    # (b) The same, and the refusal holds the input, or a window of it, elsewhere.
    assert window in faults(_Bounded("below min, read -165", "min", bound, None), port, expected)
    assert "r's refusal repr holds the whole text" in faults(
        _Bounded("below min", "min", bound, None, text), port, expected
    )
    # (c) A figure equal to the input, where the reader expects none, or another.
    equal = _Bounded("below min", "min", -1659578234, None)
    held = replace(port, bound=-1659578234)
    nothing = replace(expected, bounds=None)
    assert "r's refusal repr holds the whole text" in faults(equal, held, nothing)
    assert "r's refusal repr holds the whole text" in faults(
        equal, held, replace(expected, bounds=(5,))
    )
    # (d) The input is the bound, an exclusive bound met: the figure is the library's own once.
    met = -1659578234
    at = PortRefusal("constraint", "exclusive_min", bound=met)
    exclusive = Expected("constraint", "exclusive_min", None, ("absent",), (met,))
    assert faults(_Bounded("not after", "exclusive_min", met, None), at, exclusive) == []
    twice = faults(_Bounded("not after", "exclusive_min", met, met), at, exclusive)
    assert "r's refusal repr holds the whole text" in twice
    assert (
        faults(
            _Bounded("not after", "exclusive_min", met, 11),
            replace(at, count=11),
            replace(exclusive, count=("is", 11)),
        )
        == []
    )
    assert figure_spans(_Bounded("m", met), at, exclusive) == ((14, 25),)
    assert repr(_Bounded("m", met))[14:25] == str(met)
    assert figure_spans(_Bounded("m", met), at, None) is None
    assert found_outside("a-12b-12", "-12", ((1, 4),))
    assert not found_outside("a-12b", "-12", ((1, 4),))
    assert windows_outside("(-12, -12)", ((1, 4),)) == frozenset(
        {"(-1", "-12", "12,", "2, ", ", -", " -1", "12)"}
    )
    whole = "r's refusal repr holds the whole text"
    # A whole text that runs past the edge of a figure's spelling is held whole: only an
    # occurrence wholly within the spelling is the library's own.
    edge = Source((("-1659578233)", "the whole text"),))
    assert whole in faults(_Bounded("below min", "min", bound), port, expected, edge)
    # A refusal whose repr is its own, and not the host's of its args, has no span, and is held
    # as it is held with nothing expected, though the input stands where the bound would.
    shown = _Shown("below min", "min", bound, None)
    host = f"{type(shown).__name__}({', '.join(map(repr, shown.args))})"
    assert repr(shown).index(text) == host.index(str(bound))
    assert whole in faults(shown, port, expected)
    assert faults(shown, port, expected) == faults(shown, port, None)
    assert figure_spans(shown, port, expected) is None
    # The spans are of the repr alone: a message spelled apart from args[0], which holds the input
    # where the repr spells the bound, is held whole.
    worded = _Worded("below min", "min", bound, None)
    spans = figure_spans(worded, port, expected)
    assert spans is not None
    assert len(spans) == 1
    assert str(worded).index(text) == spans[0][0]
    assert "r's refusal message holds the whole text" in faults(worded, port, expected)
    # An integer equal to the port's count is the library's own only where the case states that
    # count: where it states none, or another, the input it spells is held.
    counted = _Bounded("below min", "min", bound, met)
    of_count = replace(port, count=met)
    assert whole in faults(counted, of_count, expected)
    assert whole in faults(counted, of_count, replace(expected, count=("is", 7)))
    assert faults(counted, of_count, replace(expected, count=("is", met))) == []


def test_altered_text_moves_the_last_letter_past_the_index() -> None:
    assert altered_text("1x", 0) == "1y"
    assert altered_text("19", 0) == "10"
    assert altered_text("1x", 1) is None
    assert altered_text("1\u00e9", 0) is None


def test_a_write_s_refusal_holds_nothing_of_the_value(tmp_path: Path) -> None:
    """Every string of a value is held, and a key where ``value_texts`` names it; a string set
    aside is of the class the adapter states, noted with its cases, and a fault where it states
    no class or the string is not of it."""
    word = adapter(tmp_path).formats["word"]
    keyed = _formats(tmp_path, "word", value_texts=lambda case, fields: [*fields, *fields.values()])
    with planted("leak-key"):
        assert _line(tmp_path).ok
        _fails_by(_line(tmp_path, formats=keyed), "words.v.2", "message holds a string of the")
    letters = ("a word of letters, which no caller gave", str.isalpha)
    narrowed = _formats(tmp_path, "word", value_texts=lambda case, fields: [], aside=letters)
    with planted("leak-value"):
        line = _line(tmp_path, formats=narrowed)
    assert line.ok, line.text()
    assert "set aside as no caller's text: 'Hidden', of words.v.2" in line.notes
    assert "word: the strings of a value it sets aside are a word of letters, which" in "\n".join(
        line.notes
    )
    unstated = _formats(tmp_path, "word", value_texts=lambda case, fields: [])
    _fails_by(
        _line(tmp_path, formats=unstated), "words.v.2", "sets aside 'Hidden', and the adapter"
    )
    digits = replace(word, value_texts=lambda case, fields: [], aside=("digits", str.isdigit))
    line = _line(tmp_path, formats={**adapter(tmp_path).formats, "word": digits})
    _fails_by(line, "words.v.2", "sets aside 'Hidden', which is not digits")
    wrong = _formats(tmp_path, "word", value_texts=lambda case, fields: ["not of the value"])
    _fails_by(_line(tmp_path, formats=wrong), "words.v.2", "no string or key of the value")


def test_a_write_s_text_is_held_where_the_adapter_cannot_spell_it(tmp_path: Path) -> None:
    """A refused write's refusal holds neither ``written`` nor the text the adapter spells: each
    alone."""
    unspelt = _formats(tmp_path, "count", spelling=None)
    with planted("write-leak"):
        line = _line(tmp_path, formats=unspelt)
        spelt = _line(tmp_path)
    _fails_by(line, "count-options.spelt.1", "CountFormat.write's refusal message holds the text")
    assert "count-writes.w.3" not in line.failed
    words = "CountFormat.write's refusal message holds the text the write would write"
    _fails_by(spelt, "count-writes.w.3", words)


def test_a_subclass_of_a_refusal_of_options_is_listed_to_pass(tmp_path: Path) -> None:
    """``options_refusal`` is exact: a library's own subclass of ``ValueError`` fails each case of
    options refused, named with the classes listed, until the adapter lists it."""
    with planted("options-subclass"):
        classes = (ValueError, TypeError, made_up.IncoherentLengths)
        listed = _line(tmp_path, formats=_formats(tmp_path, "count", options_refusal=classes))
    assert not listed.failed, listed.failed


def _handed_four(calls: Calls) -> tuple[Any, ...]:
    def value(*handed: Any) -> tuple[str, Any]:
        calls.append(handed)
        return ("answered", handed[3])

    return (value,)


def _through_four(result: Any, calls: Calls) -> dict[str, Any]:
    if len(calls) != 1 or result != ("answered", calls[0][3]):
        raise AssertionError(f"the value function was called {len(calls)} times")
    return {"n": calls[0][3]}


def test_what_a_value_function_is_handed_is_held(tmp_path: Path) -> None:
    """A value function handed the text and its range, as ``Read.handed`` places them, is held
    to be handed the object the read was given and the range asked: a copy of the range's text
    and ``(0, end - start)`` fail each form."""
    count = adapter(tmp_path).formats["count"]
    through = Read(
        "read_through", "raising", _handed_four, answer=_through_four, handed=Handed(4, (0, 1, 2))
    )
    unasked = {k: v for k, v in count.unasked.items() if k != "read_through"}
    formats = _formats(tmp_path, "count", reads=(*count.reads, through), unasked=unasked)
    line = _line(tmp_path, formats=formats)
    assert not line.failed, line.failed
    with planted("handed-copy"):
        line = _line(tmp_path, formats=formats)
    _fails_by(
        line,
        "count-reads.a.1",
        "CountFormat.read_through(a range of a str) handed the value function another text",
    )
    with planted("handed-range"):
        line = _line(tmp_path, formats=formats)
    _fails_by(
        line,
        "count-reads.a.1",
        "CountFormat.read_through(a range of a str) handed the value function the range (0, 2),"
        " expected (2, 4)",
    )
    assert not any("read_through(str)" in d for ds in line.failed.values() for d in ds)
    # Stated the value alone at the library's own arity, the text or a copy of it fails; stated a
    # value that may be a text, neither is held, and the read is noted.
    alone = replace(through, handed=Handed(4))
    alone_formats = _formats(tmp_path, "count", reads=(*count.reads, alone), unasked=unasked)
    words = "read_through(str) states the value alone and is handed the text"
    for plant in (None, "handed-copy"):
        with planted(plant) if plant else contextlib.nullcontext():
            line = _line(tmp_path, formats=alone_formats)
        assert any(words in d for d in line.failed["count-reads.a.1"]), line.failed
        assert not any("handed the value function" in d for ds in line.failed.values() for d in ds)
    shared = Given("bytes", b"", None, None, lambda at: at, "", True, bytes)
    assert handed_faults("r", Handed(1), shared, [HandedCall(0, (b"",), ())]) == []
    texted = replace(through, handed=Handed(4, value_is_text=True))
    line = _line(
        tmp_path, formats=_formats(tmp_path, "count", reads=(*count.reads, texted), unasked=unasked)
    )
    assert not line.failed, line.failed
    note = "NOT HELD: count: the read read_through states a value that may be a text"
    assert any(note in n for n in line.notes), line.notes


def test_a_read_given_a_value_function_states_what_it_is_handed(tmp_path: Path) -> None:
    """A read whose ``extra`` holds a callable states ``Read.handed``, the value alone or the text
    and its range too; a read with neither, a statement of no value function, too few arities,
    and a text placed beyond them are each a fault of the adapter that names the read."""
    count = adapter(tmp_path).formats["count"]
    value_read = next(r for r in count.reads if r.name == "read_value")
    others = tuple(r for r in count.reads if r.name != "read_value")

    def faults(entry: Read) -> list[str]:
        formats = _formats(tmp_path, "count", reads=(*others, entry))
        return _hub(tmp_path, formats=formats).faults

    assert not [f for f in faults(value_read) if "handed" in f]
    _faults_by(
        faults(replace(value_read, handed=None)),
        "the read read_value of count is given a value function and states not what it is"
        " handed (Read.handed)",
    )
    _faults_by(
        faults(replace(value_read, extra=lambda c: (0,))),
        "the read read_value of count states what a value function is handed, and is given none",
    )
    _faults_by(
        faults(replace(value_read, handed=Handed((1, 1)))),
        "the read read_value of count states 2 arities of 1 value functions",
    )
    _faults_by(
        faults(replace(value_read, handed=Handed(1, (0, 1, 2)))),
        "the read read_value of count places the text beyond the arguments",
    )


def test_a_check_of_a_write_may_take_a_range_the_write_does_not(tmp_path: Path) -> None:
    """A ``WriteText`` whose write takes no range and whose check does is asked so: the write of
    the text alone, and the check of the text and of a range of it, each held to the case's
    read; a check that reads outside its range fails the range's form alone."""
    entry = WriteText("write_whole", "is_writable_str", check_ranged=True)
    count = adapter(tmp_path).formats["count"]
    unasked = {**count.unasked, "write_str": "asked as write_whole"}
    del unasked["write_whole"]
    formats = _formats(tmp_path, "count", write_text=entry, unasked=unasked)
    line = _line(tmp_path, formats=formats)
    assert not line.failed, line.failed
    assert not line.faults, line.faults
    with planted("check-range-ignored"):
        line = _line(tmp_path, formats=formats)
    words = "is_writable_str(a range of a str) answered False, expected True"
    _fails_by(line, "count-reads.a.1", words)
    assert not any("write_whole(a range" in d for ds in line.failed.values() for d in ds)
    with planted("check-range-ignored"):
        whole = replace(entry, check_ranged=False)
        line = _line(
            tmp_path, formats=_formats(tmp_path, "count", write_text=whole, unasked=unasked)
        )
    assert not line.failed, line.failed


def test_the_surroundings_unstated_are_chosen_from_what_no_case_holds(tmp_path: Path) -> None:
    """An adapter that states no ``around`` is given one of characters no case of the format
    holds, and an ``around_octets`` of octets that share no run of three with a case's; a choice
    the adapter states is held as it stands, and a collision is a fault naming the character."""
    first = (
        AROUND_CHARACTERS[0][0] + AROUND_CHARACTERS[1][0],
        AROUND_CHARACTERS[0][1] + AROUND_CHARACTERS[1][1],
    )
    hub = _hub(tmp_path)
    assert around_of(hub.adapter.formats["count"]) == (
        first,
        (AROUND_OCTETS[0][0], AROUND_OCTETS[1][0]),
    )
    taken = AROUND_CHARACTERS[0][0] + AROUND_CHARACTERS[1][1]
    octets = AROUND_OCTETS[1][0][1:] + b"\xff"

    def held(cases: Cases) -> None:
        cases["count-reads"].append(
            {
                "id": "count-reads.r.9",
                "format": "count",
                "input": "1" + taken,
                "refused": {"reason": "CHARACTER", "index": 1},
            }
        )
        cases["count-reads"].append(
            {
                "id": "count-reads.octets.9",
                "format": "count",
                "octets": octets.hex(),
                "refused": {"reason": "CHARACTER", "index": 0},
            }
        )

    hub = _hub(tmp_path, _cases(held))
    assert not hub.faults, hub.faults
    assert not [f for family in hub.families for f in family.faults]
    assert {"count-reads.r.9", "count-reads.octets.9"} <= {c.id for c in hub.cases}
    (before, after), (low, high) = around_of(hub.adapter.formats["count"])
    assert (before, after) == (
        AROUND_CHARACTERS[0][1] + AROUND_CHARACTERS[1][0],
        AROUND_CHARACTERS[0][2] + AROUND_CHARACTERS[1][2],
    )
    assert (low, high) == (AROUND_OCTETS[0][0], AROUND_OCTETS[1][1])
    formats = _formats(tmp_path, "count", around=first)
    _faults_by(
        _hub(tmp_path, _cases(held), formats=formats).faults,
        f"the adapter's around of count shares {AROUND_CHARACTERS[0][0]!a} with count-reads.r.9",
    )


def test_the_surroundings_of_a_range_are_held(tmp_path: Path) -> None:
    """The surroundings of a range are such that a refusal that holds any part of them is found,
    and a read from 0 or to the end is wrong; a form of a range with none on a side is a fault."""
    for around, words in (
        (("", "\u00b6"), "the adapter's around of count is empty on a side"),
        (("a\u00a7", "\u00b6"), "the adapter's around of count holds a character of printable"),
        (("\u00a7", "\u00a7"), "the adapter's around of count holds a character on both sides"),
        (("\u00e9", "\u00b6"), "the adapter's around of count shares '\\xe9' with count-reads.r.4"),
    ):
        formats = _formats(tmp_path, "count", around=around)
        _faults_by(_hub(tmp_path, formats=formats).faults, words, "around of count shares")
    for octets, words in (
        ((b"\xff", b""), "the adapter's around_octets of count is empty on a side"),
        ((b"\xc3\xa9", b"\xfe"), "the adapter's around_octets of count may be UTF-8 at an edge"),
        ((b"\xff", b"\xa9\xfe"), "the adapter's around_octets of count may be UTF-8 at an edge"),
        (
            (b"\xa9\xff", b"\xfe\x41"),
            "the adapter's around_octets of count holds an octet of ASCII",
        ),
        ((b"\xff", b"\xfe\xff"), "the adapter's around_octets of count holds an octet on both"),
        (
            (b"\xf0\x9f\x98\xff", b"\xfe"),
            "around_octets of count shares a run with count-reads.r.5",
        ),
    ):
        formats = _formats(tmp_path, "count", around_octets=octets)
        _faults_by(_hub(tmp_path, formats=formats).faults, words)
    hub = _hub(tmp_path)
    fa = hub.adapter.formats["count"]
    case = next(c for c in hub.cases if c.id == "count-reads.a.1")
    ranged = next(g for g in givens(case, fa) if g.kind == "a range of a str")
    assert form_fault(ranged, None, "12") is None
    from_0 = replace(ranged, text="12\u00b6", pos=0, endpos=2)
    assert form_fault(from_0, None, "12") == (
        "the form a range of a str has no characters on a side of its range"
    )
    to_end = replace(ranged, text="\u00a712", pos=1, endpos=3)
    assert form_fault(to_end, None, "12") == (
        "the form a range of a str has no characters on a side of its range"
    )
    of_octets = next(g for g in givens(case, fa) if g.kind == "a range of bytes")
    unbounded = replace(of_octets, text=b"12\xfe", pos=0, endpos=2)
    assert form_fault(unbounded, None, "12") == (
        "the form a range of bytes has no octets on a side of its range"
    )
    utf8 = replace(of_octets, text=b"\xc3\xa912\xfe", pos=2, endpos=4)
    assert form_fault(utf8, None, "12") == (
        "the form a range of bytes has octets about it that may be UTF-8 at an edge"
    )
    high = replace(of_octets, text=b"\xfe12\xa9", pos=1, endpos=3)
    assert form_fault(high, None, "12") == (
        "the form a range of bytes has octets about it that may be UTF-8 at an edge"
    )


def test_the_walk_reaches_a_depth_of_eight_and_no_further() -> None:
    """Eight containers deep is held, the depth the header states, and nine is not: the limit is
    where it says."""
    eight = [made_up._nested("secret", 8)]
    nine = [made_up._nested("secret", 9)]
    assert any(held == "secret" for _, held in held_objects(eight[0], "args[3]"))
    assert not any(held == "secret" for _, held in held_objects(nine[0], "args[3]"))


def test_a_range_is_three_integers_and_a_long_container_is_read_in_part() -> None:
    """A ``range`` is read as its ``start``, ``stop`` and ``step`` and spells no run, however
    long; a container past the bound is read to its first 4,096 items, and noted by where."""
    given = Input(
        (("123", "the whole text"),),
        frozenset(),
        "{}",
        frozenset(),
        runs=frozenset({b"123"}),
        code_points=frozenset({(49, 50, 51)}),
    )
    TALLY.cut = Counter()
    started = time.monotonic()
    assert _held_faults("args[3]", range(-(2**63), 2**63), given, False) == []
    assert _held_faults("args[3]", range(49, 52), given, False) == []
    assert time.monotonic() - started < 1
    assert not TALLY.cut
    assert _held_faults("args[3]", [49, 50, 51], given, False) != []
    long = [0] * 4096 + [49, 50, 51]
    assert _held_faults("args[3]", long, given, False) == []
    assert TALLY.cut == Counter({"a list at args[3]": 1})
    assert _held_faults("args[3]", [0] * 4093 + [49, 50, 51], given, False) != []
    assert TALLY.cut == Counter({"a list at args[3]": 1})
    assert [at for at, _ in held_objects(range(49, 52), "r")] == [
        "r",
        "r.start",
        "r.stop",
        "r.step",
    ]
    assert len(list(held_objects([0] * 5000, "a"))) == 1 + 4096


def test_a_container_read_in_part_is_noted_as_not_held(tmp_path: Path) -> None:
    """Each container the walk read in part is listed under the heading of what is not held, by
    where, with the times."""
    hub = _hub(tmp_path)
    line = run(hub, figures=False)
    TALLY.cut = Counter({"a list at args[3]": 2})
    assert (
        "NOT HELD: a list at args[3] held more than 4096 items, and was read to them, 2 times"
        in notes(hub, line)
    )
    TALLY.cut = Counter()


def test_a_write_the_adapter_declines_is_noted_by_its_format(tmp_path: Path) -> None:
    """A value a write's ``args`` declines is the adapter's claim that the host type cannot hold
    it: the run's notes give, under the heading of what is not held, the count of the values each
    format's write declined, each time a value is written, and nothing of a write that declines
    none."""
    declining = Write(
        "write_value", lambda f, h: None if f["n"] > 2 else (f["n"],), "is_writable_value"
    )
    count = adapter(tmp_path).formats["count"]
    writes = (count.writes[0], declining)
    hub = _hub(tmp_path, formats=_formats(tmp_path, "count", writes=writes))
    line = run(hub, figures=False)
    declined = [n for n in line.notes if "declined by the adapter" in n]
    assert declined == [
        "NOT HELD: count: write: 1 values declined by the adapter",
        "NOT HELD: count: write_value: 14 values declined by the adapter",
    ]
    first = list(itertools.takewhile(lambda n: n.startswith("NOT HELD: "), line.notes))
    assert declined[0] in first

    def unmade(options: Any, callers: Any) -> Any:
        raise TypeError("no format")

    unasked = _formats(tmp_path, "count", writes=writes, make=unmade)
    faulted = run(_hub(tmp_path, formats=unasked), figures=False)
    assert not [n for n in faulted.notes if "declined by the adapter" in n]
    plain = run(_hub(tmp_path), figures=False)
    assert [n for n in plain.notes if "declined by the adapter" in n] == [
        "NOT HELD: count: write: 2 values declined by the adapter"
    ]


def test_the_source_of_a_range_of_octets_holds_its_surroundings_and_its_buffer(
    tmp_path: Path,
) -> None:
    """What a read of octets was given: the octets about the range as text, and the buffer a view
    of a part is of, held as the caller's own object by identity."""
    hub = _hub(tmp_path)
    fa = hub.adapter.formats["count"]
    case = next(c for c in hub.cases if c.id == "count-reads.octets.1")
    by_kind = {g.kind: g for g in givens(case, fa)}
    ranged = source_of(by_kind["a range of bytes"])
    larger = bytes(memoryview(by_kind["a range of bytes"].text)).decode("utf-8", "replace")
    assert (larger, "the octets about the range") in ranged.texts
    part = by_kind["a memoryview of a part"]
    source = source_of(part)
    base = part.text.obj
    assert any(held is base for held, as_ in source.objects if as_ == "the buffer read a part of")
    given = Input((), frozenset(), "{}", frozenset(), objects=source.objects)
    assert _held_faults("args[3]", base, given, False) == [
        "args[3] is the buffer read a part of itself, the caller's own object"
    ]


# 5. A caller's refusal held to what the library hands it.


def test_a_caller_refusal_raised_as_the_library_s_fails(tmp_path: Path) -> None:
    hub = _hub(tmp_path)
    hub.plant = Plant(caller_as_library=True)
    _fails_by(run(hub, figures=False), "count-reads.r.1", "the library's refusal, and not the")


def test_a_caller_refusal_has_each_method_of_its_protocol() -> None:
    made = caller_refusal(made_up.CountFormat.ReadRefusal, "read")
    error = made.syntax("t", 0, 1, None, "CHARACTER", 0)
    assert error.handed == {
        "text": "t",
        "pos": 0,
        "endpos": 1,
        "fmt": None,
        "reason": "CHARACTER",
        "index": 0,
    }
    assert isinstance(made.length("t", 0, 1, None, "MAX_LENGTH"), TypeError)


# 6. A spelling out of bounds, and the read back of written as a value.


def test_a_spelling_out_of_bounds_and_the_read_back(tmp_path: Path) -> None:
    hub = _hub(tmp_path)
    case = next(c for c in hub.cases if c.id == "count-options.spelt.1")
    spelling = spelling_out_of_bounds(hub, case)
    assert spelling is not None
    assert spelling.broken == (("min_length", True),)
    assert lifted_options(hub, case, spelling) == {"allow_plus": True, "max_length": 5}
    with planted("write-no-length"):
        line = _line(tmp_path)
    _fails_by(line, "count-options.spelt.1", "CountFormat.write wrote '1234', expected constraint")
    hub.plant = Plant(drop=frozenset({"read back"}))
    assert "the shape asks read back, and the reader did not ask it" in judge_case(hub, case)
    hub.plant = Plant()
    # A max_length broken by its default is lifted to the ceiling, and past the ceiling nothing is
    # lifted.
    unset = replace(case, options={"allow_plus": True}, written="123456789")
    spelt = spelling_out_of_bounds(hub, unset)
    assert spelt is not None
    assert lifted_options(hub, unset, spelt) == {
        "allow_plus": True,
        "max_length": 64,
    }
    past = replace(case, options={"allow_plus": True}, written="1" * 65)
    spelt = spelling_out_of_bounds(hub, past)
    assert spelt is not None
    assert spelt.past_ceiling
    assert lifted_options(hub, past, spelt) is None


def test_the_read_back_is_held_as_a_value(tmp_path: Path) -> None:
    hub = _hub(tmp_path)
    case = next(c for c in hub.cases if c.id == "count-reads.a.1")

    def other(member: str, tallied: str, outcome: Outcome) -> Outcome:
        return Outcome(value=made_up.Count(13)) if tallied == "read back" else outcome

    hub.plant = Plant(answer=other)
    assert "the text written was read back as {'n': 13}, and not {'n': 12}" in judge_case(hub, case)


# 7. The hub's plants, which hub_tests.py runs over a port's suite; here, the faults of a file.


def _faulted(root: Path, change: Callable[[Cases], None]) -> list[str]:
    hub = _hub(root, _cases(change))
    return hub.faults + [f"{family.name}: {f}" for family in hub.families for f in family.faults]


@pytest.mark.parametrize(
    ("change", "words"),
    [
        (
            lambda c: _case(c, "count-reads.a.1").update(extra=1),
            "case count-reads.a.1: it holds keys the contract does not name, ['extra']",
        ),
        (
            lambda c: _case(c, "count-reads.a.1").pop("written"),
            "case count-reads.a.1: a text holds ['accepted']",
        ),
        (
            lambda c: _case(c, "count-reads.a.1").update(octets="31"),
            "case count-reads.a.1: it holds ['input', 'octets']",
        ),
        (
            lambda c: _case(c, "count-reads.a.1").update(refused={"reason": "EMPTY", "index": 0}),
            "case count-reads.a.1: a text holds ['refused', 'accepted', 'written']",
        ),
        (
            lambda c: _case(c, "count-reads.a.1").update(id="other.1"),
            "case other.1: the id 'other.1' is not of its family",
        ),
        (
            lambda c: _case(c, "count-reads.a.2").update(id="count-reads.a.1"),
            "the id count-reads.a.1 appears 2 times",
        ),
        (
            lambda c: _case(c, "count-reads.a.1").update(accepted={"n": 1.5}),
            "the number 1.5 is no integer",
        ),
        (
            lambda c: _case(c, "count-reads.a.1").update(accepted={"n": 2**53}),
            "the number 9007199254740992 is past 2^53 - 1",
        ),
        (lambda c: _case(c, "count-reads.a.1").update(accepted=None), "a null, in the file"),
        (
            lambda c: _case(c, "count-reads.a.1").update(input="1\ud800"),
            "case count-reads.a.1: a string holds a lone surrogate, in input",
        ),
        (
            lambda c: _case(c, "count-reads.lone.1").update(input=[55, 56]),
            "case count-reads.lone.1: an array of code points holds no lone surrogate",
        ),
        (
            lambda c: _case(c, "count-reads.octets.1").update(octets="31FF32"),
            "case count-reads.octets.1: octets is no lower-case base16",
        ),
        (
            lambda c: _case(c, "count-reads.octets.1").update(octets="3132"),
            "case count-reads.octets.1: its octets are UTF-8",
        ),
        (
            lambda c: _case(c, "count-reads.a.1").update(format="other"),
            "case count-reads.a.1: the format 'other' is none the README lists",
        ),
        (
            lambda c: _case(c, "count-reads.a.1").update(options={"other": 1}),
            "case count-reads.a.1: the format takes no option 'other'",
        ),
        (
            lambda c: _case(c, "count-reads.r.1").update(refused={"reason": "OTHER", "index": 1}),
            "case count-reads.r.1: the format has no reason 'OTHER'",
        ),
        (
            lambda c: _case(c, "count-reads.r.1").update(refused={"reason": "CHARACTER"}),
            "case count-reads.r.1: its index is missing, or its reason names no position",
        ),
        (
            lambda c: _case(c, "count-reads.r.1").update(
                refused={"reason": "CHARACTER", "index": 9}
            ),
            "case count-reads.r.1: its index is past the end of its text",
        ),
        (
            lambda c: _case(c, "count-reads.r.1").update(
                refused={"reason": "NEGATIVE", "index": 0}
            ),
            "case count-reads.r.1: the writer's reason NEGATIVE is no reason of a read",
        ),
        (
            lambda c: _case(c, "count-options.max.1").update(
                refused={"constraint": "max", "count": 2}
            ),
            "case count-options.max.1: a refusal for max holds ['constraint', 'count']",
        ),
        (
            lambda c: _case(c, "count-options.long.1").update(refused={"constraint": "max_length"}),
            "case count-options.long.1: a refusal for max_length holds ['constraint']",
        ),
        (
            lambda c: _case(c, "count-options.max.1").pop("options"),
            "case count-options.max.1: max is not in force",
        ),
        (
            lambda c: _case(c, "count-reads.a.1").update(options={"max_length": 65}),
            "case count-reads.a.1: a max_length of 65, past its ceiling of 64",
        ),
        (
            lambda c: _case(c, "count-options.bad.1").update(
                refused={"options": True, "reason": "X"}
            ),
            "case count-options.bad.1: a refusal of options holds ['reason', 'options']",
        ),
        (
            lambda c: _case(c, "count-writes.w.1").update(value={"n": 5}, accepted={"n": 5}),
            "case count-writes.w.1: a value holds ['accepted', 'written']",
        ),
        (
            lambda c: _case(c, "digit-names.n.1").update(input="1"),
            "case digit-names.n.1: a format that reads no text holds a text that is not empty",
        ),
    ],
)
def test_the_suite_s_faults_are_found(
    change: Callable[[Cases], None], words: str, tmp_path: Path
) -> None:
    _faults_by(_faulted(tmp_path, change), words)


def test_a_family_of_the_readme_with_no_file_is_a_fault(tmp_path: Path) -> None:
    write_hub(tmp_path)
    (tmp_path / "conformance" / "cases" / "words.json").unlink()
    _faults_by(
        open_hub(adapter(tmp_path), tmp_path).faults,
        "the README's family words has no file",
        "the listing gives word ",
        "the capability words marks 0 cases",
        "the capability write_reasons marks",
    )
    write_hub(tmp_path)
    (tmp_path / "conformance" / "cases" / "more.json").write_text(
        file_text("more", "More.", []), encoding="ascii"
    )
    _faults_by(
        open_hub(adapter(tmp_path), tmp_path).faults,
        "the file more.json is no family of the README's table",
    )


@pytest.mark.parametrize(
    ("plant", "words"),
    [
        (lambda t: t.replace('"id": ', '"id":  ', 1), "its layout departs from the contract's"),
        (
            lambda t: t.replace(
                '{"id": "count-reads.a.1", "format": "count"',
                '{"format": "count", "id": "count-reads.a.1"',
                1,
            ),
            "its layout departs from the contract's at line 2",
        ),
        (
            lambda t: t.replace(
                '"about": "The made-up count-reads."',
                '"about": "The made-up count-reads\u00e9."',
                1,
            ),
            "a byte is neither printable ASCII nor a line feed",
        ),
        (lambda t: "\ufeff" + t, "a byte is neither printable ASCII nor a line feed"),
        (lambda t: t.replace("]}\n", "]}"), "its layout departs from the contract's"),
        (
            lambda t: t.replace(
                '{"id": "count-reads.a.1"', '{"id": "count-reads.a.1", "id": "count-reads.a.1"', 1
            ),
            "an object holds a key twice",
        ),
        (lambda t: t.replace('"n": 12}', '"n": NaN}', 1), "NaN"),
        (
            lambda t: t.replace('"family": "count-reads"', '"family": "other"', 1),
            "the family is 'other', not count-reads",
        ),
        (
            lambda t: t.replace('"about": "The made-up count-reads."', '"about": "no sentence"', 1),
            "about is no sentence",
        ),
    ],
)
def test_the_layout_of_a_file_is_held(
    plant: Callable[[str], str], words: str, tmp_path: Path
) -> None:
    write_hub(tmp_path)
    path = tmp_path / "conformance" / "cases" / "count-reads.json"
    path.write_bytes(plant(path.read_text(encoding="ascii")).encode("utf-8"))
    hub = open_hub(adapter(tmp_path), tmp_path)
    _faults_by([f for family in hub.families for f in family.faults], words)


def test_the_directory_is_held(tmp_path: Path) -> None:
    write_hub(tmp_path)
    cases = tmp_path / "conformance" / "cases"
    (cases / "link.json").symlink_to(cases / "words.json")
    assert any(
        "link.json is no regular file" in f for f in open_hub(adapter(tmp_path), tmp_path).faults
    )
    for path in cases.glob("*.json"):
        path.unlink()
    assert "the suite has no file" in open_hub(adapter(tmp_path), tmp_path).faults
    empty: Cases = {name: [] for name in CASES}
    hub = _hub(tmp_path / "empty", empty)
    assert "the suite's files hold no case" in hub.faults


def test_the_layout_is_the_contract_s() -> None:
    text = file_text(
        "f",
        "A.",
        [{"id": "f.1", "format": "x", "input": "\u00e9", "refused": {"index": 0, "reason": "R"}}],
    )
    assert (
        text == '{"family": "f", "about": "A.", "cases": [\n'
        '{"id": "f.1", "format": "x", "input": "\\u00e9", "refused": {"reason": "R", "index": 0}}\n'
        "]}\n"
    )


# 8. An allowed difference, held both ways.


def test_an_allowed_difference_is_held_both_ways(tmp_path: Path) -> None:
    _fails_by(
        _line(tmp_path, differences={}),
        "count-reads.differs.1",
        "CountFormat.read(str) accepted, expected syntax CHARACTER at 1",
    )
    wrong = {"count-reads.differs.1": Difference("made up", {"accepted": {"n": 8}, "written": "8"})}
    _fails_by(
        _line(tmp_path, differences=wrong),
        "count-reads.differs.1",
        "listed as a difference, and answers otherwise than stated",
    )
    unknown = {
        "count-reads.none": Difference("made up", {"refused": {"reason": "EMPTY", "index": 0}})
    }
    _faults_by(
        run(_hub(tmp_path, differences=unknown), figures=False).faults,
        "the adapter lists count-reads.none as a difference, and the suite has no such case",
    )


# 9. Octets: each form held to be what it says.


def test_a_refusal_of_a_host_class_is_read_by_its_reason(tmp_path: Path) -> None:
    """A raise of the exact host class a format states for a reason is the syntax refusal of that
    reason, at no index; a subclass of it, or a format that states none, is no refusal; and the
    adapter's statement is held: a reason of the format, a class of no module of the library,
    and no class for two reasons."""
    hub = _hub(tmp_path)
    fa = replace(hub.adapter.formats["count"], host_refusals={"RANGE": IndexError})
    thrown = IndexError("index out of range")
    assert port_refusal(hub, fa, thrown) == (PortRefusal("syntax", "RANGE"), [])
    assert port_refusal(hub, hub.adapter.formats["count"], thrown) == (None, [])

    class Lower(IndexError):
        pass

    assert port_refusal(hub, fa, Lower("index out of range")) == (None, [])
    for stated, words in (
        ({"NONE": IndexError}, "the adapter's host refusal NONE of count is no reason of it"),
        (
            {"RANGE": made_up.MadeSyntaxError},
            "the adapter's host refusal RANGE of count is of the library's class MadeSyntaxError",
        ),
        (
            {"RANGE": IndexError, "EMPTY": IndexError},
            "the adapter's host refusals of count give IndexError to RANGE and EMPTY",
        ),
    ):
        formats = _formats(tmp_path, "count", host_refusals=stated)
        _faults_by(_hub(tmp_path, formats=formats).faults, words)


def _wording_cases(cases: Cases) -> None:
    cases["count-reads"].append(
        {
            "id": "count-reads.r.9",
            "format": "count",
            "input": "for",
            "refused": {"reason": "CHARACTER", "index": 0},
        }
    )


def test_a_read_s_own_wording_is_no_string_of_the_input(tmp_path: Path) -> None:
    """A text whose words the library's refusal holds as its own wording, the same for the text
    with each letter moved, is no leak: "refused for CHARACTER" of the text ``for``; a message
    that follows the text still fails. The rereads are held alike in every string the refusal
    holds, so a note or an argument that keeps a copy of the text beside the wording follows the
    text, and fails."""
    line = _line(tmp_path, _cases(_wording_cases))
    assert not line.failed, line.failed
    with planted("leak-message"):
        line = _line(tmp_path, _cases(_wording_cases))
    assert any("message holds" in d for d in line.failed["count-reads.r.9"])
    for plant, where in (("leak-note", "__notes__[0]"), ("leak-args", "args[3]")):
        with planted(plant):
            line = _line(tmp_path, _cases(_wording_cases))
        failed = line.failed.get("count-reads.r.9", [])
        assert any(f"refusal {where} holds the whole text" in d for d in failed), failed
    # A member that follows the text proves the wording none, and the message is held too.
    with planted("leak-name"):
        line = _line(tmp_path, _cases(_wording_cases))
    failed = line.failed.get("count-reads.r.9", [])
    assert any("read(str)'s refusal message holds the whole text" in d for d in failed), failed
    # A note of one form alone, which the rereads of a str do not hold, is excused by none.
    with planted("leak-octets"):
        line = _line(tmp_path, _cases(_wording_cases))
    failed = line.failed.get("count-reads.r.9", [])
    assert any("read(bytes)'s refusal __notes__[0] holds the whole text" in d for d in failed)


def test_an_index_the_answer_lacks_stays_absent() -> None:
    """A field of ``Read.indexes`` an answer lacks is left absent, and held as the case states."""
    assert _indexed({}, ("index",), lambda at: at - 1) == {}
    assert _indexed({"index": 3}, ("index",), lambda at: at - 1) == {"index": 2}
    assert _indexed([{}, {"at": 2}], ("[].at",), lambda at: at - 1) == [{}, {"at": 1}]


def test_a_read_of_no_range_is_noted_as_not_held(tmp_path: Path) -> None:
    """A read stated ``ranged=False`` of a format that reads text is listed under ``NOT HELD:``,
    since the reader cannot tell whether the port reads a range."""
    word = adapter(tmp_path).formats["word"]
    whole = tuple(replace(r, ranged=False) for r in word.reads)
    line = _line(tmp_path, formats=_formats(tmp_path, "word", reads=whole))
    note = "NOT HELD: word: the read why is stated ranged=False, so no range of a text is asked"
    assert any(note in n for n in line.notes), line.notes
    assert not any("ranged=False" in n for n in _line(tmp_path).notes)
    # A format that reads no text is asked no range in any case, and is not noted.
    unranged = (Read("read", "raising", ranged=False),)
    line = _line(tmp_path, formats=_formats(tmp_path, "digit-name", reads=unranged))
    assert not any("ranged=False" in n for n in line.notes), line.notes


def test_a_format_asked_nothing_is_declared_away(tmp_path: Path) -> None:
    """A format the adapter asks nothing of, a format the port lacks, is a fault where a case of
    it is skipped by no capability the adapter declares."""
    formats = _formats(tmp_path, "digit-name", make=lacking, more=None, more_required=None)
    _faults_by(
        _hub(tmp_path, formats=formats).faults,
        "the adapter asks nothing of digit-name, and no capability it declares skips"
        " digit-names.n.1",
    )
    assert lacking(None, None).__dict__ == {}


def test_a_str_whose_methods_lie_is_read_as_the_str_it_is(tmp_path: Path) -> None:
    """Every read of a ``str`` is asked of a subclass of ``str`` whose methods lie, and a library
    that calls them fails that form alone."""
    with planted("str-methods"):
        line = _line(tmp_path)
    _fails_by(line, "count-reads.a.1", "CountFormat.read(a str whose methods lie)")
    assert not any(
        "(str)" in d or "a range of a str" in d for ds in line.failed.values() for d in ds
    )


def test_each_form_of_octets_is_asked_and_held(tmp_path: Path) -> None:
    hub = _hub(tmp_path)
    fa = hub.adapter.formats["count"]
    case = next(c for c in hub.cases if c.id == "count-reads.octets.1")
    kinds = [g.kind for g in givens(case, fa)]
    assert kinds == ["bytes", *_OCTET_FORMS[1:], f"a range of bytes {CONTINUED}"]
    text = next(c for c in hub.cases if c.id == "count-reads.r.5")
    kinds = [g.kind for g in givens(text, fa)]
    assert kinds[:5] == [
        "str",
        "a str whose methods lie",
        "a range of a str",
        "a range of a str beside lone surrogates",
        f"a range of a str {CONTINUED}",
    ]
    assert len(kinds) == 14
    beside = givens(text, fa)[3]
    start, end = given_range(beside)
    assert (beside.text[start - 1], beside.text[end]) == ("\udfff", "\ud800")
    assert form_fault(beside, None, text.input) is None
    lying = givens(text, fa)[1]
    assert type(lying.text) is LyingStr
    assert str.__str__(lying.text) == text.input
    assert form_fault(lying, None, text.input) is None
    assert form_fault(replace(lying, of=str), None, text.input) == (
        "the form a str whose methods lie is a LyingStr"
    )
    lone = next(c for c in hub.cases if c.id == "count-reads.lone.1")
    assert [g.kind for g in givens(lone, fa)] == [
        "str",
        "a str whose methods lie",
        "a range of a str",
        "a range of a str beside lone surrogates",
        f"a range of a str {CONTINUED}",
    ]
    lone_beside = givens(lone, fa)[3]
    start, end = given_range(lone_beside)
    sides = lone_beside.text[start - 1] + lone_beside.text[end]
    assert sides == "\udfff\ud801"
    assert not set(sides) & set(lone.input or "")
    continued, octets = givens(case, fa)[-1], case.octets or b""
    assert continued.continues
    assert continued.text == octets[:1] * 3 + octets + octets[-1:] * 3
    for given in givens(case, fa):
        assert form_fault(given, case.octets, None) is None, given.kind
    wrong = replace(givens(case, fa)[1], text=b"\x31\xff\x32")
    assert form_fault(wrong, case.octets, None) == "the form bytearray is a bytes"
    plain = replace(givens(case, fa)[5], text=b"a" + (case.octets or b"") + b"b", pos=1, endpos=4)
    assert form_fault(plain, case.octets, None) == (
        "the form a range of bytes has octets about it that may be UTF-8 at an edge"
    )
    lying = givens(case, fa)[4]
    assert form_fault(replace(lying, of=bytes), case.octets, None) == (
        "the form a bytes whose methods lie is a LyingBytes"
    )


def test_a_value_compared_holds_a_bool_apart_from_a_number() -> None:
    assert same_json({"n": 0, "a": [1, "x"]}, {"a": [1, "x"], "n": 0})
    assert not same_json(False, 0)
    assert not same_json(1, True)
    assert not same_json({"n": False}, {"n": 0})
    assert not same_json([1], [True])
    assert not same_json(1, 1.0)


def test_an_index_of_octets_is_mapped_to_a_code_point_or_faulted() -> None:
    assert code_point_of_octet("a\u00e9b", 3) == 2
    with pytest.raises(IndexFault, match="inside a character"):
        code_point_of_octet("a\u00e9b", 2)
    with pytest.raises(IndexFault, match="past the text"):
        code_point_of_octet("ab", 10**12)
    assert within(5, 3, 4) == 2
    for outside in (2, 8, True, 3.0):
        with pytest.raises(IndexFault, match="outside 3 to 7"):
            within(outside, 3, 4)


def test_a_fault_of_the_library_fails_a_case_by_name(tmp_path: Path) -> None:
    """No loop of the reader advances by an answer of the library: an index past every text fails
    the case it is of, and the run ends."""
    with planted("index-far"):
        line = _line(tmp_path)
    _fails_by(line, "count-reads.r.1", "an index at no place")
    assert line.run == line.cases


# The contract's other proofs.


def test_a_format_made_of_no_options_that_raises_is_noted(tmp_path: Path) -> None:
    """Where a format cannot be made of no options, its members are not held, and the run says so
    by the format's name."""
    word = adapter(tmp_path).formats["word"]

    def make(options: Any, callers: Any) -> Any:
        if options is None:
            raise TypeError("every case sets an option")
        return word.make(options, callers)

    line = run(_hub(tmp_path, formats=_formats(tmp_path, "word", make=make)), figures=False)
    assert (
        "word: its members are not held to what is asked: making it of no options raises TypeError"
        in line.notes
    )


def test_the_names_are_held_to_the_surface_both_ways(tmp_path: Path) -> None:
    hub = _hub(tmp_path)
    line = run(hub, figures=False)
    assert not export_faults(hub, line)

    def faults(**changes: Any) -> list[str]:
        return export_faults(replace(hub, adapter=replace(hub.adapter, **changes)), line)

    fewer = {k: v for k, v in hub.adapter.set_aside.items() if k != "Word"}
    _faults_by(faults(set_aside=fewer), "the export Word is neither asked nor set aside")
    more = {**hub.adapter.set_aside, "Absent": "made up"}
    _faults_by(faults(set_aside=more), "the adapter sets aside Absent, which the package does not")
    asked = {**hub.adapter.set_aside, "CountFormat": "made up"}
    _faults_by(faults(set_aside=asked), "the adapter sets aside CountFormat, which the reader asks")
    count = hub.adapter.formats["count"]
    less = replace(count, unasked={k: v for k, v in count.unasked.items() if k != "STANDARD"})
    _faults_by(
        faults(formats={**hub.adapter.formats, "count": less}),
        "the member count.STANDARD is neither asked nor named unasked",
    )
    extra = replace(count, unasked={**count.unasked, "absent": "made up"})
    _faults_by(
        faults(formats={**hub.adapter.formats, "count": extra}),
        "the adapter names count.absent, which the format has not",
    )
    named = replace(count, unasked={**count.unasked, "read": "made up"})
    _faults_by(
        faults(formats={**hub.adapter.formats, "count": named}),
        "the adapter names count.read unasked, and asks it",
    )


def test_a_declaration_skips_exactly_its_cases_and_one_of_no_case_fails(tmp_path: Path) -> None:
    line = _line(tmp_path, declared={"octets": "made up"})
    assert line.skipped == {"octets": 2}
    assert line.ok
    assert line.run == line.cases - 2
    _faults_by(
        _line(tmp_path, declared={"absent": "made up"}).faults,
        "the port declares absent, which marks no case of the suite",
    )
    with planted("write-kind"):
        assert _line(tmp_path, declared={"write_reasons": "made up"}).ok
    with planted("count-wrong"):
        assert _line(tmp_path, declared={"count": "made up"}).ok


def test_the_capabilities_a_case_marks(tmp_path: Path) -> None:
    hub = _hub(tmp_path)
    by_id = {c.id: c for c in hub.cases}
    assert marks(hub, by_id["count-reads.octets.1"]) == {"octets"}
    assert marks(hub, by_id["count-reads.lone.1"]) == {"lone_surrogates"}
    assert marks(hub, by_id["count-writes.w.2"]) == {"NEGATIVE", "write_reasons"}
    assert marks(hub, by_id["count-writes.w.4"]) == {"write_options", "write_reasons"}
    assert marks(hub, by_id["count-options.long.1"]) == {"count"}
    assert marks(hub, by_id["words.a.1"]) == {"words"}


def test_the_partner_of_a_bound_of_exact_value(tmp_path: Path) -> None:
    hub = _hub(tmp_path)
    assert hub.readme is not None
    hub.readme = replace(hub.readme, exact_bounds=(OfRow("max", ("count",)),))
    accepted = Case("f.1", "count", {"max": 5}, "12", accepted={"n": 12}, written="12")
    partner = Case("f.2", "count", {"max": 5}, "12", refused={"constraint": "max"})
    other_options = Case("f.3", "count", {"max": 6}, "12", refused={"constraint": "max"})
    other_format = Case("f.4", "word", {"max": 5}, "12", refused={"constraint": "max"})
    hub.families[0].cases = [accepted, other_options, other_format]
    hub.partners = partners_of(hub)
    assert partner_of(hub, accepted, "max") is None
    hub.families[0].cases.append(partner)
    hub.partners = partners_of(hub)
    assert partner_of(hub, accepted, "max") is partner
    itself = Case("f.5", "count", {"max": 5}, "13", refused={"constraint": "max"}, written="13")
    hub.families[0].cases = [itself]
    hub.partners = partners_of(hub)
    assert partner_of(hub, itself, "max") is None


def test_no_test_is_skipped(pytester: pytest.Pytester) -> None:
    """A skip is a failure in every port (``tests/conftest.py``)."""
    conftest = Path(__file__).resolve().parent.parent / "conftest.py"
    pytester.makeconftest(conftest.read_text(encoding="utf-8"))
    pytester.makepyfile("import pytest\n\ndef test_skips():\n    pytest.skip('made up')\n")
    result = pytester.runpytest("-p", "no:cacheprovider")
    assert result.ret != 0


def test_the_readme_reader_reads_the_made_up_readme() -> None:
    read = read_readme(made_up.readme_text(CASES))
    assert not isinstance(read, list), read
    assert read.version == 3
    assert [r.name for r in read.writer_reasons] == ["NEGATIVE", "RANGE"]
    assert read.limits[0].low == read.limits[0].high == 2**31 - 1
    assert read.lengths[0].default == 8
    assert read.lengths[0].ceiling == 64
    assert read.capabilities["octets"] == 2
    assert read.total == 39
    assert read.tabled["format"] == {"count", "word", "digit-name"}
    assert "The names of digits" in read.sections
    assert isinstance(read_readme(None), list)
    assert PIN == made_up.PIN


# The judges of hub_tests.py, which a port runs: each held to a made-up result of each kind.


def test_a_note_that_the_tool_planted_none_is_no_plant() -> None:
    """The hub's tool's notes of a kind it planted none of are told from its plants."""
    assert planted_none(
        "the suite: no case and no row holds what a fault of a write needs, so none planted"
    )
    assert planted_none("no file holds two cases: no id repeated, and none of that kind planted")
    assert not planted_none("count-reads.json: the id count-reads.a.1 repeated")
    assert not planted_none("README.md: the row of the constraint free no write breaks dropped")


def test_a_case_a_fault_of_the_suite_is_named_in_may_fail(tmp_path: Path) -> None:
    """A plant of one case that names a fault of the suite in it, and no case failed, lets that
    case fail as well; a plant that names a case failed, or no fault, or no case, lets none."""
    hub = _hub(tmp_path)
    note = "count-writes.w.3: options of a length beside a value that held none"
    words = ("the capability write_options marks",)
    assert _may_fail(hub, note, set(), words) == {"count-writes.w.3"}
    assert _may_fail(hub, note, {"count-writes.w.3"}, words) == set()
    assert _may_fail(hub, note, set(), ()) == set()
    assert _may_fail(hub, "README.md: the row dropped", set(), words) == set()
    assert _may_fail(hub, "none.1: a plant", set(), words) == set()


def test_the_judge_of_a_hub_plant_holds_each_way_it_can_depart() -> None:
    """``_held_by`` passes a result that fails the cases named by the holds named, and nothing
    else; and names each other result's departure."""

    def line(failed: list[str], faults: list[str]) -> Line:
        return Line("1" * 40, failed={i: ["differs"] for i in failed}, faults=faults)

    assert _held_by(line(["a.1"], []), {"a.1"}, ()) == []
    assert _held_by(line([], ["f: its layout departs"]), set(), ("its layout",)) == []
    assert _held_by(line(["a.1", "b.1"], []), {"a.1"}, ()) == ["failed, and not named: b.1"]
    assert _held_by(line([], []), {"a.1"}, ()) == ["named, and passed: a.1"]
    assert _held_by(line([], []), set(), ("its layout",)) == ["no fault of 'its layout'"]
    assert _held_by(line([], ["its layout departs", "other"]), set(), ("its layout",)) == [
        "a fault of another hold: other"
    ]
    assert _held_by(line([], ["one"]), set(), ("one", "two")) == ["no fault of 'two'"]
    also = frozenset({"a.1"})
    assert _held_by(line(["a.1"], ["one"]), set(), ("one",), also) == []
    assert _held_by(line([], ["one"]), set(), ("one",), also) == []
    assert _held_by(line(["a.1", "b.1"], ["one"]), set(), ("one",), also) == [
        "failed, and not named: b.1"
    ]
    assert _held_by(line(["a.1"], []), set(), ("one",), also) == ["no fault of 'one'"]
    assert _past_the_end({"input": "P1DT", "refused": {"reason": "END", "index": 5}})
    assert not _past_the_end({"input": "P1DT", "refused": {"reason": "END", "index": 4}})
    assert _past_the_end({"octets": "31ff", "refused": {"reason": "CHARACTER", "index": 3}})


def test_the_port_s_count_of_the_figures_is_the_made_up_suite_s(tmp_path: Path) -> None:
    """``hub_tests.counted``, which holds a port's figures, counts the made-up suite to the
    figures stated by hand: each name exactly but the writes again, and the ``by`` names with
    them beside it; and a count one off is a fault of ``by_faults``."""
    found = counted(_hub(tmp_path))
    stated = FIGURES.asked
    departs = {
        name: (stated.get(name, 0), found.get(name, 0))
        for name in set(stated) | set(found)
        if not _run_alone(name) and not name.startswith("by ")
        if stated.get(name, 0) != found.get(name, 0)
    }
    assert not departs, departs
    assert found["read back"] == 9
    assert found["read again"] == 2
    assert not by_faults(stated, found)
    off = {**stated, "by STANDARD": stated["by STANDARD"] - 1}
    assert by_faults(off, found) == [
        "by STANDARD is 1 below its count",
        "the by names pass their counts by 15, and the writes again are 16",
    ]
    skewed = {**stated, "by CountFormat": stated["by CountFormat"] + 1}
    assert by_faults(skewed, found)[-1] == (
        "by CountFormat passes its count by 9, and by CountFormat with the reader's refusals by 8"
    )


# The shared tests of hub_tests.py, which a port runs through its adapter, run over the made-up
# library: what a port's suite holds, a table of one row, a format with no entry named ``read``,
# one that takes no caller's refusal, and a capability declared, the made-up suite holds too.

_NO_TOOL = "test_each_plant_of_the_hub_fails_by_its_hold"
"""The one shared test the made-up hub cannot run: it has no tool to plant. Its judges are held
above (``test_the_judge_of_a_hub_plant_holds_each_way_it_can_depart``)."""

_SHARED = sorted(set(hub_tests(adapter(Path()))) - {_NO_TOOL})


@pytest.mark.parametrize("name", _SHARED)
def test_each_shared_test_passes_over_the_made_up_library(
    name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each test a port runs passes over the made-up library and its hub, which hold a table of
    one row, a format that takes no caller's refusal, and a read whose answer is an index."""
    write_hub(tmp_path / ".suite")
    test = hub_tests(adapter(tmp_path, counts=FIGURES))[name]
    params = inspect.signature(test).parameters
    given: dict[str, Any] = {}
    if "tmp_path" in params:
        given["tmp_path"] = tmp_path / "work"
        given["tmp_path"].mkdir()
    if "monkeypatch" in params:
        given["monkeypatch"] = monkeypatch
    test(**given)


def test_an_entry_left_out_is_the_entry_the_case_asked(tmp_path: Path) -> None:
    """The entry a name of the tally asks is of the case's own format: ``read again`` is the
    reader's step, and not an entry named ``read``, which a format may not have; and an entry
    left out of a format with none named ``read`` fails the case that asks it."""
    hub = _hub(tmp_path)
    count = hub.adapter.formats["count"]
    case = next(c for c in hub.cases if c.id == "count-reads.a.1")
    assert left_out(count, case, "read again") == "read again"
    assert left_out(count, case, "read_str(a range of a str)") == "read_str"
    assert left_out(count, case, "write again") == "write"
    assert left_out(count, case, "CountFormat") == "CountFormat"
    assert left_out(count, case, "by STANDARD") is None
    names = next(c for c in hub.cases if c.format == "digit-name")
    assert left_out(hub.adapter.formats["digit-name"], names, "digit_name") == "digit_name"
    asking = made_up.name_format(more_required=lambda case: ["digit_name", "name_of"])
    assert left_out(asking, names, "name_of") == "name_of"
    assert left_out(made_up.name_format(), names, "name_of") is None
    renamed = tuple(replace(r, name="read_count") if r.name == "read" else r for r in count.reads)
    unasked = {k: v for k, v in count.unasked.items() if k != "read_count"}
    unasked["read"] = "asked as read_count, so that no entry is named read"
    formats = _formats(tmp_path, "count", reads=renamed, unasked=unasked, value_read="read_count")
    write_hub(tmp_path / ".suite")
    hub_tests(adapter(tmp_path, formats=formats))["test_each_entry_left_out_fails"]()


def test_the_sample_of_a_caller_s_refusal_is_of_cases_it_is_asked_of(tmp_path: Path) -> None:
    """The cases a library refusal in place of a caller's is judged over are refused for their
    text, of a format that takes a caller's refusal, listed as no difference, and run: none that
    a declaration skips."""
    hub = _hub(tmp_path)
    sample = caller_sample(hub)
    asked = [
        c
        for c in hub.cases
        if c.format == "count" and c.refused is not None and not c.options_refused
    ]
    assert [c.id for c in sample] == [c.id for c in asked if c.id != "count-reads.differs.1"]
    declared = _hub(tmp_path, declared={"octets": "the made-up port reads no octets"})
    skipped = {c.id for c in declared.cases if "octets" in marks(declared, c)}
    assert skipped
    assert {c.id for c in caller_sample(declared)} == {c.id for c in sample} - skipped
    first = asked_first(declared)
    assert first
    assert not {c.id for c in first.values()} & skipped
    wordless = _hub(tmp_path, declared={"words": "made up"})
    assert asked_first(wordless)
    assert not [c for c in asked_first(wordless).values() if c.format == "word"]
    assert [c for c in asked_first(_hub(tmp_path)).values() if c.format == "word"]
    write_hub(tmp_path / ".suite")
    declaring = adapter(tmp_path, declared={"octets": "the made-up port reads no octets"})
    hub_tests(declaring)["test_a_library_refusal_in_place_of_a_caller_s_fails"]()


_DIGITS = "A case of `digit-name` asks the name of the digit its option `digit` sets."


def _shared(root: Path, name: str, change: Callable[[str], str]) -> None:
    """The shared test ``name`` run over the made-up library, its README changed."""
    write_hub(root / ".suite")
    _readme(root / ".suite", change)
    work = root / "work"
    work.mkdir()
    hub_tests(adapter(root, counts=FIGURES))[name](tmp_path=work)


def _without_tables(text: str, *headings: str) -> str:
    """The README with each table of the sections ``headings`` taken out, and its rule."""
    out, heading = [], ""
    for line in text.split("\n"):
        if line.startswith("## "):
            heading = line[3:]
        if not (heading in headings and line.startswith("|")):
            out.append(line)
    return "\n".join(out)


def test_a_figure_with_a_unit_is_moved_by_one_of_its_unit(tmp_path: Path) -> None:
    """A figure of the README is moved as the reader reads it: a ceiling of ``64 KiB`` to ``65
    KiB``, which is not eight times its default, and a figure of thousands with its comma."""
    hub = _hub(tmp_path)
    _readme(tmp_path, lambda t: t.replace("| `count` | 8 | 64 |", "| `count` | 8 KiB | 64 KiB |"))
    path = tmp_path / "conformance" / "cases" / "README.md"
    assert not isinstance(read_readme(path.read_text(encoding="utf-8")), list)
    plants = {p.table: p for p in _readme_plants(hub)}
    ceiling = plants["The limits, table 2"]
    assert "| `count` | 8 KiB | 65 KiB |" in ceiling.lines
    faults = read_readme("\n".join(ceiling.lines))
    assert isinstance(faults, list)
    assert any("is 65 KiB, not eight times" in f for f in faults), faults
    assert _moved_figure("16 MiB") == "17 MiB"
    assert _moved_figure("6,790") == "6,791"
    assert _moved_figure("999") == "1,000"
    with pytest.raises(AssertionError):
        _moved_figure("2^31 - 1")


def test_a_readme_of_few_tables_has_each_planted(tmp_path: Path) -> None:
    """A README of as few tables as a hub may hold, the reasons, the options, the capabilities
    and the families alone, has each planted, and no more is asked of it; a table the reader
    reads that no plant can plant, of no name, fails the shared test by its name."""
    hub = _hub(tmp_path)
    headings = ("The formats", "The writer's reasons", "The writer's options", "The limits")
    _readme(tmp_path, lambda t: _without_tables(t, *headings, "The bounds of a run of digits"))
    plants = list(_readme_plants(hub))
    assert [p.table for p in plants] == [
        "The reasons",
        "The options",
        "The capabilities",
        "The families",
        "The families",
        "the version",
    ]
    assert unplanted(hub, plants) == []
    nameless = f"{_DIGITS}\n\n| Option | Of |\n|---|---|\n| none | none |"
    _readme(tmp_path, lambda t: t.replace(_DIGITS, nameless))
    assert unplanted(hub, list(_readme_plants(hub))) == ["The names of digits"]
    with pytest.raises(AssertionError, match="the table The names of digits is read and not"):
        _shared(
            tmp_path / "shared",
            "test_each_table_of_the_readme_is_held_both_ways",
            lambda t: t.replace(_DIGITS, nameless),
        )


def test_a_name_in_two_tables_is_planted_by_its_own(tmp_path: Path) -> None:
    """A table is planted by its own rows: a format a table of no kind names too is still the
    one format of its kind, and its row is dropped; a table whose every name another table of
    its kind holds has its name renamed; and the shared test holds both."""
    hub = _hub(tmp_path)
    named = "| Named | What it names |\n|---|---|\n| `digit-name`, `word` | made up |"
    option = "| Option | Of |\n|---|---|\n| `allow_plus` | `count` |"

    def change(text: str) -> str:
        return text.replace(_DIGITS, f"{_DIGITS}\n\n{named}\n\n{option}")

    _readme(tmp_path, change)
    plants = {p.table: p for p in _readme_plants(hub)}
    assert (plants["The formats"].words, plants["The formats"].names) == (("count",), ("count",))
    renamed = plants["The names of digits, table 2"]
    assert (renamed.words, renamed.names) == ((PLANTED_NAME,), ("allow_plus", PLANTED_NAME))
    assert "| `planted_name` | `count` |" in renamed.lines
    assert "The names of digits, table 1" not in plants
    assert unplanted(hub, list(plants.values())) == []
    _shared(tmp_path / "shared", "test_each_table_of_the_readme_is_held_both_ways", change)


def test_a_row_another_continues_is_not_dropped(tmp_path: Path) -> None:
    """A row whose cell the next row leaves empty, which the reader reads as the row's, is not
    dropped, since the drop would give the next row to the row before: the first row of names of
    their own that no row continues is, and the shared test holds it."""
    hub = _hub(tmp_path)

    def change(text: str) -> str:
        return text.replace("| `max_digits` | `count` | digits |", "| `max_digits` | | digits |")

    _readme(tmp_path, change)
    plants = {p.table: p for p in _readme_plants(hub)}
    assert (plants["The options"].words, plants["The options"].names) == (("max",), ("max",))
    _shared(tmp_path / "shared", "test_each_table_of_the_readme_is_held_both_ways", change)


def test_the_drop_of_the_one_row_a_table_must_hold_is_its_fault_exactly(tmp_path: Path) -> None:
    """A table of one row is planted by renaming its row, which a drop would leave a table of no
    row, and a table of more by dropping its first. The hub's tool drops the first row of the
    constraints no write breaks; where it is the table's one row, the plant asks the fault of a
    table of no row, by its words, and nothing of the listing; where the table holds more, the
    listing's hold."""
    hub = _hub(tmp_path)
    plants = {p.table: (p.words, p.names) for p in _readme_plants(hub)}
    assert plants["The writer's options"] == (
        ("allow_plus", PLANTED_NAME),
        ("allow_plus", PLANTED_NAME),
    )
    assert plants["The options"] == (("min_length", "max_length"), ("min_length", "max_length"))
    both = "README.md: the row of the writer's reason RANGE dropped"
    alone = "README.md: the row of the writer's reason NEGATIVE dropped"
    assert hub.readme is not None
    tabled = "the writer's reason RANGE, which no row of its table The writer's reasons"
    assert (expected_of(hub, both) or (None, ()))[1] == (tabled, "the capability RANGE marks")
    assert (expected_of(hub, alone) or (None, ()))[1] == (
        "the writer's reason NEGATIVE, which no row of its table The writer's reasons",
        "the format has no reason 'NEGATIVE'",
    )
    uncounted = {k: v for k, v in hub.readme.capabilities.items() if k != "RANGE"}
    count = replace(hub.adapter.formats["count"], writer_limits={"RANGE": "RANGE"})
    limited = replace(
        hub,
        readme=replace(hub.readme, capabilities=uncounted),
        adapter=replace(hub.adapter, formats={**hub.adapter.formats, "count": count}),
    )
    assert (expected_of(limited, both) or (None, ()))[1] == (
        tabled,
        "the adapter gives RANGE of ",
    )
    note = "README.md: the row of the constraint max no write breaks dropped"
    row = OfRow("max", ("count",))
    one = replace(hub, readme=replace(hub.readme, unbroken=(row,)))
    failed, words, _ = expected_of(one, note) or (None, (), None)
    assert failed == set()
    assert words == ("its section The constraints no write breaks has a table of no row",)
    two = replace(hub, readme=replace(hub.readme, unbroken=(row, replace(row, name="min"))))
    listed = expected_of(two, note)
    assert listed is not None
    assert listed[1] == ("the constraint no write breaks max, which no row of its table",)


def test_an_index_of_each_place_of_a_list_is_mapped_from_the_range(tmp_path: Path) -> None:
    """A read whose answer is a list of places states the field of each item by ``[].field``, and
    the reader maps each item's from the range, as of a mapping: unmapped, a range fails; one
    item's index moved fails; and an answer that is no list of places, or that names indexes of a
    list and of a mapping both, is a difference."""
    count = adapter(tmp_path).formats["count"]

    def places(**changes: Any) -> dict[str, Any]:
        read = Read(
            "read_places",
            "raising",
            answer=lambda v, c: v,
            expected=lambda a, t: [{"at": 0}, {"at": len(t)}],
            indexes=("[].at",),
        )
        unasked = {k: v for k, v in count.unasked.items() if k != "read_places"}
        return _formats(
            tmp_path, "count", reads=(*count.reads, replace(read, **changes)), unasked=unasked
        )

    line = _line(tmp_path, formats=places())
    assert not line.failed, {k: v[:2] for k, v in line.failed.items()}
    _fails_by(
        _line(tmp_path, formats=places(indexes=())),
        "count-options.max.2",
        "CountFormat.read_places(a range of a str) read [{'at': 2}, {'at': 4}], expected",
    )
    with planted("place-item"):
        _fails_by(
            _line(tmp_path, formats=places()),
            "count-options.max.2",
            "CountFormat.read_places(str) answered the index [1].at: the port's index 3 is outside",
        )
    _fails_by(
        _line(tmp_path, formats=places(answer=lambda v, c: {"at": 0})),
        "count-options.max.2",
        "CountFormat.read_places(str) answered {'at': 0}, which is no list of places",
    )
    _fails_by(
        _line(tmp_path, formats=places(indexes=("[].at", "at"))),
        "count-options.max.2",
        "names indexes of a list and of a mapping",
    )


def test_an_answer_that_is_an_index_is_mapped_from_the_range(tmp_path: Path) -> None:
    """A read whose answer holds an index states it by ``indexes``, and the reader maps it from
    what the library was given, the larger text of a range among them, to the case's index: the
    adapter states no range. Unmapped, a range of a text fails; and an index that falls outside
    the text, or an answer that holds none, is a difference."""
    assert not _line(tmp_path).failed
    count = adapter(tmp_path).formats["count"]

    def end(**changes: Any) -> dict[str, Any]:
        reads = tuple(replace(r, **changes) if r.name == "read_end" else r for r in count.reads)
        return _formats(tmp_path, "count", reads=reads)

    _fails_by(
        _line(tmp_path, formats=end(indexes=())),
        "count-options.max.2",
        "CountFormat.read_end(a range of a str) read {'n': 4}, expected {'n': 2}",
    )
    _fails_by(
        _line(tmp_path, formats=end(answer=lambda v, c: {"n": v + 9})),
        "count-options.max.2",
        "CountFormat.read_end(str) answered the index n: the port's index 11 is outside 0 to 2",
    )
    _fails_by(
        _line(tmp_path, formats=end(answer=lambda v, c: v)),
        "count-options.max.2",
        "CountFormat.read_end(str) answered 2, which holds no index",
    )


def test_a_writer_s_reason_given_by_the_port_s_limit_is_held_as_stated(tmp_path: Path) -> None:
    """Where the adapter states that the port gives a writer's reason by its limit refusal, the
    write is held to a limit of that name, of the figure the README states, at no index and with
    no count, and to nothing else: the library's refusal of the reason's own kind fails, and so do
    a limit of another figure and one with a count. The statement holds no figure, so no library
    and statement agree on a wrong one: the README's moved, a right library fails. A statement of
    no writer's reason, of a limit the format has not, or of one whose figure the README does not
    state, is a fault."""
    count = adapter(tmp_path).formats["count"]
    stated = _formats(tmp_path, "count", writer_limits={"RANGE": "RANGE"})
    with planted("write-range-as-limit"):
        assert not _line(tmp_path, formats=stated).failed
    _fails_by(
        _line(tmp_path, formats=stated),
        "count-writes.w.6",
        "write_value refused with unwritable RANGE: another kind or name, expected limit RANGE"
        " at no index",
    )
    with planted("write-limit-bound"):
        _fails_by(
            _line(tmp_path, formats=stated),
            "count-writes.w.6",
            "write_value refused with limit RANGE: the bound 2147483648",
        )
    with planted("write-limit-count"):
        _fails_by(
            _line(tmp_path, formats=stated),
            "count-writes.w.6",
            "write_value refused with limit RANGE: a count, where the refusal holds none",
        )
    readme = tmp_path / "conformance" / "cases" / "README.md"
    text = readme.read_text(encoding="utf-8")
    moved = "| `RANGE` | `count` | a count | 2^31 - 2 |"
    readme.write_text(text.replace("| `RANGE` | `count` | a count | 2^31 - 1 |", moved), "utf-8")
    with planted("write-range-as-limit"):
        _fails_by(
            run(open_hub(adapter(tmp_path, formats=stated), tmp_path), figures=False),
            "count-writes.w.6",
            "write_value refused with limit RANGE: the bound 2147483647, expected limit RANGE",
        )
    readme.write_text(text, encoding="utf-8")
    wrong = {"NEGATIVE": "NONE", "CHARACTER": "RANGE"}
    hub = _hub(
        tmp_path,
        formats={**adapter(tmp_path).formats, "count": replace(count, writer_limits=wrong)},
    )
    assert [f for f in hub.faults if "by a limit" in f or "by the limit" in f] == [
        "README.md: the adapter gives CHARACTER of count by a limit, and it is no writer's reason"
        " of count",
        "README.md: the adapter gives NEGATIVE of count by the limit NONE, which count has not",
    ]
    assert hub.readme is not None
    unfigured = replace(
        hub.readme, limits=tuple(replace(r, low=None, high=None) for r in hub.readme.limits)
    )
    limited = replace(hub.adapter, formats=stated)
    assert _writer_limits_faults(unfigured, limited, hub.formats) == [
        "the adapter gives RANGE of count by the limit RANGE, whose figure the README's table"
        " The limits does not state for count"
    ]
    elsewhere = replace(
        hub.readme, limits=tuple(replace(r, reads=("word",)) for r in hub.readme.limits)
    )
    assert _writer_limits_faults(elsewhere, limited, hub.formats) == [
        "the adapter gives RANGE of count by the limit RANGE, whose figure the README's table"
        " The limits does not state for count"
    ]
    assert not _writer_limits_faults(hub.readme, limited, hub.formats)


def test_a_function_asked_with_its_form_and_a_format_of_functions_are_held(tmp_path: Path) -> None:
    """A function of the package asked through an object of the adapter's is tallied with its
    form, and is asked; a format that is an object of plain functions has them as its members."""
    hub = _hub(tmp_path)
    line = run(hub, figures=False)
    named = replace(hub.adapter.formats["digit-name"], factory="digit_names")
    unmade = replace(
        hub, adapter=replace(hub.adapter, formats={**hub.adapter.formats, "digit-name": named})
    )
    formed = Counter(
        {("digit_name(str)" if k == "digit_name" else k): v for k, v in line.asked.items()}
    )
    never = Counter({k: v for k, v in line.asked.items() if k != "digit_name"})
    unasked = "the export digit_name is neither asked nor set aside"
    assert unasked not in export_faults(unmade, replace(line, asked=formed))
    assert unasked in export_faults(unmade, replace(line, asked=never))
    standard = made_up.WordFormat.STANDARD
    names = ("read", "why", "is_valid", "write_value", "is_writable_value")
    functions = types.SimpleNamespace(**{n: getattr(standard, n) for n in names}, kind="a word")
    word = replace(hub.adapter.formats["word"], make=lambda o, c: functions, unasked={})
    of_functions = replace(
        hub, adapter=replace(hub.adapter, formats={**hub.adapter.formats, "word": word})
    )
    assert not export_faults(of_functions, line)


def test_a_value_the_adapter_cannot_make_of_a_text_is_a_fault(tmp_path: Path) -> None:
    """Of a format written by its text, a value the adapter's ``value`` raises for is a fault of
    the case, and never passed over: a value it cannot make is None, which each write declines."""
    word = adapter(tmp_path).formats["word"]

    def only_a_read_makes(fields: Any) -> Any:
        raise ValueError("only a read makes it")

    by_text = replace(
        word, listing=replace(word.listing, writes_by_text=True), value=only_a_read_makes
    )
    line = _line(tmp_path, formats={**adapter(tmp_path).formats, "word": by_text})
    assert line.failed["words.r.1"] == [
        "the port's value of the text raised ValueError: a value the adapter cannot make is None,"
        " which each write declines"
    ]


def test_the_run_of_digits_is_judged_with_the_case_s_options(tmp_path: Path) -> None:
    """The run of digits a bound holds is the adapter's, handed the case's options, on which the
    run may turn."""
    handed: list[Any] = []

    def digit_run(option: str, text: str, options: Any) -> int | None:
        handed.append(options)
        return len(text) if option == "max_digits" else None

    assert not _line(tmp_path, formats=_formats(tmp_path, "count", digit_run=digit_run)).failed
    options = [c.options for c in _hub(tmp_path).cases]
    assert handed
    assert all(h in options for h in handed)
    assert any(h is not None for h in handed)


def test_a_host_past_the_hub_s_unicode_is_noted_as_not_held(tmp_path: Path) -> None:
    """Where the adapter states the newest Unicode the hub answers for, the statement is listed
    under the heading of what is not held on every host, as a claim no reader reads from the
    README, and a host past it besides; a host within it is not."""
    past = _line(tmp_path, unicode_ceiling="6.3", unicode_host="15.0.0").notes
    assert (
        "NOT HELD: the host's Unicode 15.0.0 is past 6.3, the newest version the hub states its"
        " answers for: no case states an answer that turns on a code point assigned or changed"
        " since"
    ) in past
    newer = _line(tmp_path, unicode_ceiling="99.0", unicode_host="15.0.0").notes
    for notes_of in (newer, _line(tmp_path).notes):
        assert not [n for n in notes_of if "the host's Unicode" in n]

    def claim(ceiling: str) -> str:
        return (
            f"NOT HELD: the adapter states {ceiling} as the newest version of Unicode the hub"
            " states its answers for, which the reader does not read from the README"
        )

    assert claim("6.3") in past
    assert claim("99.0") in newer
    assert not [n for n in _line(tmp_path).notes if "the adapter states" in n]


def test_the_count_reads_a_value_as_the_run_does(tmp_path: Path) -> None:
    """A value whose text is written as code points, a lone surrogate among them, is handed to the
    adapter's ``value`` as its ``str`` by the count of the case files, as by the run."""
    handed: list[Any] = []

    def value(fields: Any) -> Any:
        handed.append(fields)
        return None

    cases = _cases(
        lambda c: c["words"].append(
            {"id": "words.v.9", "format": "word", "value": {"word": [97, 0xD800]}, "written": "a"}
        )
    )
    write_hub(tmp_path, cases)
    word = replace(adapter(tmp_path).formats["word"], value=value)
    counted(
        open_hub(adapter(tmp_path, formats={**adapter(tmp_path).formats, "word": word}), tmp_path)
    )
    assert {"word": "a\ud800"} in handed
    assert {"word": [97, 0xD800]} not in handed


def test_a_value_no_write_holds_is_counted_as_the_run_notes_it(tmp_path: Path) -> None:
    """A value every write declines, which the adapter's ``unwritten`` names the host's limit
    for, is noted by the run and counted from the case files alike; of a value read again it is
    the run's alone, and no read back is asked of it."""
    count = adapter(tmp_path).formats["count"]

    def small(entry: Write) -> Write:
        return replace(entry, args=lambda f, h: None if f["n"] > 2 else entry.args(f, h))

    held = replace(
        count,
        writes=tuple(small(w) for w in count.writes),
        unwritten=lambda case: "past the made-up host",
    )
    hub = _hub(tmp_path, formats={**adapter(tmp_path).formats, "count": held})
    line = run(hub, figures=False)
    assert line.ok, line.text()
    found = counted(hub)
    assert line.asked["held by no write: past the made-up host"] == 12
    assert found["held by no write: past the made-up host"] == 12
    assert line.asked["held by no write again: past the made-up host"] == 2
    assert _run_alone("held by no write again: past the made-up host")


def test_the_hub_s_tool_runs_on_the_interpreter_the_environment_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A tool of the hub that refuses the tests' Python fails, by a message that names the
    variable; named in ``LTR8_HUB_TOOLS_PYTHON``, another interpreter runs it, and the library
    under test still runs on the tests' own."""
    hub = _hub(tmp_path)
    tools = tmp_path / "conformance" / "tools"
    tools.mkdir(parents=True)
    (tools / "ltr8cases.py").write_text(
        "import os, sys\n"
        "if 'NEWER' not in os.environ:\n"
        "    sys.exit('ltr8cases.py needs Python 99 or later')\n"
        "print(' '.join(sys.argv[1:]))\n",
        encoding="ascii",
    )
    monkeypatch.delenv("LTR8_HUB_TOOLS_PYTHON", raising=False)
    with pytest.raises(AssertionError) as refused:
        run_tool(hub, "plant", "--kind", "write")
    assert "ltr8cases.py needs Python 99 or later" in str(refused.value)
    assert "LTR8_HUB_TOOLS_PYTHON names one to run it on" in str(refused.value)
    newer = tmp_path / "newer-python"
    newer.write_text(f'#!/bin/sh\nNEWER=1 exec "{sys.executable}" "$@"\n', encoding="utf-8")
    newer.chmod(0o755)
    monkeypatch.setenv("LTR8_HUB_TOOLS_PYTHON", str(newer))
    assert run_tool(hub, "plant", "--kind", "write").stdout == "plant --kind write\n"


def test_a_second_reader_that_cannot_be_made_fails_the_case(tmp_path: Path) -> None:
    """A second reader whose maker raises for a case is a fault of the case, by the reader's name
    and the read's, and never passed over."""
    count = adapter(tmp_path).formats["count"]

    def unmade(case: Any) -> Any:
        raise RuntimeError("no reader")

    reads = tuple(
        replace(e, reader=("DigitReader", unmade)) if e.reader is not None else e
        for e in count.reads
    )
    line = _line(
        tmp_path, formats={**adapter(tmp_path).formats, "count": replace(count, reads=reads)}
    )
    assert line.failed["count-reads.a.1"][0] == (
        "the reader DigitReader of read_digits raised RuntimeError, made of the case"
    )


_LIBRARIES = (
    "iregex",
    "unicode-identifier",
    "uuid",
    "bytes",
    "datetime",
    "http",
    "internet",
    "number",
    "jsonpointer",
    "unicode-units",
    "http-structuredfields",
)
"""The libraries of the family, by their hubs' names but the prefix."""


def test_the_shared_files_name_no_library() -> None:
    """The five files every port copies name no library of the family, but where they say which
    repository keeps them: a word of one port in them is a word every port copies."""
    named = re.compile(r"ltr8[-_.](?:" + "|".join(re.escape(n) for n in _LIBRARIES) + r")\b")
    home = "ltr8-io/ltr8-datetime-python, ``tests/hub/``"
    here = Path(__file__).parent
    found = {
        path.name: named.findall(path.read_text(encoding="utf-8").replace(home, ""))
        for path in sorted(here.glob("*.py"))
    }
    assert len(found) == 5
    assert found == {name: [] for name in found}
    sample = "ltr8-" + "internet"
    assert named.findall(f"as {sample}'s length of a text") == [sample]


def test_the_shared_files_are_ascii_within_100_columns() -> None:
    """The files every port copies, and ``conftest.py`` beside them, are ASCII, each line within
    100 columns, so that no port's own rules of its tests exempt them: a character a made-up case
    needs is written as an escape."""
    here = Path(__file__).parent
    paths = [*sorted(here.glob("*.py")), here.parent / "conftest.py"]
    faults = []
    for path in paths:
        octets = path.read_bytes()
        if any(o > 0x7E or (o < 0x20 and o != 0x0A) for o in octets):
            faults.append(f"{path.name} holds an octet that is no printable ASCII")
        faults += [
            f"{path.name}:{n} is of {len(line)} columns"
            for n, line in enumerate(octets.split(b"\n"), 1)
            if len(line) > 100
        ]
    assert len(paths) == 6
    assert faults == []


def test_a_host_is_past_the_ceiling_by_the_ceiling_s_own_parts() -> None:
    """A host's version of Unicode is compared to the ceiling by as many parts as the ceiling
    states: 15.1.0 and 15.1.1 are within 15.1, 16.0.0 and 15.2 are past it. The run notes a host
    of 15.1.0 under a ceiling of 15.1 as within it."""
    assert not past_ceiling("15.1.0", "15.1")
    assert not past_ceiling("15.1.1", "15.1")
    assert not past_ceiling("15.0.0", "15.1")
    assert past_ceiling("16.0.0", "15.1")
    assert past_ceiling("15.2.0", "15.1")
    assert not past_ceiling("15.1", "15.1.0")
    assert past_ceiling("15.1.1", "15.1.0")


def test_a_host_of_the_ceiling_s_version_is_noted_within_it(tmp_path: Path) -> None:
    """A host of 15.1.0 under a ceiling of 15.1 is within it, and the run notes no host past it."""
    notes = _line(tmp_path, unicode_ceiling="15.1", unicode_host="15.1.0").notes
    assert not [n for n in notes if "the host's Unicode" in n]
    past = _line(tmp_path, unicode_ceiling="15.1", unicode_host="16.0.0").notes
    assert [n for n in past if "the host's Unicode 16.0.0 is past 15.1" in n]


def test_the_figures_of_an_option_that_is_no_integer_are_held_as_the_adapter_states(
    tmp_path: Path,
) -> None:
    """A refusal for an option that is no integer carries exactly the figures the adapter makes of
    the option as the case sets it, on the library's refusal and in what the caller's refusal is
    handed: with no statement, a wrong figure passes, and the run lists the option under the
    heading of what is not held, by its cases."""
    unstated = _formats(tmp_path, "count", option_figures={})
    for plant in ("max-figure-bound", "max-figure-inclusive", "max-handed-bound"):
        with planted(plant):
            assert not _line(tmp_path, formats=unstated).failed
    note = (
        "NOT HELD: count: the option max: the figures of a refusal for it, an option that is no"
        " integer, of which the adapter states none: 1 cases"
    )
    assert note in _line(tmp_path, formats=unstated).notes
    assert not [n for n in _line(tmp_path).notes if "an option that is no integer" in n]
    hub = _hub(tmp_path)
    case = next(c for c in hub.cases if c.id == "count-options.max.1")
    port = PortRefusal("constraint", "MAX", bound=41, figures={"inclusive": True})
    assert refusal_differs(port, read_expected(hub, case, case.refused or {}), None) is None
    for wrong, words in (
        (replace(port, figures={}), "no inclusive, where it is True"),
        (replace(port, figures={"inclusive": 1}), "the inclusive 1, where it is True"),
        (
            replace(port, figures={"inclusive": True, "more": 2}),
            "the more 2, where it carries none",
        ),
    ):
        assert refusal_differs(wrong, read_expected(hub, case, case.refused or {}), None) == words


_FOUND = [
    {
        "id": "count-found.read.1",
        "format": "count",
        "input": "43",
        "options": {"parity": "even"},
        "refused": {"constraint": "parity"},
    },
    {
        "id": "count-found.read.2",
        "format": "count",
        "input": "42",
        "options": {"parity": "even"},
        "accepted": {"n": 42},
        "written": "42",
    },
    {
        "id": "count-found.write.1",
        "format": "count",
        "value": {"n": 8},
        "options": {"parity": "odd"},
        "refused": {"constraint": "parity"},
    },
]
"""The cases of the made-up option ``parity``, whose refusal carries the last digit of the count
found: a figure of the text or the value, which no figure of the option gives."""


def _found_line(root: Path, **changes: Any) -> Line:
    """The made-up suite with the cases of ``parity``, its row of the options and its listing, run
    with ``changes`` to the format ``count``."""
    listing = made_up.COUNT_LISTING
    parity = replace(
        listing,
        options={**listing.options, "parity": lambda v: v in ("even", "odd")},
        constraints=listing.constraints | {"parity"},
    )
    stated = {"case_figures": {"parity": made_up.parity_figures}, **changes}
    formats = _formats(root, "count", listing=parity, **stated)
    write_hub(root, _cases(lambda c: c.update({"count-found": _FOUND})))
    row = "| `parity` | `count` | a count of that parity |"
    _readme(root, lambda t: t.replace("| `digit` |", f"{row}\n| `digit` |", 1))
    return run(open_hub(adapter(root, formats=formats), root), figures=False)


def test_a_figure_of_what_was_found_is_held_as_the_adapter_states_it_of_the_case(
    tmp_path: Path,
) -> None:
    """A refusal for an option that is no integer and carries a figure of what the text or the
    value holds carries exactly the figures the adapter makes of the case (``case_figures``), on
    the library's refusal and in what the caller's refusal is handed, of a read and of a write:
    each figure moved fails its case; with no statement each passes, and the run lists the option
    under the heading of what is not held; a statement of both kinds for one option, or of a
    length, is a fault of the adapter."""
    line = _found_line(tmp_path)
    assert line.ok, line.text()
    assert not [n for n in line.notes if "an option that is no integer" in n]
    # The read refused for the value is read again, and the value written again: a write's plant
    # fails it too.
    both_sides = {"count-found.read.1", "count-found.write.1"}
    for plant, cases in (
        ("found-figure", {"count-found.read.1"}),
        ("found-handed", {"count-found.read.1"}),
        ("found-figure-write", both_sides),
        ("found-handed-write", both_sides),
    ):
        with planted(plant):
            assert set(_found_line(tmp_path).failed) == cases, plant
            assert not _found_line(tmp_path, case_figures={}).failed, plant
    note = (
        "NOT HELD: count: the option parity: the figures of a refusal for it, an option that is no"
        " integer, of which the adapter states none: 2 cases"
    )
    assert note in _found_line(tmp_path, case_figures={}).notes
    read = next(c for c in _hub(tmp_path).cases if c.id == "count-options.max.1")
    assert made_up.parity_figures(replace(read, input="+43"), "read", True) == {"found": 3}
    assert made_up.parity_figures(replace(read, value={"n": 8}), "write", False) == {"found": 8}

    def twice(value: Any, side: str, caller: bool) -> dict[str, Any]:
        return {}

    both = {"max": made_up._max_figures, "parity": twice}
    faults = _found_line(tmp_path, option_figures=both).faults
    assert (
        "the adapter states the figures of count's option parity both of the option and of the"
        " case" in faults
    )
    lengths = {"parity": made_up.parity_figures, "max_length": made_up.parity_figures}
    faults = _found_line(tmp_path, case_figures=lengths).faults
    assert "the adapter states the figures of count's option max_length, a length" in faults


def test_a_class_is_the_kind_its_format_states(tmp_path: Path) -> None:
    """A refusal's kind is its format's: a class listed under two kinds, syntax first, is the
    kind its format states, so a write refused as unwritable by it passes, where the first list
    alone would read it as syntax. Of a class a format states under two kinds, the kind is the
    adapter's reading, so a syntax refusal where an unwritable one is due still fails; and a
    reading that is no kind of the class is a fault."""
    classes = dict(adapter(tmp_path).refusal_classes)
    twice = {**classes, "syntax": (*classes["syntax"], made_up.MadeTextError)}
    own = dict(made_up.count_format().refusal_class or {})
    by_list = _formats(tmp_path, "count", refusal_class=None)
    failed = _line(tmp_path, formats=by_list, refusal_classes=twice).failed
    assert "count-writes.w.2" in failed
    assert "another kind or name, expected unwritable NEGATIVE" in " ".join(
        failed["count-writes.w.2"]
    )
    assert not _line(tmp_path, refusal_classes=twice).failed
    both = {**classes, "unwritable": (made_up.MadeSyntaxError, *classes["unwritable"])}
    two = _formats(tmp_path, "count", refusal_class={**own, "unwritable": made_up.MadeSyntaxError})
    with planted("write-kind"):
        failed = _line(tmp_path, formats=two, refusal_classes=both).failed
    assert any("expected unwritable NEGATIVE" in d for d in failed["count-writes.w.2"])

    def misread(thrown: BaseException) -> PortRefusal | None:
        port = made_up._refusal(thrown)
        if port is None or not isinstance(thrown, made_up.MadeTextError):
            return port
        return replace(port, kind="limit")

    faults = " ".join(_line(tmp_path, refusal=misread).failed.get("count-writes.w.2", []))
    assert "the adapter reads a MadeTextError as limit, and its class is unwritable" in faults
    three = {
        **both,
        "limit": (made_up.MadeSyntaxError, *classes["limit"]),
    }

    def as_limit(thrown: BaseException) -> PortRefusal | None:
        port = made_up._refusal(thrown)
        return None if port is None else replace(port, kind="limit")

    hub = _hub(tmp_path, refusal_classes=three, refusal=as_limit)
    fa = replace(
        hub.adapter.formats["count"], refusal_class={**own, "unwritable": made_up.MadeSyntaxError}
    )
    _, faults_of = port_refusal(hub, fa, made_up.MadeSyntaxError("refused", "CHARACTER", 0))
    assert faults_of == [
        "the adapter reads a MadeSyntaxError as limit, and its class is the format's syntax or"
        " unwritable"
    ]


def test_a_write_s_own_wording_is_no_string_of_the_value(tmp_path: Path) -> None:
    """A string of the value a write's refusal holds in its words is the library's own wording
    where the value written again with it moved is refused alike in the same words: a word
    ``CHARACTER`` refused for ``CHARACTER``. A word that follows the value is held as the value's
    still, and so is a note that keeps the value beside the wording."""
    worded = {
        "id": "words.v.3",
        "format": "word",
        "value": {"word": "CHARACTER"},
        "refused": {"reason": "CHARACTER"},
    }
    cases = _cases(lambda c: c["words"].append(worded))
    line = _line(tmp_path, cases)
    assert line.cases == 40
    assert not line.failed
    with planted("leak-value"):
        failed = _line(tmp_path, cases).failed
    assert "WordFormat.write_value's refusal message holds a string of the value" in failed.get(
        "words.v.3", []
    )
    # A note that keeps the value beside the wording follows the value, and proves none.
    with planted("leak-value-note"):
        failed = _line(tmp_path, cases).failed
    words = "WordFormat.write_value's refusal __notes__[0] holds a string of the value"
    assert words in failed.get("words.v.3", []), failed


def test_a_range_is_also_read_among_characters_that_continue_its_text(tmp_path: Path) -> None:
    """A read one character past the range's end, or one before its start, into a character the
    format reads, passes among the plain surroundings, which hold no such character, and fails
    among those the adapter states continue the text, by default its own first and last
    characters three times; and the plain surroundings are still asked."""
    assert own_characters("42") == ("444", "222")
    one_side = _formats(tmp_path, "count", continues=lambda text: ("", "7"))
    line = _line(tmp_path, formats=one_side)
    assert not line.failed
    claim = "NOT HELD: count: the characters that continue a range's text are the adapter's"
    assert [n for n in line.notes if n.startswith(claim)]
    assert not [n for n in _line(tmp_path).notes if n.startswith(claim)]
    assert not [name for name in line.asked if CONTINUED in name and "read_end(" in name]
    hub = _hub(tmp_path)
    fa = hub.adapter.formats["count"]
    case = next(c for c in hub.cases if c.id == "count-reads.r.5")
    text = case.input or ""
    of_str = next(g for g in givens(case, fa) if g.kind == f"a range of a str {CONTINUED}")
    assert source_of(of_str).texts == ((text, "the whole text"),)
    assert source_of(of_str).objects == ((of_str.text, "the object read"),)
    of_bytes = next(g for g in givens(case, fa) if g.kind == f"a range of bytes {CONTINUED}")
    assert source_of(of_bytes).octets == (text.encode("utf-8"),)
    unranged = _hub(tmp_path, formats=_formats(tmp_path, "count", ranged_case=lambda c: False))
    assert not [name for name in counted(unranged) if CONTINUED in name and "read_end(" in name]
    plain = _formats(tmp_path, "count", continues=lambda text: ("", ""))
    digits = _formats(tmp_path, "count", continues=lambda text: ("7", "7"))
    for plant in ("one-past-end", "one-before-start"):
        with planted(plant):
            assert not _line(tmp_path, formats=plain).failed
            assert _line(tmp_path, formats=digits).failed
    with planted("past-end"):
        line = _line(tmp_path, formats=plain)
    _fails_by(line, "count-reads.a.1", "read(a range of a str) raised MadeSyntaxError")
    line = _line(tmp_path)
    assert not line.failed
    assert line.asked[f"read(a range of bytes {CONTINUED})"] == 61


def test_a_refusal_is_of_the_one_class_its_format_raises_where_the_adapter_states_it(
    tmp_path: Path,
) -> None:
    """Where the adapter states the class of each kind a format's refusals are, a refusal of
    another format's class of the kind fails, and one of a kind it states none of; where it states
    none, the refusal is held to its kind alone and the format is listed under the heading of what
    is not held; and a class of no kind the adapter lists is a fault of the adapter."""
    unstated = _formats(tmp_path, "word", refusal_class=None)
    with planted("count-class-in-word"):
        line = _line(tmp_path, formats=unstated)
    assert not line.failed
    note = (
        "NOT HELD: word: the class of its refusals, of which the adapter states none: each is held"
        " to its kind alone"
    )
    assert note in line.notes
    assert not [n for n in _line(tmp_path).notes if "the class of its refusals" in n]
    none = _formats(tmp_path, "word", refusal_class={})
    _fails_by(_line(tmp_path, formats=none), "words.r.1", "and the format has no syntax refusal")
    other = _formats(tmp_path, "word", refusal_class={"syntax": made_up.OtherSyntaxError})
    assert (
        "the adapter states word's syntax refusal of the class OtherSyntaxError, which is no class"
        " of the kind" in _line(tmp_path, formats=other).faults
    )


def test_a_part_of_the_input_the_adapter_names_is_held_whatever_its_length(
    tmp_path: Path,
) -> None:
    """A refusal that holds two letters of the input passes the hold of a run of three, and fails
    where the adapter names them; a part the text does not hold is passed over, and one that
    cannot be moved holds nothing, and its reads are listed under the heading of what is not
    held."""
    assert moved_part("a9zZ:\u00e9") == "b0aA:\u00e9"
    unnamed = _formats(tmp_path, "word", hidden_parts=None)
    for plant in ("leak-short", "leak-short-note", "leak-short-member", "leak-short-tuple"):
        with planted(plant):
            assert not _line(tmp_path, formats=unnamed).failed
    with planted("leak-short-list"):
        line = _line(tmp_path, formats=unnamed)
    assert not line.failed
    assert (
        "NOT HELD: word: the adapter names no part of the input a refusal must not hold whatever"
        " its length, so one of one or two code points of printable ASCII is held by no hold"
        in line.notes
    )
    assert (
        "NOT HELD: word: the parts of the input a refusal must not hold whatever their length are"
        " the adapter's, word_format.<locals>.<lambda>, which the reader cannot judge"
        in _line(tmp_path).notes
    )
    line = _line(tmp_path)
    assert not line.failed
    assert not [n for n in line.notes if "the parts of the input the adapter names, in" in n]
    unmoved = _formats(tmp_path, "word", hidden_parts=lambda case: [":"])
    assert not [
        n
        for n in _line(tmp_path, formats=unmoved).notes
        if "the parts of the input the adapter names, in" in n
    ]
    hub = _hub(tmp_path)
    fa = hub.adapter.formats["word"]
    case = next(c for c in hub.cases if c.id == "words.r.1")
    here = made_up.WordSyntaxError("refused at 2", "CHARACTER", 2)
    port = PortRefusal("syntax", "CHARACTER", index=2)
    elsewhere = made_up.WordSyntaxError("refused at 1", "CHARACTER", 1)
    again = hidden_part_faults(
        hub, fa, case, "read", here, port, lambda t: Outcome(raised=elsewhere)
    )
    assert again == []
    said = made_up.WordSyntaxError("refused at 2", "CHARACTER", 2)
    made_up._SAID[id(said)] = (said, " after bc")
    asked: list[str] = []

    def reading(text: str) -> Outcome:
        asked.append(text)
        return Outcome(raised=here)

    class Slotted(made_up.WordSyntaxError):
        __slots__ = ("detail",)
        detail: str

    slotted = [Slotted("refused at 2", "CHARACTER", 2) for _ in range(2)]
    slotted[0].detail, slotted[1].detail = "ab", "bc"
    assert _words_of(slotted[0]) != _words_of(slotted[1])
    two = replace(fa, hidden_parts=lambda case: ["C", "ab"])
    assert hidden_part_faults(hub, two, case, "read", here, port, reading) == []
    assert asked == ["bcD"]
    holding = made_up.WordSyntaxError("refused at 2", "CHARACTER", 2)
    holding.args = (*holding.args, "bc")
    assert hidden_part_faults(hub, fa, case, "read", here, port, lambda t: Outcome(raised=holding))
    assert hidden_part_faults(hub, fa, case, "read", here, port, lambda t: Outcome(raised=said))
    breaking = _formats(tmp_path, "word", hidden_parts=lambda case: ["\u00e9"])
    note = (
        "NOT HELD: word: the parts of the input the adapter names, in 1 reads whose refusal is"
        " another where they are moved, or which have no digit or letter to move"
    )
    assert note in _line(tmp_path, formats=breaking).notes


def test_a_value_s_case_asks_more_value_after_its_writes(tmp_path: Path) -> None:
    """A case of a value asks ``more_value`` after its writes, with the port's value and what each
    write answered; what it asks through ``recorded`` is tallied and held to the figures, and a
    fault of the library only it asks fails the case."""
    seen: list[tuple[str, Any, dict[str, Any]]] = []

    def named(case: Any, value: Any, answered: Mapping[str, Outcome]) -> list[str]:
        seen.append((case.id, value, {k: v.value for k, v in answered.items()}))
        if value is None or not 0 <= value.n <= 9:
            return []
        name = recorded(made_up.digit_name, value.n)
        return [] if name == "five" or value.n != 5 else [f"digit_name answered {name!a}"]

    def required(case: Any) -> list[str]:
        return ["digit_name"] if case.value is not ABSENT and 0 <= case.value["n"] <= 9 else []

    unrequired = _formats(tmp_path, "count", more_value=named)
    assert (
        "NOT HELD: count: more_value is stated and more_required is not, so no figure holds what"
        " it asks" in _line(tmp_path, formats=unrequired).notes
    )
    asking = _formats(tmp_path, "count", more_value=named, more_required=required)
    line = _line(tmp_path, formats=asking)
    assert not line.failed
    assert line.asked["digit_name"] == FIGURES.asked["digit_name"] + 1
    five = next(each for each in seen if each[1] == made_up.Count(5))
    assert five[2]["CountFormat.write"] == "5"
    with planted("name-of-five"):
        assert not _line(tmp_path).failed
        line = _line(tmp_path, formats=asking)
    assert [d for ds in line.failed.values() for d in ds] == ["digit_name answered 'fiv'"]
    held = run(_hub(tmp_path, counts=FIGURES, formats=asking))
    _faults_by(
        held.faults,
        "the run asked digit_name 3 times, and the adapter states 2",
        "the run asked digit_name, of the section The names of digits, 3 times",
    )


def test_a_statement_of_figures_takes_no_place_of_the_readme_s_or_the_case_s(
    tmp_path: Path,
) -> None:
    """A statement of ``option_figures`` is used only of an option set to what is no length,
    integer or switch: a length's bound is the README's, and an integer's the case's, whatever the
    adapter states, and a statement that could take their place is a fault of the adapter."""

    def off(value: Any, side: str, caller: bool) -> dict[str, Any]:
        return {"bound": value + (0 if caller else 1)}

    def negated(value: Any, side: str, caller: bool) -> dict[str, Any]:
        n = value["n"] if isinstance(value, dict) else value
        return {"bound": -n} if caller else made_up._max_figures(value, side, caller)

    lengths = _formats(tmp_path, "count", option_figures={"max_length": off, "min_length": off})
    with planted("length-bound-off"):
        line = _line(tmp_path, formats=lengths)
    assert line.failed
    assert "the adapter states the figures of count's option max_length, a length" in line.faults
    ints = _formats(tmp_path, "count", option_figures={"max": negated})
    with planted("max-handed-int-bound"):
        assert _line(tmp_path, formats=ints).failed
    digits = _formats(tmp_path, "count", option_figures={"max_digits": off})
    assert (
        "the adapter states the figures of count's option max_digits, which every case sets to an"
        " integer or a switch" in _line(tmp_path, formats=digits).faults
    )
    assert not _line(tmp_path).faults


def test_a_write_s_message_that_follows_the_text_as_the_read_s_does_is_not_held(
    tmp_path: Path,
) -> None:
    """A write of a text is held to refuse the moved text in the same message only where the
    format's read does: a library whose read and write messages both follow the text fails on its
    read, and not on its write."""
    with planted("message-varies"):
        line = _line(tmp_path)
    failed = [d for ds in line.failed.values() for d in ds]
    assert any("read(str)'s refusal message changes with the text" in d for d in failed), failed
    assert not any("write_str" in d and "message changes" in d for d in failed), failed


class _OctetsAlone(made_up.CountFormat):
    """The made-up count, as a format of octets alone: a ``str`` is refused by the host."""

    def _read(self, text: Any, pos: int, endpos: int, quiet: bool = False) -> int | None:
        if isinstance(text, str):
            raise TypeError("a format of octets alone")
        return super()._read(text, pos, endpos, quiet)


def _make_octets_alone(options: Any, callers: Any) -> made_up.CountFormat:
    given = dict(options or {})
    if callers is not None:
        given |= {"read_refusal": callers.read, "write_refusal": callers.write}
    return _OctetsAlone(**given)


def test_a_format_of_octets_alone_is_read_again_in_octets(tmp_path: Path) -> None:
    """The library's own wording in a refusal of a format of octets alone is proved by reading
    the text again as its UTF-8, since the format refuses a ``str``: "refused for CHARACTER" of
    the octets of ``for`` is no leak. The read that holds a write of a text reads its UTF-8 too,
    so a write whose message follows the text fails."""

    formats = _formats(
        tmp_path, "count", make=_make_octets_alone, reads_strings=False, standard=None
    )
    line = _line(tmp_path, _cases(_wording_cases), formats=formats)
    assert "count-reads.r.9" not in line.failed, line.failed["count-reads.r.9"][:4]
    with planted("leak-message"):
        line = _line(tmp_path, _cases(_wording_cases), formats=formats)
    assert any("message holds" in d for d in line.failed["count-reads.r.9"])
    with planted("write-str-first"):
        line = _line(tmp_path, formats=formats)
    words = "write_str's refusal message changes with the text where the refusal does not"
    assert any(words in d for d in line.failed["count-reads.r.1"]), line.failed


def _unmoved_cases(cases: Cases) -> None:
    cases["count-reads"].append(
        {
            "id": "count-reads.r.10",
            "format": "count",
            "input": "---",
            "refused": {"reason": "CHARACTER", "index": 0},
        }
    )


def test_a_text_no_move_changes_is_not_excused_as_wording(tmp_path: Path) -> None:
    """A text with no ASCII digit or letter is the same moved, so a reread proves nothing of it:
    a message that holds ``---`` holds the input."""
    with planted("leak-message"):
        line = _line(tmp_path, _cases(_unmoved_cases))
    failed = line.failed["count-reads.r.10"]
    assert any("CountFormat.read(str)'s refusal message holds the whole text" in d for d in failed)


def test_a_reread_refused_by_the_host_proves_no_wording(tmp_path: Path) -> None:
    """A reread of the text and of the moved text that the host refuses, in the same words both
    times, proves nothing of the library's wording: a format the adapter states reads a ``str``
    and that refuses one by the host still has its refusal of octets held."""

    formats = _formats(tmp_path, "count", make=_make_octets_alone, standard=None)
    with planted("leak-message"):
        line = _line(tmp_path, _cases(_wording_cases), formats=formats)
    failed = line.failed["count-reads.r.9"]
    assert any("read(bytes)'s refusal message holds the whole text" in d for d in failed), failed


def test_a_format_whose_cases_a_declaration_skips_may_be_asked_nothing(tmp_path: Path) -> None:
    """A format asked nothing is no fault where a capability the adapter declares skips each case
    of it."""
    own = {"digit-names": lambda case: case.format == "digit-name"}
    formats = _formats(tmp_path, "digit-name", make=lacking, more=None, more_required=None)
    hub = _hub(tmp_path, formats=formats, own=own, declared={"digit-names": "made up"})
    assert lacking_faults(hub) == []
    assert lacking_faults(_hub(tmp_path, formats=formats, own=own)) != []


def test_the_surroundings_unstated_shun_the_characters_of_a_case_s_options(
    tmp_path: Path,
) -> None:
    """A character an option of a case holds, unescaped, is no character of the surroundings
    chosen, and one the adapter states is a fault naming it."""
    hub = _hub(tmp_path)
    taken, keyed = AROUND_CHARACTERS[0][:2]
    families = [
        replace(f, cases=[replace(c, options={"name": taken, keyed: 1}) for c in f.cases])
        for f in hub.families
    ]
    unset = {
        n: replace(fa, around=None, around_octets=None) for n, fa in hub.adapter.formats.items()
    }
    held = replace(hub, families=families, adapter=replace(hub.adapter, formats=unset))
    (before, after), _ = around_of(with_around(held).formats["count"])
    assert taken not in before + after
    assert keyed not in before + after
    stated = replace(held, adapter=replace(held.adapter, formats=hub.adapter.formats))
    assert any(f"shares {taken!a}" in f for f in around_faults(stated))


def test_a_refusal_s_index_is_a_figure_it_may_write(tmp_path: Path) -> None:
    """The index of a refusal is among the figures its words may write whole."""
    hub = _hub(tmp_path)
    case = next(c for c in hub.cases if c.id == "count-reads.r.1")
    port = PortRefusal("syntax", "CHARACTER", index=123)
    assert "123" in input_of(hub, case, port, Source((("x", "the whole text"),))).figures


def test_a_write_is_not_held_by_a_read_the_host_refuses(tmp_path: Path) -> None:
    """A write of a text is held to the moved text's message only where the read refuses both by
    the library: a read the host refuses proves nothing, and a write whose message follows the
    text is not held by it."""

    formats = _formats(tmp_path, "count", make=_make_octets_alone, standard=None)
    with planted("message-varies"):
        line = _line(tmp_path, formats=formats)
    failed = [d for ds in line.failed.values() for d in ds]
    assert not any("write_str" in d and "message changes" in d for d in failed), failed


def test_each_call_of_each_value_function_is_recorded_and_held_by_its_arity() -> None:
    """The reader records each call of each callable of a read's arguments by its place among the
    callables, and holds each to the arity stated for it: one figure for all, or one each; a call
    by keyword fails, and a text placed is held by identity."""
    log: list[HandedCall] = []
    first, start, second = recorded_extra((lambda *a: a, (), lambda *a, **k: a), log)
    assert start == ()
    first(1, 2)
    second(3)
    second(4, at=5)
    assert log == [
        HandedCall(0, (1, 2), ()),
        HandedCall(1, (3,), ()),
        HandedCall(1, (4,), ("at",)),
    ]
    given = Given("str", "abc", None, None, lambda at: at, "abc", False, str)
    assert handed_faults("r", Handed((2, 1)), given, log) == [
        "r handed the value function at by keyword"
    ]
    assert handed_faults("r", Handed(2), given, log[:2]) == [
        "r handed the value function 1 arguments, expected 2"
    ]
    text = given.text
    calls = [HandedCall(0, (text, 0, 3), ()), HandedCall(0, ("".join(["ab", "c"]), 0, 3), ())]
    assert handed_faults("r", Handed(3, (0, 1, 2)), given, calls) == [
        "r handed the value function another text than it was given"
    ]
