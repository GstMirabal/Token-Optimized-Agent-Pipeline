"""Read, write, create and delete inside a project without following a link.

The hooks run outside the agent sandbox, and the agent can plant a link inside
the project. A plain ``open`` or ``shutil.copy2`` then lets the agent choose
which file is written, or whose content is copied to a place it can read.

Every component that is opened below ``root`` is opened relative to the
descriptor of its parent with ``O_NOFOLLOW``, so a link swapped in during the
call is refused and never followed. A delete and a link creation do not open the
last component: they remove or add that name in the descriptor of its parent, so
a delete removes a link there and leaves its target, and a link creation fails on
any entry there. ``root`` itself is trusted and may be a link.

A platform without ``dir_fd`` support or ``O_NOFOLLOW`` is refused: nothing is
read, written, created or deleted there. Native Windows is the one exception: the Claude
Code sandbox does not exist there, so there is no boundary for a link to cross,
and the framework's basic tools must work. There the public functions use
plain file operations, which **follow links** and protect nothing; a delete
follows a linked directory, and deletes a link in the last component itself.

A replaced file keeps its permission bits; a new file gets 0644 less the umask,
or exactly the ``mode`` the caller gives. Its owner, group and extended
attributes are those of a new file.

invoked_by: hooks/state_mirror.py, hooks/telemetry.py, hooks/on_commit.py,
scripts/session_state.py, scripts/persist_session_context.py,
scripts/install.py, scripts/cursor_adapter.py, scripts/session_start.py,
scripts/loop_guard.py.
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
    and {os.open, os.mkdir, os.stat, os.rename, os.unlink, os.symlink}
    <= os.supports_dir_fd
)
WINDOWS = os.name == "nt"
NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
# O_NONBLOCK keeps the open of a FIFO from waiting for its other end.
NONBLOCK = getattr(os, "O_NONBLOCK", 0)
DIRECTORY = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | NOFOLLOW | NONBLOCK


class Refused(OSError):
    """The path is not one this module reads, writes, creates or deletes."""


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


def _plain_parents(directory: Path, relative: PurePath) -> None:
    """Creates a directory and its parents (Windows rule).

    Raises:
        Refused: A component is not a directory, so that `FileExistsError`
            from a link creation means only that the name is taken.
    """
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except (FileExistsError, NotADirectoryError) as exc:
        raise Refused(f"{relative}: a component is not a directory") from exc


def _plain_make_directory(relative: PurePath, root: str | Path) -> None:
    """Creates with an ordinary mkdir (Windows rule)."""
    _require_below_root(relative)
    _plain_parents(Path(root) / relative, relative)


def _plain_make_link(relative: PurePath, target: str, root: str | Path) -> None:
    """Links with an ordinary symlink (Windows rule)."""
    _require_below_root(relative)
    link = Path(root) / relative
    _plain_parents(link.parent, relative)
    link.symlink_to(target)


def _plain_delete(relative: PurePath, root: str | Path) -> bool:
    """Deletes with an ordinary unlink (Windows rule)."""
    _require_below_root(relative)
    target = Path(root) / relative
    if not target.is_symlink():
        _refuse_directory(target, relative)
    try:
        target.unlink()
    except FileNotFoundError:
        return False
    return True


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


def replace_bytes(
    path: str | Path, data: bytes, root: str | Path = ".", *, mode: int | None = None
) -> None:
    """Atomically gives a file below `root` the content `data`.

    A temporary file is created exclusively next to the destination and renamed
    over it, so the file that had the name is never opened: another hard link
    to it keeps the old content. Missing directories are created.

    Args:
        path: Path below `root`.
        data: The whole new content.
        root: Trusted directory the walk starts from.
        mode: Permission bits of a new file, set exactly on the descriptor
            before the rename: the umask does not reduce them, because git
            ignores a hook that lost its executable bit. It does not change the
            bits of a replaced file, which keeps its own. Without it a new file
            gets 0644 less the umask. Ignored under the Windows rule.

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
        kept = _mode_to_keep(relative.name, dir_fd, relative)
        temporary = f".{relative.name}.{secrets.token_hex(8)}.tmp"
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW
        fd = _open_entry(temporary, flags, dir_fd, relative)
        try:
            _fill(fd, data, mode if kept is None else kept)
            _rename_over(temporary, relative, dir_fd)
        except BaseException:
            os.unlink(temporary, dir_fd=dir_fd)
            raise


def make_directory(path: str | Path, root: str | Path = ".") -> None:
    """Creates a directory below `root`, and its missing parents, without
    following a link.

    A directory that already exists is accepted and left as it is.

    Args:
        path: Path below `root`.
        root: Trusted directory the walk starts from.

    Raises:
        Refused: The platform is not supported, the path leaves `root`, or a
            component, the last included, is a symbolic link (dangling or not)
            or not a directory. Nothing is created at a link's target.
        OSError: The directory cannot be created.
    """
    relative = PurePath(path)
    if _is_plain_platform():
        _plain_make_directory(relative, root)
        return
    with _parent(relative, root, create=True) as dir_fd:
        os.close(_open_child(relative.name, dir_fd, relative, create=True))


def make_link(path: str | Path, target: str | Path, root: str | Path = ".") -> None:
    """Creates a symbolic link below `root` without following a link.

    Missing parent directories are created. `target` is written as the text of
    the link and is not checked: it may be absolute, hold `..`, leave `root` or
    name nothing. The caller answers for it.

    Args:
        path: Path of the new link below `root`.
        target: Text of the link.
        root: Trusted directory the walk starts from.

    Raises:
        FileExistsError: An entry already has the name, a link included; it is
            neither replaced nor followed.
        Refused: The platform is not supported, the path leaves `root`, or a
            directory of the path is a symbolic link or not a directory.
        OSError: The link cannot be created.
    """
    relative = PurePath(path)
    if _is_plain_platform():
        _plain_make_link(relative, os.fspath(target), root)
        return
    with _parent(relative, root, create=True) as dir_fd:
        os.symlink(os.fspath(target), relative.name, dir_fd=dir_fd)


def _is_directory(name: str, dir_fd: int) -> bool:
    """Tells whether the entry itself, not a link's target, is a directory."""
    try:
        info = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
    except FileNotFoundError:
        return False
    return stat.S_ISDIR(info.st_mode)


def _unlink_entry(relative: PurePath, dir_fd: int) -> bool:
    """Removes the last component of `relative` from its parent's descriptor.

    Raises:
        Refused: The entry is a directory, also one that took the name during
            the call (the unlink then fails with EPERM or EISDIR, by platform).
        OSError: The entry cannot be removed.
    """
    refusal = f"{relative}: a directory, not a file or a link"
    if _is_directory(relative.name, dir_fd):
        raise Refused(refusal)
    try:
        os.unlink(relative.name, dir_fd=dir_fd)
    except FileNotFoundError:
        return False
    except OSError as exc:
        if not _is_directory(relative.name, dir_fd):
            raise
        raise Refused(refusal) from exc
    return True


def delete_file(path: str | Path, root: str | Path = ".") -> bool:
    """Deletes a file or a link below `root` without following a link.

    A link in the last component is deleted and its target is left, whether the
    target is a file, a directory or absent. Any other entry that is not a
    directory is deleted too: a hard link loses only this name. No directory is
    created or removed.

    Args:
        path: Path below `root`.
        root: Trusted directory the walk starts from.

    Returns:
        True when the entry was deleted, False when it or a directory of the
        path was absent.

    Raises:
        Refused: The platform is not supported, the path leaves `root`, a
            directory of the path is a symbolic link or not a directory, or the
            path holds a directory.
        OSError: The entry cannot be deleted.
    """
    relative = PurePath(path)
    if _is_plain_platform():
        return _plain_delete(relative, root)
    try:
        with _parent(relative, root, create=False) as dir_fd:
            return _unlink_entry(relative, dir_fd)
    except FileNotFoundError:
        return False
