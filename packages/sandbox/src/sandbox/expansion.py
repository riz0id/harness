from dataclasses import dataclass
from pathlib import Path

__all__: list[str] = ["Expansion"]


@dataclass
class Expansion:
    """
    The regular files a glob matched under the root of a sandbox, split by
    whether the sandbox grants the rights that were required for them.

    :ivar allowed: The absolute paths that the matched files the sandbox
        grants the rights for lead to, resolved through their symlinks.
    :vartype allowed: list[~pathlib.Path]
    :ivar denied: The paths of the matched files that lead to a path the
        sandbox does not grant the rights for, as the glob matched them. Files in
        directories that the walk did not enter are not listed.
    :vartype denied: list[~pathlib.Path]
    """

    allowed: list[Path]
    denied: list[Path]
