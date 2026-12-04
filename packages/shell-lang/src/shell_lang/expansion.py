from glob import escape
from pathlib import Path

from sandbox import Access, Glob

from shell_lang.ast import DoubleQuoted, Escaped, Literal, SingleQuoted, Variable, Word
from shell_lang.errors import DeadlineExceeded, UnsetVariable
from shell_lang.runtime import Runtime

__all__: list[str] = ["expand"]

GLOB_CHARACTERS: frozenset[str] = frozenset("*?[")
STATUS: str = "?"


def value_of(runtime: Runtime, variable: Variable) -> str:
    if variable.name == STATUS:
        return str(runtime.status)

    if variable.name not in runtime.variables:
        raise UnsetVariable(name=variable.name)

    return runtime.variables[variable.name]


def relative(runtime: Runtime, path: Path) -> str:
    if path.is_relative_to(runtime.sandbox.root):
        return str(path.relative_to(runtime.sandbox.root))
    else:
        return str(path)


def expand(runtime: Runtime, word: Word, glob: bool, deadline: float) -> list[str]:
    """
    Expand *word* to the strings it stands for.

    Quoting is removed and each variable is replaced by its value, which is
    never split. If *glob* is true and unquoted text of *word* holds ``*``,
    ``?`` or ``[``, the word is matched as a glob against the root of the
    sandbox of *runtime*, and stands for the regular files it matches that the
    sandbox grants read access to, sorted, relative to the root where they are
    under it. A glob that matches none of them stands for itself.

    :param runtime: The runtime whose variables and sandbox are used.
    :type runtime: ~shell_lang.runtime.Runtime
    :param word: The word to expand.
    :type word: ~shell_lang.ast.Word
    :param glob: Whether to match the word as a glob.
    :type glob: bool
    :param deadline: The :func:`time.monotonic` time by which a glob must be matched.
    :type deadline: float
    :returns: The strings, one unless the word matched files.
    :rtype: list[str]
    :raises UnsetVariable: If the word refers to a variable that is not set.
    :raises DeadlineExceeded: If *deadline* passes before a glob is matched.
    """

    texts: list[str] = []
    patterns: list[str] = []
    globbed: bool = False

    for part in word.parts:
        match part:
            case Literal(text=text):
                texts.append(text)
                patterns.append(text)
                globbed: bool = globbed or any(
                    character in GLOB_CHARACTERS for character in text
                )
            case Escaped(text=text) | SingleQuoted(text=text):
                texts.append(text)
                patterns.append(escape(text))
            case Variable():
                texts.append(value_of(runtime, part))
                patterns.append(escape(texts[-1]))
            case DoubleQuoted(parts=parts):
                for inner in parts:
                    match inner:
                        case Literal(text=text) | Escaped(text=text):
                            texts.append(text)
                        case Variable():
                            texts.append(value_of(runtime, inner))
                    patterns.append(escape(texts[-1]))

    if not (glob and globbed):
        return ["".join(texts)]

    try:
        allowed: list[Path] = runtime.sandbox.expand(
            Glob("".join(patterns)), Access.READ, deadline
        ).allowed
    except TimeoutError:
        raise DeadlineExceeded()

    matches: list[str] = sorted(relative(runtime, path) for path in allowed)

    return matches if len(matches) > 0 else ["".join(texts)]
