"""Read and atomically replace a project file without following a symbolic link.

The hooks run outside the agent sandbox, and the agent can plant a link inside
the project. A plain ``open`` or ``shutil.copy2`` then lets the agent choose
which file is written, or whose content is copied to a place it can read.

Every component below ``root`` is opened relative to the descriptor of its
parent with ``O_NOFOLLOW``, so a link swapped in during the call is refused and
never followed. ``root`` itself is trusted and may be a link.

A platform without ``dir_fd`` support or ``O_NOFOLLOW`` (Windows) is refused:
nothing is read or written there.

invoked_by: hooks/state_mirror.py, hooks/telemetry.py.
"""

from __future__ import annotations

import errno
import os
import secrets
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path, PurePath

SUPPORTED = (
    hasattr(os, "O_NOFOLLOW")
    and hasattr(os, "O_DIRECTORY")
    and {os.open, os.mkdir, os.stat, os.rename, os.unlink} <= os.supports_dir_fd
)
NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
# O_NONBLOCK keeps the open of a FIFO from waiting for its other end.
NONBLOCK = getattr(os, "O_NONBLOCK", 0)
DIRECTORY = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | NOFOLLOW | NONBLOCK


class Refused(OSError):
    """The path is not one this module reads or writes; nothing was touched."""


def _open_entry(name: str, flags: int, dir_fd: int, shown: PurePath) -> int:
    """Opens one component relative to its parent, refusing a symbolic link.

    Raises:
        Refused: The component is a link, or a directory was expected and it
            is not one.
        OSError: Any other failure of the open.
    """
    try:
        return os.open(name, flags, 0o644, dir_fd=dir_fd)
    except OSError as exc:
        if exc.errno not in (errno.ELOOP, errno.ENOTDIR):
            raise
        raise Refused(f"{shown}: '{name}' is a symbolic link or not a directory") from exc


def _open_child(name: str, dir_fd: int, shown: PurePath, create: bool) -> int:
    """Opens one directory component, creating it first when asked."""
    if create:
        try:
            os.mkdir(name, dir_fd=dir_fd)
        except FileExistsError:
            pass  # what exists is judged by the open below
    return _open_entry(name, DIRECTORY, dir_fd, shown)


@contextmanager
def _parent(relative: PurePath, root: str | Path, create: bool) -> Iterator[int]:
    """Yields a descriptor of the directory that holds `relative`.

    Args:
        relative: Path below `root`, without `..`.
        root: Trusted directory the walk starts from.
        create: Whether missing directories are created.

    Raises:
        Refused: The platform or the path is not supported, or a component is
            a symbolic link or not a directory.
        FileNotFoundError: A directory is missing and `create` is False.
    """
    if not SUPPORTED:
        raise Refused(f"{relative}: this platform cannot open paths without following links")
    if relative.is_absolute() or not relative.parts or ".." in relative.parts:
        raise Refused(f"{relative}: not a path below the project root")
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for name in relative.parts[:-1]:
            child = _open_child(name, fd, relative, create)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def read_bytes(path: str | Path, root: str | Path = ".") -> bytes | None:
    """Returns the content of a regular file below `root`.

    Args:
        path: Path below `root`.
        root: Trusted directory the walk starts from.

    Returns:
        The content, or None when the file or a directory of it is absent.

    Raises:
        Refused: A component is a symbolic link, or the file is not a regular
            file with a single name (a hard link can name any file).
        OSError: The file cannot be read.
    """
    relative = PurePath(path)
    try:
        with _parent(relative, root, create=False) as dir_fd:
            fd = _open_entry(relative.name, os.O_RDONLY | NOFOLLOW | NONBLOCK, dir_fd, relative)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink > 1:
            raise Refused(f"{relative}: not a regular file with a single name")
        return handle.read()


def _refuse_special_target(name: str, dir_fd: int, shown: PurePath) -> None:
    """Refuses a destination that exists and is not a regular file."""
    try:
        info = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
    except FileNotFoundError:
        return
    if not stat.S_ISREG(info.st_mode):
        raise Refused(f"{shown}: the destination is not a regular file")


def _fill(fd: int, data: bytes) -> None:
    """Writes `data` to the descriptor and closes it."""
    with os.fdopen(fd, "wb") as handle:
        handle.write(data)


def replace_bytes(path: str | Path, data: bytes, root: str | Path = ".") -> None:
    """Atomically gives a file below `root` the content `data`.

    A temporary file is created exclusively next to the destination and renamed
    over it, so the file that had the name is never opened: another hard link
    to it keeps the old content. Missing directories are created.

    Args:
        path: Path below `root`.
        data: The whole new content.
        root: Trusted directory the walk starts from.

    Raises:
        Refused: A component is a symbolic link, or the destination exists and
            is not a regular file.
        OSError: The file cannot be written.
    """
    relative = PurePath(path)
    with _parent(relative, root, create=True) as dir_fd:
        _refuse_special_target(relative.name, dir_fd, relative)
        temporary = f".{relative.name}.{secrets.token_hex(8)}.tmp"
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW
        fd = _open_entry(temporary, flags, dir_fd, relative)
        try:
            _fill(fd, data)
            os.replace(temporary, relative.name, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
        except BaseException:
            os.unlink(temporary, dir_fd=dir_fd)
            raise
