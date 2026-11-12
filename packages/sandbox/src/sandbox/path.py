from pathlib import Path

__all__: list[str] = ["normalize_path", "to_relative_path"]


def normalize_path(path: Path) -> Path:
    """
    Collapse the ``..`` components of *path* without changing the file it
    names.

    A ``..`` component cancels the component before it only if that component
    is not a symbolic link. A ``..`` that follows a symbolic link, or another
    ``..`` that was kept, is kept in place, because the directory it names
    depends on where the link leads. A ``..`` directly under the root of an
    absolute *path* is dropped. A component that does not exist is treated as
    not being a symbolic link.

    The filesystem is consulted for each ``..``, and a relative *path* is
    looked up against the current working directory. The result may still
    contain ``..`` components, and is only accurate for as long as the
    components of *path* do not change.

    :param path: The path to normalize.
    :type path: ~pathlib.Path
    :returns: A path naming the same file as *path*.
    :rtype: ~pathlib.Path
    """

    parts: list[str] = []

    for part in path.parts:
        if part != ".." or not parts or parts[-1] == "..":
            parts.append(part)
        elif parts[-1] == path.anchor:
            continue
        elif Path(*parts).is_symlink():
            parts.append(part)
        else:
            parts.pop()

    return Path(*parts)


def to_relative_path(path: Path, root: Path = Path("/")) -> Path:
    """
    Make *path* relative to *root*.

    The paths are compared lexically, without consulting the filesystem, so
    ``.`` and ``..`` components are not collapsed and symlinks are not followed.

    :param path: The path to make relative.
    :type path: ~pathlib.Path
    :param root: The directory that *path* is made relative to.
    :type root: ~pathlib.Path
    :returns: The path that leads from *root* to *path*.
    :rtype: ~pathlib.Path
    :raises ValueError: If *path* does not lie under *root*.
    """

    return path.relative_to(root)
