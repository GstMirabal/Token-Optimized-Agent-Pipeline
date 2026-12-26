"""Read and atomically replace a project file without following a symbolic link.

The hooks run outside the agent sandbox, and the agent can plant a link inside
the project. A plain ``open`` or ``shutil.copy2`` then lets the agent choose
which file is written, or whose content is copied to a place it can read.

Every component below ``root`` is opened relative to the descriptor of its
parent with ``O_NOFOLLOW``, so a link swapped in during the call is refused and
never followed. ``root`` itself is trusted and may be a link.

A platform without ``dir_fd`` support or ``O_NOFOLLOW`` is refused: nothing is
read or written there. Native Windows is the one exception: the Claude Code
sandbox does not exist there, so there is no boundary for a link to cross, and
the framework's basic tools must work. There both functions use plain file
operations, which **follow links** and protect nothing.

A replaced file keeps its permission bits; a new file gets 0644 less the umask.
Its owner, group and extended attributes are those of a new file.

invoked_by: hooks/state_mirror.py, hooks/telemetry.py, hooks/on_commit.py,
scripts/session_state.py, scripts/persist_session_context.py,
scripts/install.py.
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
WINDOWS = os.name == "nt"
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


def _require_below_root(relative: PurePath) -> None:
    """Refuses a path that is absolute, empty or holds `..`."""
    if relative.is_absolute() or not relative.parts or ".." in relative.parts:
        raise Refused(f"{relative}: not a path below the project root")


def _is_plain_platform() -> bool:
    """Tells whether the Windows rule of the module docstring applies."""
    return WINDOWS and not SUPPORTED


def _plain_read(relative: PurePath, root: str | Path) -> bytes | None:
    """Reads with an ordinary open (Windows rule)."""
    _require_below_root(relative)
    target = Path(root) / relative
    _refuse_directory(target, relative)
    try:
        return target.read_bytes()
    except FileNotFoundError:
        return None


def _refuse_directory(target: Path, relative: PurePath) -> None:
    """Refuses a directory at the path (Windows rule)."""
    if target.is_dir():
        raise Refused(f"{relative}: a directory, not a regular file")


def _plain_replace(relative: PurePath, data: bytes, root: str | Path) -> None:
    """Writes in place with an ordinary open (Windows rule)."""
    _require_below_root(relative)
    target = Path(root) / relative
    _refuse_directory(target, relative)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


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
    _require_below_root(relative)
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
        Refused: A component is a symbolic link, or the path holds something
            other than a regular file with a single name, a directory included
            (a hard link can name any file).
        OSError: The file cannot be read.
    """
    relative = PurePath(path)
    if _is_plain_platform():
        return _plain_read(relative, root)
    try:
        with _parent(relative, root, create=False) as dir_fd:
            fd = _open_entry(relative.name, os.O_RDONLY | NOFOLLOW | NONBLOCK, dir_fd, relative)
    except FileNotFoundError:
        return None
    # Judged before `fdopen`, which fails on a directory and leaves `fd` open.
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink > 1:
            raise Refused(f"{relative}: not a regular file with a single name")
        handle = os.fdopen(fd, "rb")
    except BaseException:
        os.close(fd)
        raise
    with handle:
        return handle.read()


def _mode_to_keep(name: str, dir_fd: int, shown: PurePath) -> int | None:
    """Returns the permission bits of the destination, or None when it is new.

    Raises:
        Refused: The destination exists and is not a regular file.
    """
    try:
        info = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode):
        raise Refused(f"{shown}: the destination is not a regular file")
    return info.st_mode & 0o777


def _fill(fd: int, data: bytes, mode: int | None) -> None:
    """Writes `data` to the descriptor, gives it `mode` if any, and closes it."""
    with os.fdopen(fd, "wb") as handle:
        if mode is not None:
            os.fchmod(handle.fileno(), mode)
        handle.write(data)


def _rename_over(temporary: str, relative: PurePath, dir_fd: int) -> None:
    """Renames the temporary file over the destination in the same directory.

    Raises:
        Refused: A directory took the name after `_mode_to_keep` looked.
    """
    try:
        os.replace(temporary, relative.name, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
    except IsADirectoryError as exc:
        raise Refused(f"{relative}: a directory, not a regular file") from exc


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
    if _is_plain_platform():
        _plain_replace(relative, data, root)
        return
    with _parent(relative, root, create=True) as dir_fd:
        mode = _mode_to_keep(relative.name, dir_fd, relative)
        temporary = f".{relative.name}.{secrets.token_hex(8)}.tmp"
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW
        fd = _open_entry(temporary, flags, dir_fd, relative)
        try:
            _fill(fd, data, mode)
            _rename_over(temporary, relative, dir_fd)
        except BaseException:
            os.unlink(temporary, dir_fd=dir_fd)
            raise
