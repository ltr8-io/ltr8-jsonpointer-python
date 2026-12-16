"""
The project's conformance suite, the hub's ``conformance/cases/`` at the commit ``SUITE_PIN`` names,
which ``scripts/fetch-suite.sh`` brings into ``.suite/``.

``run_suite`` asks every case of a suite of the library and reports what it asked and what failed.
The test of the real suite and the tests that plant a wrong answer both go through it. A suite that
is not fetched, or is of another commit, fails. ``LTR8_HUB_JSONPOINTER`` names a checkout of the hub
to read in place of ``.suite/``, so that a change of the suite is tried before the pin moves, and a
copy with wrong answers planted in it is shown to fail.
"""

import ast
import os
import re
from collections import Counter
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field, replace
from functools import cache
from pathlib import Path
from typing import Any

import pytest

from ltr8.jsonpointer import (
    JsonPointer,
    JsonPointerConstraintError,
    JsonPointerFragmentParser,
    JsonPointerParser,
    JsonPointerParserError,
    JsonPointerSyntaxError,
    array_index,
    is_after_last,
    is_array_index,
)
from tests import LONE
from tests.suite_reader import (
    Accepted,
    Broken,
    Case,
    Family,
    Format,
    NoParser,
    Refused,
    Shape,
    Written,
    read_suite,
)

ROOT = Path(__file__).resolve().parent.parent

# The cases of each file at the commit pinned, from the hub's table of the families, so that a
# moved pin shows what it brings.
FAMILIES = {
    "array-index.json": 167,
    "beyond-ascii.json": 508,
    "choice-array-index-bound.json": 16,
    "choice-fragment-input.json": 16,
    "choice-length-limit.json": 185,
    "choice-lone-surrogates.json": 60,
    "escapes.json": 156,
    "first-fault.json": 176,
    "fragment-escapes.json": 156,
    "fragment-grammar.json": 282,
    "fragment-spellings.json": 192,
    "grammar.json": 424,
    "host-patterns.json": 48,
    "module-tables.json": 141,
    "octets.json": 421,
    "percent-utf8.json": 283,
    "rfc-examples.json": 50,
    "sampled.json": 300,
    "writes.json": 322,
}
TOTAL = 3_903
SKIPPED = 522
# What the hub's README lists under The capabilities, by the number of cases that mark each.
CAPABILITIES = {"octets": 522, "lone_surrogates": 122, "ENCODING": 16}
# The port reads a ``str`` alone, and a ``bytes`` text is a ``TypeError``: it lacks ``octets``, and
# skips the cases of octets. A ``str`` holds a lone surrogate, so it has that, and a token to write
# that holds one is refused, so it has the writer's ``ENCODING``.
DECLARED: frozenset[str] = frozenset({"octets"})
# The cases that state an option below 0, which an unsigned type could not hold. This port holds
# them, and refuses each.
BELOW_ZERO = 4
OPTIONS_REFUSED = 14
FORMATS_OF_THE_SUITE = {"pointer": 1_827, "fragment": 1_774, "array-index": 302}

# What the hub's README says of the formats.

_LARGEST = 2**53 - 1


def _is_int(value: Any) -> bool:
    return type(value) is int


def _is_token(value: Any) -> bool:
    # A token is a string, or the code points of one that holds a lone surrogate.
    if isinstance(value, str):
        return not any(0xD800 <= ord(c) < 0xE000 for c in value)
    return (
        isinstance(value, list)
        and all(type(c) is int and 0 <= c <= 0x10FFFF for c in value)
        and any(0xD800 <= c < 0xE000 for c in value)
    )


def _is_tokens(value: Any) -> bool:
    return isinstance(value, list) and all(map(_is_token, value))


def _is_answer(value: Any) -> bool:
    if not isinstance(value, dict) or not {"array_index", "after_last"} <= value.keys():
        return False
    if value.keys() - {"array_index", "after_last", "value"}:
        return False
    if type(value["array_index"]) is not bool or type(value["after_last"]) is not bool:
        return False
    if "value" not in value:
        return True
    return value["array_index"] and _is_int(value["value"]) and 0 <= value["value"] <= _LARGEST


_OPTIONS: dict[str, Shape] = {"min_length": _is_int, "max_length": _is_int}
_LENGTHS = frozenset(_OPTIONS)

FORMATS = {
    "pointer": Format(
        _is_tokens,
        _OPTIONS,
        {"ENCODING": True, "START": True, "ESCAPE": True},
        _LENGTHS,
        frozenset({"max_length"}),
        writes=True,
    ),
    "fragment": Format(
        _is_tokens,
        _OPTIONS,
        {"CHARACTER": True, "PERCENT": True, "ENCODING": True, "START": True, "ESCAPE": True},
        _LENGTHS,
        frozenset({"max_length"}),
        writes=True,
    ),
    "array-index": Format(_is_answer),
}

# What the library answers, as the suite states it.

Read = Callable[..., Any]


def _reads(case: Case) -> Iterator[tuple[str, Read, Read, Read]]:
    """
    Each read the library has for the case's format, made with its options: its name, the read that
    raises, the one that answers None, and the one that answers whether. A case that sets no option
    is asked of the plain reads and of a parser made with none.
    """
    fragment = case.format == "fragment"
    if not case.options:
        if fragment:
            yield (
                "JsonPointer.parse_fragment",
                JsonPointer.parse_fragment,
                JsonPointer.try_parse_fragment,
                JsonPointer.is_valid_fragment,
            )
        else:
            yield (
                "JsonPointer.parse",
                JsonPointer.parse,
                JsonPointer.try_parse,
                JsonPointer.is_valid,
            )
    parser = (JsonPointerFragmentParser if fragment else JsonPointerParser)(**case.options)
    yield "parser.parse", parser.parse, parser.try_parse, parser.is_valid


# A case is asked of its text alone, and of its text in a larger one whose characters on either side
# would change the answer if they were read, and whose length in UTF-8 is not its length.
_BEFORE = {"pointer": "\U000000e9~/", "fragment": "\U000000e9#%"}
_AFTER = {"pointer": f"~\U0001f600{LONE}", "fragment": "%4\U0001f600#"}

# How many cases were asked the writer, for the test that counts them.
WRITTEN: Counter[str] = Counter()


def _tokens(value: list[Any]) -> list[str]:
    return ["".join(map(chr, token)) if isinstance(token, list) else token for token in value]


def judge(case: Case) -> list[str]:
    """What the library answers that the case does not state, a line for each entry point."""
    if isinstance(case.outcome, NoParser):
        parser = JsonPointerFragmentParser if case.format == "fragment" else JsonPointerParser
        try:
            parser(**case.options)
        except ValueError:
            return []
        except Exception as error:  # whatever else is raised fails the case, and not the run
            return [f"options: the options raise {error!r}, and not a ValueError"]
        return ["options: the options make a parser"]
    if case.format == "array-index":
        return _judge_token(case)
    if isinstance(case.outcome, Written):
        return _judge_value(case)
    if case.text is None:
        raise AssertionError(f"{case.id} has no text")
    text = case.text
    failures: list[str] = []
    wanted = _expected(case, 0)
    for name, read, attempt, valid in _reads(case):
        answer = _answer(read, text, 0, len(text))
        if answer != wanted:
            failures.append(f"read: {name}: {answer}, and not {wanted}")
        before, after = _BEFORE[case.format], _AFTER[case.format]
        larger, start = before + text + after, len(before)
        expected = _expected(case, start)
        answer = _answer(read, larger, start, start + len(text))
        if answer != expected:
            failures.append(f"range: {name} in a larger text: {answer}, and not {expected}")
        tried = _answer(attempt, text, 0, len(text), raising=False)
        if tried != (wanted if wanted[0] == "read" else ("read", None)):
            failures.append(f"try: {name}, the read that answers None: {tried}")
        if valid(text, 0, len(text)) is not (wanted[0] == "read"):
            failures.append(f"valid: is_valid of {name}: {wanted[0] != 'read'}")
    if isinstance(case.outcome, Accepted):
        failures += _judge_accepted(case, case.outcome)
    return failures


def _judge_accepted(case: Case, accepted: Accepted) -> list[str]:
    WRITTEN[case.id] += 1
    fragment = case.format == "fragment"
    tokens = _tokens(accepted.value)
    pointer = JsonPointer(tokens)
    failures = []
    if pointer.tokens != tuple(tokens):
        failures.append(f"tokens: {pointer.tokens}, and not {tokens}")
    written = pointer.fragment() if fragment else str(pointer)
    if written != accepted.written:
        failures.append(f"written: {written!a}, and not {accepted.written!a}")
    # The text written is read again, under the case's maximum and no minimum.
    limit = {"max_length": case.options["max_length"]} if "max_length" in case.options else {}
    again = (JsonPointerFragmentParser if fragment else JsonPointerParser)(**limit)
    reread = again.try_parse(accepted.written or "")
    if reread != pointer:
        failures.append(f"again: the written text is read as {reread!r}")
    if tokens:
        parent = pointer.parent
        if parent is None or parent.tokens != tuple(tokens[:-1]):
            failures.append(f"parent: {parent!r}")
        elif str(parent) != str(JsonPointer(tokens[:-1])) or parent.child(tokens[-1]) != pointer:
            failures.append("parent: the parent's child is not the pointer")
    if str(JsonPointer()) != "" or JsonPointer().tokens != ():
        failures.append("empty: the pointer of no token has text")
    if fragment:
        read = JsonPointerFragmentParser(**case.options).try_parse(case.text or "")
        if read != pointer:
            failures.append(f"fragment: the read is {read!r}")
    return failures


def _judge_value(case: Case) -> list[str]:
    assert isinstance(case.outcome, Written)
    tokens = _tokens(case.value)
    fragment = case.format == "fragment"
    try:
        pointer = JsonPointer(tokens)
        written = pointer.fragment() if fragment else str(pointer)
    except JsonPointerParserError as error:
        return [f"value: refused for {error!r}, and the case writes {case.outcome.text!a}"]
    except Exception as error:  # whatever else is raised fails the case, and not the run
        return [f"value: raised {error!r}"]
    return [] if written == case.outcome.text else [f"value: {written!a}"]


def _judge_value_refused(case: Case) -> list[str]:
    # A case of a token to write that is refused: the verdict alone, and the port's own error, which
    # is a plain ``ValueError`` and no refusal of a text.
    tokens = _tokens(case.value)
    try:
        JsonPointer(tokens)
    except ValueError as error:
        return [] if type(error) is ValueError else [f"value: {error!r}"]
    except Exception as error:  # whatever else is raised fails the case, and not the run
        return [f"value: raised {error!r}"]
    return ["value: a pointer was made of tokens that are refused"]


def _judge_token(case: Case) -> list[str]:
    if case.text is None or not isinstance(case.outcome, Accepted):
        raise AssertionError(f"{case.id} is no question of a token")
    stated = case.outcome.value
    answers = {
        "array_index": is_array_index(case.text),
        "value": array_index(case.text),
        "after_last": is_after_last(case.text),
    }
    wanted = {
        "array_index": stated["array_index"],
        "value": stated.get("value"),
        "after_last": stated["after_last"],
    }
    # A value is an ``int`` and not a ``bool``, which would equal 0 and 1.
    return [
        f"token: {name} is {answers[name]!r}, and not {wanted[name]!r}"
        for name in wanted
        if answers[name] != wanted[name] or type(answers[name]) is not type(wanted[name])
    ]


def _expected(case: Case, start: int) -> tuple[object, ...]:
    match case.outcome:
        case Refused(reason, index):
            return ("refused", reason, None if index is None else index + start)
        case Broken(constraint):
            # The suite names the option as the port takes it, and the port names it as a reason is.
            return ("broken", constraint.upper())
        case Accepted(value):
            return ("read", tuple(_tokens(value)))
    raise AssertionError(f"{case.id} states no answer to a read")


def _answer(  # noqa: PLR0911 -- an answer for each kind of thing a read can give
    read: Read, text: str, pos: int, endpos: int, *, raising: bool = True
) -> tuple[object, ...]:
    try:
        answer = read(text, pos, endpos)
    except JsonPointerSyntaxError as error:
        return ("refused", error.reason, error.index)
    except JsonPointerConstraintError as error:
        return ("broken", error.constraint)
    except Exception as error:  # whatever else is raised fails the case, and not the run
        return ("raised", repr(error))
    if answer is None and not raising:
        return ("read", None)
    if isinstance(answer, bool):
        return ("read", None) if not answer else ("valid",)
    if type(answer) is not JsonPointer:
        return ("raised", f"{type(answer).__name__} is no JsonPointer")
    return ("read", answer.tokens)


# The suite, run once.


@dataclass
class Report:
    """What ``run_suite`` asked of a suite, and what it found."""

    files: int = 0
    cases: int = 0
    run: int = 0
    skipped: Counter[str] = field(default_factory=Counter)
    # The failures of each case that failed, by its id, and the faults of the suite.
    failed: dict[str, list[str]] = field(default_factory=dict)
    faults: list[str] = field(default_factory=list)
    by_file: dict[str, int] = field(default_factory=dict)

    @property
    def passed(self) -> int:
        return self.run - len(self.failed)


def run_suite(suite: Mapping[str, Family], declared: frozenset[str] = DECLARED) -> Report:
    """Asks every case of the suite that is not skipped, and reports. It raises nothing."""
    report = Report()
    for name, family in suite.items():
        report.faults += [f"{name or 'suite'}: {fault}" for fault in family.faults]
        if name:
            report.files += 1
            report.by_file[name] = len(family.cases)
        for case in family.cases:
            report.cases += 1
            marks = case.capabilities & declared
            if marks:
                report.skipped.update(marks)
                continue
            report.run += 1
            failures = _judge_case(case)
            if failures:
                report.failed[case.id] = failures
    return report


def _judge_case(case: Case) -> list[str]:
    try:
        if isinstance(case.outcome, Refused) and case.format != "array-index" and case.value:
            return _judge_value_refused(case)
        return judge(case)
    except Exception as error:  # a case that raises fails, and the others are asked
        return [f"raised {error!r}"]


def load_suite(root: Path) -> dict[str, Family]:
    """The suite of the checkout at ``root``: fetched, and fetched at the commit it pins."""
    other = os.environ.get("LTR8_HUB_JSONPOINTER")
    if other is not None:
        return read_suite(Path(other) / "conformance" / "cases", FORMATS)
    fetched = root / ".suite" / "PIN"
    pin = (root / "SUITE_PIN").read_text(encoding="ascii")
    if not fetched.is_file() or fetched.read_text(encoding="ascii") != pin:
        missing = "the suite is not fetched at the commit of SUITE_PIN: run scripts/fetch-suite.sh"
        return {"": Family(faults=[missing])}
    return read_suite(root / ".suite" / "cases", FORMATS)


@cache
def _suite() -> dict[str, Family]:
    return load_suite(ROOT)


def _cases() -> list[Case]:
    return [case for family in _suite().values() for case in family.cases]


@cache
def _report() -> Report:
    return run_suite(_suite())


@pytest.mark.parametrize("file", [*FAMILIES, ""], ids=lambda file: file or "suite")
def test_answers_every_case(file: str) -> None:
    family = _suite().get(file)
    assert family is not None, f"{file} is not in the suite"
    prefix = f"{file or 'suite'}: "
    failures = [fault for fault in _report().faults if fault.startswith(prefix)]
    for case in family.cases:
        if case.id in _report().failed:
            failures += [f"{case.id}: {failure}" for failure in _report().failed[case.id]]
    if failures:
        pytest.fail(f"{file}\n" + "\n".join(failures[:50]), pytrace=False)


def test_asks_every_case_there_is() -> None:
    report = _report()
    assert report.faults == []
    assert report.failed == {}
    assert report.by_file == FAMILIES
    assert report.files == len(FAMILIES) == 19
    assert report.cases == TOTAL == sum(FAMILIES.values())
    cases = _cases()
    assert Counter(case.format for case in cases) == FORMATS_OF_THE_SUITE
    marked = Counter(mark for case in cases for mark in case.capabilities)
    assert marked == CAPABILITIES
    assert marked.keys() >= DECLARED
    # The cases that mark a capability the port lacks are skipped, and no others.
    assert frozenset({"octets"}) == DECLARED
    assert report.skipped == Counter({"octets": SKIPPED})
    assert sum(report.skipped.values()) == SKIPPED
    assert report.run == TOTAL - SKIPPED == 3_381
    assert report.passed == report.run
    assert all("octets" in case.capabilities for case in cases if case.capabilities & DECLARED)
    # The cases of an option below 0 are run, and each is refused.
    below = [
        case
        for case in cases
        if any(number < 0 for number in case.options.values())
        and isinstance(case.outcome, NoParser)
    ]
    assert len(below) == BELOW_ZERO
    assert all(not case.capabilities & DECLARED for case in below)
    assert sum(isinstance(case.outcome, NoParser) for case in cases) == OPTIONS_REFUSED
    # Both kinds of a lone surrogate are run: a text of one, and a token to write.
    run = [case for case in cases if not case.capabilities & DECLARED]
    assert sum("lone_surrogates" in case.capabilities for case in run) == 122
    assert sum("ENCODING" in case.capabilities for case in run) == 16


def test_no_test_skips_and_one_that_does_fails(pytester: pytest.Pytester) -> None:
    # A check that the suite was fetched, made a skip, would pass where the suite is not there. The
    # conftest of the tests turns a skip into a failure, and this is seen in a run of its own.
    pytester.makeconftest((Path(__file__).parent / "conftest.py").read_text(encoding="utf-8"))
    pytester.makepyfile(
        """
        import pytest

        def test_skips():
            pytest.skip("not fetched")

        @pytest.mark.skip
        def test_is_marked():
            pass

        def test_passes():
            pass
        """
    )
    result = pytester.runpytest_inprocess()
    result.assert_outcomes(passed=1, failed=1, errors=1)
    assert "no test of this library is" in result.stdout.str()
    # And nothing in these tests asks for a skip.
    for path in sorted(Path(__file__).parent.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        asked = {
            node.attr if isinstance(node, ast.Attribute) else node.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Attribute | ast.Name)
        }
        assert not asked & {"skip", "skipif", "importorskip", "xfail"}, path.name


def test_asks_the_writer_of_every_accepted_case_of_text() -> None:
    cases = [case for case in _cases() if not case.capabilities & DECLARED]
    WRITTEN.clear()
    for case in cases:
        if isinstance(case.outcome, Accepted) and case.format != "array-index":
            assert _judge_accepted(case, case.outcome) == [], case.id
    accepted = [
        case
        for case in cases
        if isinstance(case.outcome, Accepted) and case.format != "array-index"
    ]
    assert len(WRITTEN) == len(accepted) == 1_120
    assert sum(case.format == "fragment" for case in accepted) == 596
    assert sum(case.format == "pointer" for case in accepted) == 524


def test_the_pin_is_one_commit_and_the_suite_is_that_commit() -> None:
    pin = (ROOT / "SUITE_PIN").read_text(encoding="ascii")
    assert re.fullmatch("[0-9a-f]{40}\n", pin)
    if "LTR8_HUB_JSONPOINTER" not in os.environ:
        assert (ROOT / ".suite" / "PIN").read_text(encoding="ascii") == pin


def test_a_suite_that_is_not_fetched_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LTR8_HUB_JSONPOINTER", raising=False)
    pin = "0" * 40 + "\n"
    (tmp_path / "SUITE_PIN").write_text(pin, encoding="ascii")
    nothing = load_suite(tmp_path)
    report = run_suite(nothing)
    assert report.faults == [
        "suite: the suite is not fetched at the commit of SUITE_PIN: run scripts/fetch-suite.sh"
    ]
    assert report.cases == 0
    # A suite of another commit is no better than none, though its files are there.
    (tmp_path / ".suite").mkdir()
    (tmp_path / ".suite" / "PIN").write_text("1" * 40 + "\n", encoding="ascii")
    assert load_suite(tmp_path).keys() == {""}
    # A suite of no file asks nothing and has no fault of its own: what refuses it is the counts of
    # the real suite, which ``test_asks_every_case_there_is`` holds.
    assert run_suite({}).faults == []
    assert run_suite({}).cases == 0


# Wrong answers planted in the cases that the real suite holds, and asked through ``run_suite``.


def _planted(case: Case, **changes: Any) -> Report:
    """The suite with one case changed, run as the real one is."""
    suite = {
        name: replace(family, cases=[case if c.id == case.id else c for c in family.cases])
        for name, family in _suite().items()
    }
    return run_suite(suite)


def _first_and_last(select: Callable[[Case], bool]) -> list[Case]:
    chosen = [case for case in _cases() if not case.capabilities & DECLARED and select(case)]
    assert chosen, "no case is of the kind"
    return [chosen[0], chosen[-1]]


# The checks of ``judge`` that a wrong answer fails, by what the wrong case is. A planted case
# fails exactly the checks it should, and no more or fewer: one that is gone is seen at once.
READ = frozenset({"read", "range"})
FLIPPED = READ | {"try", "valid"}
TOKENS = READ | {"try", "again", "written"}
Checks = frozenset[str] | tuple[frozenset[str], ...]
VALUE = frozenset({"value"})
OPTIONS = frozenset({"options"})
TOKEN = frozenset({"token"})


def _also_fragment(case: Case, checks: frozenset[str]) -> frozenset[str]:
    """A case of a fragment that is stated read is read again as a fragment, a check of its own."""
    return checks | {"fragment"} if case.format == "fragment" else checks


def _fails(case: Case, wrong: Case, checks: Checks) -> None:
    """The wrong case alone fails, in exactly the checks named, and the true one passes."""
    assert _report().failed.get(case.id) is None
    report = _planted(wrong)
    assert list(report.failed) == [case.id], case.id
    failed = frozenset(line.split(":")[0] for line in report.failed[case.id])
    allowed = checks if isinstance(checks, tuple) else (checks,)
    assert failed in allowed, (case.id, sorted(failed), report.failed[case.id])


def _is(
    kind: type, fmt: str | None = None, *, options: bool | None = None
) -> Callable[[Case], bool]:
    def select(case: Case) -> bool:
        return (
            isinstance(case.outcome, kind)
            and (fmt is None or case.format == fmt)
            and (options is None or bool(case.options) is options)
        )

    return select


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_wrong_reason_and_a_wrong_index(fmt: str) -> None:
    for case in _first_and_last(_is(Refused, fmt)):
        assert isinstance(case.outcome, Refused)
        reasons = ("CHARACTER", "PERCENT", "ENCODING", "START", "ESCAPE")
        other = reasons[(reasons.index(case.outcome.reason) + 1) % 5]
        _fails(case, replace(case, outcome=Refused(other, case.outcome.index)), READ)
        index = case.outcome.index
        assert index is not None
        _fails(case, replace(case, outcome=Refused(case.outcome.reason, index + 1)), READ)
        if index:
            _fails(case, replace(case, outcome=Refused(case.outcome.reason, index - 1)), READ)


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_refusal_that_is_a_read_and_a_read_that_is_a_refusal(fmt: str) -> None:
    for case in _first_and_last(_is(Refused, fmt, options=False)):
        _fails(case, replace(case, outcome=Accepted([], "")), _also_fragment(case, FLIPPED))
    for case in _first_and_last(_is(Accepted, fmt)):
        _fails(case, replace(case, outcome=Refused("START", 0)), FLIPPED)


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_wrong_token_first_or_last_and_one_too_many_or_few(fmt: str) -> None:
    wanted = _first_and_last(lambda case: _is(Accepted, fmt)(case) and len(_accepted(case)) >= 2)
    wanted += _first_and_last(_is(Accepted, fmt, options=True))
    for case in wanted:
        tokens = _accepted(case)
        for changed in (
            [tokens[0] + "x", *tokens[1:]],
            [*tokens[:-1], tokens[-1] + "x"],
            [*tokens, ""],
            tokens[:-1],
            tokens[::-1] if tokens[::-1] != tokens else [*tokens, "x"],
        ):
            assert isinstance(case.outcome, Accepted)
            wrong = replace(case, outcome=Accepted(changed, case.outcome.written))
            _fails(case, wrong, _also_fragment(case, TOKENS))


def _accepted(case: Case) -> list[str]:
    assert isinstance(case.outcome, Accepted)
    return list(case.outcome.value)


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_wrong_written_text(fmt: str) -> None:
    for case in _first_and_last(_is(Accepted, fmt)):
        assert isinstance(case.outcome, Accepted)
        for written in ((case.outcome.written or "") + "a", "", "/", "#", "x" * 3):
            if written == case.outcome.written:
                continue
            wrong = replace(case, outcome=Accepted(case.outcome.value, written))
            _fails(case, wrong, frozenset({"again", "written"}))


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_wrong_written_value(fmt: str) -> None:
    for case in _first_and_last(_is(Written, fmt)):
        assert isinstance(case.outcome, Written)
        _fails(case, replace(case, outcome=Written(case.outcome.text + "a")), VALUE)
        _fails(
            case,
            replace(case, outcome=Written(""))
            if case.outcome.text
            else replace(case, outcome=Written("/")),
            VALUE,
        )


def test_finds_a_wrong_token_of_a_value_and_a_wrong_refusal_of_a_value() -> None:
    for case in _first_and_last(lambda c: _is(Written)(c) and len(c.value) >= 2):
        assert isinstance(case.outcome, Written)
        for value in (
            [*case.value[:-1], case.value[-1] + "x"],
            [case.value[0] + "x", *case.value[1:]],
        ):
            _fails(case, replace(case, value=value), VALUE)
    for case in _first_and_last(lambda c: _is(Refused)(c) and bool(c.value)):
        # A token to write that is refused is a case whose tokens are written: not refused.
        _fails(case, replace(case, value=["a"]), VALUE)


def test_finds_a_wrong_constraint() -> None:
    for fmt in ("pointer", "fragment"):
        for case in _first_and_last(_is(Broken, fmt)):
            assert isinstance(case.outcome, Broken)
            other = "max_length" if case.outcome.constraint == "min_length" else "min_length"
            _fails(case, replace(case, outcome=Broken(other)), READ)
            _fails(case, replace(case, outcome=Accepted([], "")), _also_fragment(case, FLIPPED))
    # A constraint that is refused for the options, in place of one that is read.
    for case in _first_and_last(_is(Accepted, options=True)):
        _fails(case, replace(case, outcome=Broken("max_length")), FLIPPED)


def _makes_a_parser(fmt: str, options: dict[str, int]) -> bool:
    try:
        (JsonPointerFragmentParser if fmt == "fragment" else JsonPointerParser)(**options)
    except ValueError:
        return False
    return True


def _after_options(case: Case, fmt: str) -> Checks:
    """What a change of the options fails: a read that is another answer than the case states."""
    match case.outcome:
        case Accepted():
            return _also_fragment(case, (TOKENS | {"valid"}) - {"written"})
        case Broken():
            # The planted options read the text, or refuse it for the other constraint.
            return (READ, FLIPPED)
        case _:
            return READ


def test_finds_a_wrong_option() -> None:
    # The options a case states are what the parser is made of: others make another answer. A
    # plant is taken where the library, asked as the case asks, answers otherwise than the case.
    options = [{"max_length": 0}, {"min_length": 8192}, {"max_length": 8192}, {"min_length": 1}, {}]
    for fmt in ("pointer", "fragment"):
        for kind in (Accepted, Broken, Refused):
            plants = []
            for case in _cases():
                if not (_is(kind, fmt, options=True)(case) and not case.capabilities & DECLARED):
                    continue
                for chosen in options:
                    planted = replace(case, options=chosen)
                    if chosen != case.options and _makes_a_parser(fmt, chosen) and judge(planted):
                        plants.append((case, planted))
                        break
            assert plants, (fmt, kind)
            for case, planted in [plants[0], plants[-1]]:
                _fails(case, planted, _after_options(case, fmt))


def test_finds_options_that_admit_something_and_a_parser_that_is_made_of_none() -> None:
    for fmt in ("pointer", "fragment"):
        for case in _first_and_last(_is(NoParser, fmt)):
            _fails(case, replace(case, options={"max_length": 12}), OPTIONS)
            _fails(case, replace(case, options={"min_length": 0}), OPTIONS)
    # Where an option is below 0, and where a minimum is above the default maximum.
    below = [case for case in _cases() if case.options.get("max_length", 0) < 0]
    assert below
    _fails(below[0], replace(below[0], options={"max_length": 0}), OPTIONS)


def _token_answer(case: Case) -> dict[str, Any]:
    assert isinstance(case.outcome, Accepted)
    stated: dict[str, Any] = case.outcome.value
    return stated


def test_finds_a_wrong_answer_about_a_token() -> None:
    token = _is(Accepted, "array-index")
    cases = _first_and_last(token)
    cases += _first_and_last(
        lambda c: token(c) and _token_answer(c)["array_index"] and "value" in _token_answer(c)
    )
    cases += _first_and_last(lambda c: token(c) and _token_answer(c)["after_last"])
    cases += _first_and_last(
        lambda c: token(c) and _token_answer(c)["array_index"] and "value" not in _token_answer(c)
    )
    assert isinstance(cases[0].outcome, Accepted)
    for case in cases:
        assert isinstance(case.outcome, Accepted)
        stated = case.outcome.value
        changes: list[dict[str, Any]] = [
            stated | {"array_index": not stated["array_index"]},
            stated | {"after_last": not stated["after_last"]},
        ]
        if "value" in stated:
            changes += [
                stated | {"value": stated["value"] + 1},
                {k: v for k, v in stated.items() if k != "value"},
            ]
        else:
            changes += [stated | {"value": 0}]
        for answer in changes:
            _fails(case, replace(case, outcome=Accepted(answer, None)), TOKEN)


def _prefixes(failures: list[str]) -> frozenset[str]:
    return frozenset(line.split(":")[0] for line in failures)


@pytest.mark.parametrize("fmt", ["pointer", "fragment"])
def test_finds_a_library_that_is_wrong_in_the_checks_that_no_planted_case_reaches(
    fmt: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A planted case fails the checks of the read, the range, the writer and the read again. What
    # the pointer answers of its parts is wrong in the library and not in a case, so it is asked of
    # a library that is wrong, through the function that runs the suite.
    cases = _first_and_last(lambda c: _is(Accepted, fmt)(c) and len(_accepted(c)) >= 1)
    assert cases[0].id != cases[1].id
    writer = "fragment" if fmt == "fragment" else "__str__"
    wrong: dict[str, tuple[Any, frozenset[str]]] = {
        "parent": (property(lambda self: self), frozenset({"parent"})),
        "child": (lambda self, token, /: self, frozenset({"parent"})),
        "tokens": (property(lambda self: ()), frozenset({"tokens", "parent"})),
        writer: (lambda self: "", frozenset({"written"})),
    }
    for case in cases:
        assert isinstance(case.outcome, Accepted)
        assert _judge_accepted(case, case.outcome) == []
        for name, (value, expected) in wrong.items():
            with monkeypatch.context() as patch:
                patch.setattr(JsonPointer, name, value)
                failed = _prefixes(_judge_accepted(case, case.outcome))
            if name == "tokens":
                assert "tokens" in failed <= expected, (case.id, failed)
            else:
                assert failed == expected, (case.id, name, failed)


def test_a_wrong_answer_in_a_copy_of_the_whole_suite_fails_each_file() -> None:
    suite = _suite()
    for name in FAMILIES:
        run = [c for c in suite[name].cases if not c.capabilities & DECLARED]
        if not run:
            # Every case of the file is of octets, which this port lacks.
            assert name == "octets.json"
            continue
        case = run[-1]
        wrong = _wrong(case)
        changed = {
            file: replace(family, cases=[wrong if c.id == case.id else c for c in family.cases])
            for file, family in suite.items()
        }
        assert list(run_suite(changed).failed) == [case.id], name


def _wrong(case: Case) -> Case:  # noqa: PLR0911 -- one for each outcome
    match case.outcome:
        case Refused(reason, index):
            if case.value:
                # A token to write that is refused: the verdict alone is held, so it is written.
                return replace(case, outcome=Written("/b"), value=["a"])
            return replace(case, outcome=Refused(reason, 0 if index is None else index + 1))
        case Broken(constraint):
            return replace(
                case, outcome=Broken("min_length" if constraint == "max_length" else "max_length")
            )
        case NoParser():
            return replace(case, options={})
        case Accepted(value, written):
            if case.format == "array-index":
                return replace(
                    case, outcome=Accepted(value | {"after_last": not value["after_last"]}, written)
                )
            return replace(case, outcome=Accepted([*value, "x"], written))
        case Written(text):
            return replace(case, outcome=Written(text + "a"))
    raise AssertionError("an outcome")
