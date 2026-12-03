# Generated from TypeSpec. Do not edit.

import subprocess
from dataclasses import dataclass, field
from enum import Flag, StrEnum
from pathlib import Path
from typing import Self

from sandbox import Sandbox
from sandbox.spec import Access

from .. import format_arguments, parse_arguments


class CpBackup(StrEnum):
    NONE = "none"
    OFF = "off"
    NUMBERED = "numbered"
    T = "t"
    EXISTING = "existing"
    NIL = "nil"
    SIMPLE = "simple"
    NEVER = "never"


class Attributes(Flag):
    """The attributes of a file that `cp` can preserve."""

    MODE = 1
    """Permissions, including any ACL and xattr permissions."""
    OWNERSHIP = 2
    """The user and group."""
    TIMESTAMPS = 4
    """The file timestamps."""
    LINKS = 8
    """Hard links."""
    CONTEXT = 16
    """The security context."""
    XATTR = 32
    """Extended attributes."""
    ALL = 63
    """All attributes."""
    DEFAULT = 7
    """Mode, ownership and timestamps. This is what `-p` preserves."""


class CpWhen(StrEnum):
    ALWAYS = "always"
    AUTO = "auto"
    NEVER = "never"


class CpUpdate(StrEnum):
    ALL = "all"
    NONE = "none"
    NONE_FAIL = "none-fail"
    OLDER = "older"


class CpField(StrEnum):
    ARCHIVE = "archive"
    """Same as `-dR --preserve=all`."""
    ATTRIBUTES_ONLY = "attributes_only"
    """Do not copy the file data, just the attributes."""
    BACKUP_CONTROL = "backup_control"
    """Make a backup of each existing destination file, using this version control method."""
    BACKUP = "backup"
    """Make a backup of each existing destination file."""
    COPY_CONTENTS = "copy_contents"
    """Copy contents of special files when recursive."""
    NO_DEREFERENCE_PRESERVE_LINKS = "no_dereference_preserve_links"
    """Same as `--no-dereference --preserve=links`."""
    DEBUG = "debug"
    """Explain how a file is copied. Implies `-v`."""
    FORCE = "force"
    """If an existing destination file cannot be opened, remove it and try again. Ignored when `-n` is also used."""
    INTERACTIVE = "interactive"
    """Prompt before overwrite. Overrides a previous `-n`."""
    DEREFERENCE_COMMAND_LINE = "dereference_command_line"
    """Follow command-line symbolic links in the sources."""
    DEREFERENCE = "dereference"
    """Always follow symbolic links in the sources, or never follow them when turned off."""
    KEEP_DIRECTORY_SYMLINK = "keep_directory_symlink"
    """Follow existing symbolic links to directories."""
    LINK = "link"
    """Hard link files instead of copying."""
    NO_CLOBBER = "no_clobber"
    """Silently skip existing files."""
    PRESERVE = "preserve"
    """Preserve the attributes in this comma-separated list. `-p` is the same as `--preserve=mode,ownership,timestamps`."""
    NO_PRESERVE = "no_preserve"
    """Do not preserve the attributes in this comma-separated list."""
    PARENTS = "parents"
    """Use the full source file name under the destination directory."""
    RECURSIVE = "recursive"
    """Copy directories recursively."""
    REFLINK = "reflink"
    """Control clone/copy-on-write copies."""
    REMOVE_DESTINATION = "remove_destination"
    """Remove each existing destination file before attempting to open it."""
    SPARSE = "sparse"
    """Control creation of sparse files."""
    STRIP_TRAILING_SLASHES = "strip_trailing_slashes"
    """Remove any trailing slashes from each source."""
    SYMBOLIC_LINK = "symbolic_link"
    """Make symbolic links instead of copying."""
    SUFFIX = "suffix"
    """Override the usual backup suffix."""
    TARGET_DIRECTORY = "target_directory"
    """Copy all sources into this directory."""
    NO_TARGET_DIRECTORY = "no_target_directory"
    """Treat the destination as a normal file."""
    UPDATE_MODE = "update_mode"
    """Control which existing files are updated."""
    UPDATE = "update"
    """Equivalent to `--update=older`."""
    VERBOSE = "verbose"
    """Explain what is being done."""
    ONE_FILE_SYSTEM = "one_file_system"
    """Stay on this file system."""
    CONTEXT = "context"
    """Set the SELinux security context of the destination file to the default type."""
    SECURITY_CONTEXT = "security_context"
    """Set the SELinux or SMACK security context of the destination file to this value."""
    HELP = "help"
    """Display help and exit."""
    VERSION = "version"
    """Output version information and exit."""
    SOURCES = "sources"
    """The files to copy."""
    DEST = "dest"
    """The file to copy one source to, or the directory to copy the sources into. Absent when `-t` is given."""


@dataclass(kw_only=True)
class Cp:
    """Copy files and directories, as GNU coreutils `cp` does."""

    archive: bool = field(
        default=False, metadata={"long_names": ["--archive"], "short_names": ["-a"]}
    )
    """Same as `-dR --preserve=all`."""
    attributes_only: bool = field(
        default=False, metadata={"long_names": ["--attributes-only"]}
    )
    """Do not copy the file data, just the attributes."""
    backup_control: CpBackup | None = field(
        default=None, metadata={"long_names": ["--backup"]}
    )
    """Make a backup of each existing destination file, using this version control method."""
    backup: bool = field(default=False, metadata={"short_names": ["-b"]})
    """Make a backup of each existing destination file."""
    copy_contents: bool = field(
        default=False, metadata={"long_names": ["--copy-contents"]}
    )
    """Copy contents of special files when recursive."""
    no_dereference_preserve_links: bool = field(
        default=False, metadata={"short_names": ["-d"]}
    )
    """Same as `--no-dereference --preserve=links`."""
    debug: bool = field(default=False, metadata={"long_names": ["--debug"]})
    """Explain how a file is copied. Implies `-v`."""
    force: bool = field(
        default=False, metadata={"long_names": ["--force"], "short_names": ["-f"]}
    )
    """If an existing destination file cannot be opened, remove it and try again. Ignored when `-n` is also used."""
    interactive: bool = field(
        default=False, metadata={"long_names": ["--interactive"], "short_names": ["-i"]}
    )
    """Prompt before overwrite. Overrides a previous `-n`."""
    dereference_command_line: bool = field(
        default=False, metadata={"short_names": ["-H"]}
    )
    """Follow command-line symbolic links in the sources."""
    dereference: bool | None = field(
        default=None,
        metadata={
            "long_names": ["--dereference"],
            "short_names": ["-L"],
            "off_names": ["-P", "--no-dereference"],
        },
    )
    """Always follow symbolic links in the sources, or never follow them when turned off."""
    keep_directory_symlink: bool = field(
        default=False, metadata={"long_names": ["--keep-directory-symlink"]}
    )
    """Follow existing symbolic links to directories."""
    link: bool = field(
        default=False, metadata={"long_names": ["--link"], "short_names": ["-l"]}
    )
    """Hard link files instead of copying."""
    no_clobber: bool = field(
        default=False, metadata={"long_names": ["--no-clobber"], "short_names": ["-n"]}
    )
    """Silently skip existing files."""
    preserve: Attributes | None = field(
        default=None,
        metadata={
            "long_names": ["--preserve"],
            "shorthands": {"-p": Attributes.DEFAULT},
        },
    )
    """Preserve the attributes in this comma-separated list. `-p` is the same as `--preserve=mode,ownership,timestamps`."""
    no_preserve: Attributes | None = field(
        default=None, metadata={"long_names": ["--no-preserve"]}
    )
    """Do not preserve the attributes in this comma-separated list."""
    parents: bool = field(default=False, metadata={"long_names": ["--parents"]})
    """Use the full source file name under the destination directory."""
    recursive: bool = field(
        default=False,
        metadata={"long_names": ["--recursive"], "short_names": ["-R", "-r"]},
    )
    """Copy directories recursively."""
    reflink: CpWhen | None = field(default=None, metadata={"long_names": ["--reflink"]})
    """Control clone/copy-on-write copies."""
    remove_destination: bool = field(
        default=False, metadata={"long_names": ["--remove-destination"]}
    )
    """Remove each existing destination file before attempting to open it."""
    sparse: CpWhen | None = field(default=None, metadata={"long_names": ["--sparse"]})
    """Control creation of sparse files."""
    strip_trailing_slashes: bool = field(
        default=False, metadata={"long_names": ["--strip-trailing-slashes"]}
    )
    """Remove any trailing slashes from each source."""
    symbolic_link: bool = field(
        default=False,
        metadata={"long_names": ["--symbolic-link"], "short_names": ["-s"]},
    )
    """Make symbolic links instead of copying."""
    suffix: str | None = field(
        default=None, metadata={"long_names": ["--suffix"], "short_names": ["-S"]}
    )
    """Override the usual backup suffix."""
    target_directory: Path | None = field(
        default=None,
        metadata={"long_names": ["--target-directory"], "short_names": ["-t"]},
    )
    """Copy all sources into this directory."""
    no_target_directory: bool = field(
        default=False,
        metadata={"long_names": ["--no-target-directory"], "short_names": ["-T"]},
    )
    """Treat the destination as a normal file."""
    update_mode: CpUpdate | None = field(
        default=None, metadata={"long_names": ["--update"]}
    )
    """Control which existing files are updated."""
    update: bool = field(default=False, metadata={"short_names": ["-u"]})
    """Equivalent to `--update=older`."""
    verbose: bool = field(
        default=False, metadata={"long_names": ["--verbose"], "short_names": ["-v"]}
    )
    """Explain what is being done."""
    one_file_system: bool = field(
        default=False,
        metadata={"long_names": ["--one-file-system"], "short_names": ["-x"]},
    )
    """Stay on this file system."""
    context: bool = field(default=False, metadata={"short_names": ["-Z"]})
    """Set the SELinux security context of the destination file to the default type."""
    security_context: str | None = field(
        default=None, metadata={"long_names": ["--context"]}
    )
    """Set the SELinux or SMACK security context of the destination file to this value."""
    help: bool = field(default=False, metadata={"long_names": ["--help"]})
    """Display help and exit."""
    version: bool = field(default=False, metadata={"long_names": ["--version"]})
    """Output version information and exit."""
    sources: list[Path] = field(metadata={"min_items": 1})
    """The files to copy."""
    dest: Path | None = field(default=None, metadata={"unless": ["target_directory"]})
    """The file to copy one source to, or the directory to copy the sources into. Absent when `-t` is given."""

    @staticmethod
    def access() -> dict[CpField, Access]:
        return {
            CpField.TARGET_DIRECTORY: Access.WRITE,
            CpField.SOURCES: Access.READ,
            CpField.DEST: Access.WRITE,
        }

    @classmethod
    def parse(cls, arguments: list[str]) -> Self:
        """Parse the words of one command line, not including the command name."""
        return cls(**parse_arguments(cls, "cp", arguments))

    def check(self: Self, sandbox: Sandbox) -> None:
        """Check the paths of this command against the sandbox."""
        if self.target_directory is not None:
            sandbox.check(self.target_directory, Access.WRITE)
        for path in self.sources:
            sandbox.check(path, Access.READ)
        if self.dest is not None:
            sandbox.check(self.dest, Access.WRITE)

    def start(
        self: Self,
        sandbox: Sandbox,
        executable: Path,
        environment: dict[str, str],
        stdin: int,
        stdout: int,
        stderr: int,
    ) -> subprocess.Popen[bytes]:
        """Start this command in the root of the sandbox, without checking it."""
        return subprocess.Popen(
            ["cp", *format_arguments(self)],
            executable=executable,
            cwd=sandbox.root,
            env=environment,
            stdin=stdin,
            stdout=stdout,
            stderr=stderr,
        )
