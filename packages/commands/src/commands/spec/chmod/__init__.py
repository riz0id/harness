# Generated from TypeSpec. Do not edit.

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Self

from sandbox.spec import Access

from .. import parse_arguments


class ChmodField(StrEnum):
    CHANGES = "changes"
    """Like verbose, but report only when a change is made."""
    SILENT = "silent"
    """Suppress most error messages."""
    VERBOSE = "verbose"
    """Output a diagnostic for every file processed."""
    DEREFERENCE = "dereference"
    """Affect the referent of each symbolic link, rather than the symbolic link itself."""
    NO_DEREFERENCE = "no_dereference"
    """Affect each symbolic link, rather than the referent."""
    NO_PRESERVE_ROOT = "no_preserve_root"
    """Do not treat `/` specially."""
    PRESERVE_ROOT = "preserve_root"
    """Fail to operate recursively on `/`."""
    REFERENCE = "reference"
    """Use the mode of this file instead of a mode word."""
    RECURSIVE = "recursive"
    """Change files and directories recursively."""
    FOLLOW_COMMAND_LINE_SYMLINKS = "follow_command_line_symlinks"
    """If a command line argument is a symbolic link to a directory, traverse it."""
    FOLLOW_SYMLINKS = "follow_symlinks"
    """Traverse every symbolic link to a directory encountered."""
    NO_FOLLOW_SYMLINKS = "no_follow_symlinks"
    """Do not traverse any symbolic links."""
    HELP = "help"
    """Display help and exit."""
    VERSION = "version"
    """Output version information and exit."""
    MODE = "mode"
    """The mode to set, as comma-separated symbolic modes or an octal number. Absent when `--reference` is given."""
    FILES = "files"
    """The files to change the mode of."""


@dataclass(kw_only=True)
class Chmod:
    """Change the mode of files, as GNU coreutils `chmod` does."""

    changes: bool = field(
        default=False, metadata={"long_names": ["--changes"], "short_names": ["-c"]}
    )
    """Like verbose, but report only when a change is made."""
    silent: bool = field(
        default=False,
        metadata={"long_names": ["--silent", "--quiet"], "short_names": ["-f"]},
    )
    """Suppress most error messages."""
    verbose: bool = field(
        default=False, metadata={"long_names": ["--verbose"], "short_names": ["-v"]}
    )
    """Output a diagnostic for every file processed."""
    dereference: bool = field(default=False, metadata={"long_names": ["--dereference"]})
    """Affect the referent of each symbolic link, rather than the symbolic link itself."""
    no_dereference: bool = field(
        default=False,
        metadata={"long_names": ["--no-dereference"], "short_names": ["-h"]},
    )
    """Affect each symbolic link, rather than the referent."""
    no_preserve_root: bool = field(
        default=False, metadata={"long_names": ["--no-preserve-root"]}
    )
    """Do not treat `/` specially."""
    preserve_root: bool = field(
        default=False, metadata={"long_names": ["--preserve-root"]}
    )
    """Fail to operate recursively on `/`."""
    reference: Path | None = field(
        default=None, metadata={"long_names": ["--reference"]}
    )
    """Use the mode of this file instead of a mode word."""
    recursive: bool = field(
        default=False, metadata={"long_names": ["--recursive"], "short_names": ["-R"]}
    )
    """Change files and directories recursively."""
    follow_command_line_symlinks: bool = field(
        default=False, metadata={"short_names": ["-H"]}
    )
    """If a command line argument is a symbolic link to a directory, traverse it."""
    follow_symlinks: bool = field(default=False, metadata={"short_names": ["-L"]})
    """Traverse every symbolic link to a directory encountered."""
    no_follow_symlinks: bool = field(default=False, metadata={"short_names": ["-P"]})
    """Do not traverse any symbolic links."""
    help: bool = field(default=False, metadata={"long_names": ["--help"]})
    """Display help and exit."""
    version: bool = field(default=False, metadata={"long_names": ["--version"]})
    """Output version information and exit."""
    mode: str | None = field(default=None, metadata={"unless": ["reference"]})
    """The mode to set, as comma-separated symbolic modes or an octal number. Absent when `--reference` is given."""
    files: list[Path] = field(metadata={"min_items": 1})
    """The files to change the mode of."""

    @staticmethod
    def access() -> dict[ChmodField, Access]:
        return {
            ChmodField.REFERENCE: Access.READ,
            ChmodField.FILES: Access.WRITE,
        }

    @classmethod
    def parse(cls, arguments: list[str]) -> Self:
        """Parse the words of one command line, not including the command name."""
        return cls(**parse_arguments(cls, "chmod", arguments))
