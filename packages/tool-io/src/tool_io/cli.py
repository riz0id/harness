from collections.abc import Callable, Sequence
from dataclasses import dataclass, fields, is_dataclass
from typing import Literal

__all__: list[str] = [
    "Atom",
    "Flag",
    "Form",
    "Grammar",
    "Occurrence",
    "Operator",
    "Prefix",
    "Scan",
    "Slot",
    "UsageError",
    "attached",
    "has_node",
    "integer",
    "operands_until_expression",
    "parse_expression",
    "scan",
    "select_form",
]


class UsageError(Exception):
    """A command line that the declared grammar does not accept."""


type Takes = Literal["none", "required", "optional", "adjacent"]


@dataclass(kw_only=True)
class Flag:
    """An option, matched by its exact spellings."""

    name: str
    spellings: tuple[str, ...]
    takes: Takes = "none"
    negations: tuple[str, ...] = ()
    deprecation: str | None = None


@dataclass(kw_only=True)
class Occurrence:
    """One use of an option on the command line."""

    name: str
    spelling: str
    value: str
    has_value: bool
    negated: bool


@dataclass(kw_only=True)
class Scan:
    """The options and operands found on a command line."""

    occurrences: list[Occurrence]
    operands: list[str]
    notes: list[str]
    index: int


@dataclass(kw_only=True)
class Slot:
    """A run of operands of at least `minimum` and at most `maximum` words."""

    minimum: int
    maximum: int | None


@dataclass(kw_only=True)
class Form[T]:
    """One form of a command: its operand slots and how its value is built."""

    name: str
    slots: tuple[Slot, ...]
    build: Callable[[list[list[str]]], T]
    requires: Callable[[object], bool] | None = None


@dataclass(kw_only=True)
class Atom[T]:
    """An expression word that takes a fixed number of values, or values up to a closing word."""

    words: tuple[str, ...]
    arity: int
    build: Callable[[list[str], int], T]
    closers: tuple[tuple[str, ...], ...] = ()


@dataclass(kw_only=True)
class Operator[T]:
    """A binary expression operator."""

    words: tuple[str, ...]
    precedence: int
    implied: bool
    build: Callable[[T, T, bool], T]


@dataclass(kw_only=True)
class Prefix[T]:
    """A unary expression operator written before its operand."""

    words: tuple[str, ...]
    build: Callable[[T], T]


@dataclass(kw_only=True)
class Grammar[T]:
    """The words of an expression: atoms, operators, prefixes and grouping."""

    atoms: tuple[Atom[T], ...]
    operators: tuple[Operator[T], ...]
    prefixes: tuple[Prefix[T], ...]
    group_open: str
    group_close: str
    group: Callable[[T], T]


def attached(spelling: str, text: str) -> str:
    if spelling.startswith("--"):
        return f"{spelling}={text}"
    return f"{spelling}{text}"


def integer(text: str, minimum: int | None, maximum: int | None, name: str) -> int:
    try:
        value: int = int(text)
    except ValueError:
        raise UsageError(f"{name} is not an integer: {text}") from None
    if minimum is not None and value < minimum:
        raise UsageError(f"{name} must be at least {minimum}: {text}")
    if maximum is not None and value > maximum:
        raise UsageError(f"{name} must be at most {maximum}: {text}")
    return value


def scan(argv: Sequence[str], flags: Sequence[Flag], *, leading: bool) -> Scan:
    table: dict[str, tuple[Flag, bool]] = {}
    for flag in flags:
        for spelling in flag.spellings:
            table[spelling] = (flag, False)
        for negation in flag.negations:
            table[negation] = (flag, True)
    occurrences: list[Occurrence] = []
    operands: list[str] = []
    notes: list[str] = []
    position: int = 0
    while position < len(argv):
        found: tuple[list[Occurrence], int] | None = read_option(argv, position, table, leading, notes)
        if found is None:
            if leading:
                break
            word: str = argv[position]
            if word.startswith("-") and word != "-":
                raise UsageError(f"unknown option: {word}")
            operands.append(word)
            position += 1
            continue
        occurrences.extend(found[0])
        position = found[1]
    return Scan(occurrences=occurrences, operands=operands, notes=notes, index=position)


def read_option(
    argv: Sequence[str],
    position: int,
    table: dict[str, tuple[Flag, bool]],
    leading: bool,
    notes: list[str],
) -> tuple[list[Occurrence], int] | None:
    word: str = argv[position]
    entry: tuple[Flag, bool] | None = table.get(word)
    if entry is not None:
        return read_spelled(argv, position, word, entry, notes)
    if word.startswith("--") and "=" in word:
        spelling: str = word.partition("=")[0]
        value: str = word.partition("=")[2]
        pair: tuple[Flag, bool] | None = table.get(spelling)
        if pair is None:
            return None
        if pair[0].takes not in ("required", "optional"):
            raise UsageError(f"option {spelling} takes no value")
        return [occurrence_of(pair[0], spelling, value, True, False, notes)], position + 1
    if word.startswith("-") and not word.startswith("--"):
        for spelling, pair in table.items():
            if pair[0].takes == "adjacent" and word.startswith(spelling) and len(word) > len(spelling):
                return [occurrence_of(pair[0], spelling, word[len(spelling) :], True, False, notes)], position + 1
        if not leading and len(word) > 2:
            return read_cluster(argv, position, table, notes)
    return None


def read_spelled(
    argv: Sequence[str],
    position: int,
    word: str,
    entry: tuple[Flag, bool],
    notes: list[str],
) -> tuple[list[Occurrence], int]:
    flag: Flag = entry[0]
    negated: bool = entry[1]
    if flag.takes == "none":
        return [occurrence_of(flag, word, "", False, negated, notes)], position + 1
    if flag.takes == "optional":
        return [occurrence_of(flag, word, "", False, False, notes)], position + 1
    if flag.takes == "required" and position + 1 < len(argv):
        return [occurrence_of(flag, word, argv[position + 1], True, False, notes)], position + 2
    raise UsageError(f"option {word} requires a value")


def read_cluster(
    argv: Sequence[str],
    position: int,
    table: dict[str, tuple[Flag, bool]],
    notes: list[str],
) -> tuple[list[Occurrence], int]:
    word: str = argv[position]
    occurrences: list[Occurrence] = []
    for offset, letter in enumerate(word[1:], start=1):
        spelling: str = f"-{letter}"
        pair: tuple[Flag, bool] | None = table.get(spelling)
        if pair is None:
            raise UsageError(f"unknown option: {spelling} in {word}")
        flag: Flag = pair[0]
        rest: str = word[offset + 1 :]
        if flag.takes == "none":
            occurrences.append(occurrence_of(flag, spelling, "", False, False, notes))
            continue
        if rest:
            occurrences.append(occurrence_of(flag, spelling, rest, True, False, notes))
            return occurrences, position + 1
        if flag.takes == "required" and position + 1 < len(argv):
            occurrences.append(occurrence_of(flag, spelling, argv[position + 1], True, False, notes))
            return occurrences, position + 2
        if flag.takes == "optional":
            occurrences.append(occurrence_of(flag, spelling, "", False, False, notes))
            return occurrences, position + 1
        raise UsageError(f"option {spelling} requires a value")
    return occurrences, position + 1


def occurrence_of(
    flag: Flag,
    spelling: str,
    value: str,
    has_value: bool,
    negated: bool,
    notes: list[str],
) -> Occurrence:
    if flag.deprecation is not None:
        notes.append(f"{spelling} is deprecated: {flag.deprecation}")
    return Occurrence(name=flag.name, spelling=spelling, value=value, has_value=has_value, negated=negated)


def select_form[T](forms: Sequence[Form[T]], operands: list[str], options: object) -> T:
    satisfied: list[Form[T]] = [form for form in forms if form.requires is not None and form.requires(options)]
    unconditional: list[Form[T]] = [form for form in forms if form.requires is None]
    for form in [*satisfied, *unconditional]:
        slots: list[list[str]] | None = fit(form.slots, operands)
        if slots is not None:
            return form.build(slots)
    raise UsageError("the operands match no form of this command")


def fit(slots: Sequence[Slot], operands: list[str]) -> list[list[str]] | None:
    result: list[list[str]] = []
    position: int = 0
    for index, slot in enumerate(slots):
        reserved: int = sum(later.minimum for later in slots[index + 1 :])
        available: int = len(operands) - position - reserved
        limit: int = available if slot.maximum is None else min(slot.maximum, available)
        if limit < slot.minimum:
            return None
        result.append(operands[position : position + limit])
        position += limit
    return result if position == len(operands) else None


def operands_until_expression(argv: Sequence[str], start: int) -> tuple[list[str], int]:
    end: int = start
    while end < len(argv) and not is_expression_word(argv[end]):
        end += 1
    return list(argv[start:end]), end


def is_expression_word(word: str) -> bool:
    return word.startswith("-") or word in ("(", "!", ",")


def parse_expression[T](argv: Sequence[str], start: int, grammar: Grammar[T]) -> T:
    parsed: tuple[T, int] = climb(argv, start, grammar, 0)
    if parsed[1] != len(argv):
        raise UsageError(f"unexpected expression word: {argv[parsed[1]]}")
    return parsed[0]


def climb[T](argv: Sequence[str], start: int, grammar: Grammar[T], minimum: int) -> tuple[T, int]:
    left: tuple[T, int] = primary(argv, start, grammar)
    node: T = left[0]
    cursor: int = left[1]
    while cursor < len(argv):
        operator: Operator[T] | None = binary(argv[cursor], grammar)
        explicit: bool = operator is not None
        if operator is None:
            operator = implied_operator(grammar)
            if operator is None or not starts_operand(argv[cursor], grammar):
                break
        if operator.precedence < minimum:
            break
        if explicit:
            cursor += 1
        right: tuple[T, int] = climb(argv, cursor, grammar, operator.precedence + 1)
        node = operator.build(node, right[0], explicit)
        cursor = right[1]
    return node, cursor


def primary[T](argv: Sequence[str], position: int, grammar: Grammar[T]) -> tuple[T, int]:
    if position >= len(argv):
        raise UsageError("the expression ends unexpectedly")
    word: str = argv[position]
    if word == grammar.group_open:
        inner: tuple[T, int] = climb(argv, position + 1, grammar, 0)
        if inner[1] >= len(argv) or argv[inner[1]] != grammar.group_close:
            raise UsageError(f"missing {grammar.group_close}")
        return grammar.group(inner[0]), inner[1] + 1
    for prefix in grammar.prefixes:
        if word in prefix.words:
            operand: tuple[T, int] = primary(argv, position + 1, grammar)
            return prefix.build(operand[0]), operand[1]
    for atom in grammar.atoms:
        if word in atom.words:
            return atom_value(argv, position, atom)
    raise UsageError(f"unknown expression word: {word}")


def atom_value[T](argv: Sequence[str], position: int, atom: Atom[T]) -> tuple[T, int]:
    if atom.closers:
        closed: tuple[list[str], int, int] = take_closer(argv, position + 1, atom.closers)
        return atom.build(closed[0], closed[1]), closed[2]
    end: int = position + 1 + atom.arity
    if end > len(argv):
        raise UsageError(f"{argv[position]} needs {atom.arity} value(s)")
    return atom.build(list(argv[position + 1 : end]), 0), end


def take_closer(argv: Sequence[str], start: int, closers: tuple[tuple[str, ...], ...]) -> tuple[list[str], int, int]:
    cursor: int = start
    while cursor < len(argv):
        for index, closer in enumerate(closers):
            if tuple(argv[cursor : cursor + len(closer)]) == closer:
                return list(argv[start:cursor]), index, cursor + len(closer)
        cursor += 1
    raise UsageError("a list argument has no closing word")


def has_node(root: object, kind: type) -> bool:
    if isinstance(root, kind):
        return True
    if is_dataclass(root) and not isinstance(root, type):
        return any(has_node(getattr(root, item.name), kind) for item in fields(root))
    if isinstance(root, (list, tuple)):
        return any(has_node(item, kind) for item in root)
    return False


def binary[T](word: str, grammar: Grammar[T]) -> Operator[T] | None:
    for operator in grammar.operators:
        if word in operator.words:
            return operator
    return None


def implied_operator[T](grammar: Grammar[T]) -> Operator[T] | None:
    for operator in grammar.operators:
        if operator.implied:
            return operator
    return None


def starts_operand[T](word: str, grammar: Grammar[T]) -> bool:
    if word == grammar.group_open:
        return True
    if any(word in prefix.words for prefix in grammar.prefixes):
        return True
    return any(word in atom.words for atom in grammar.atoms)
