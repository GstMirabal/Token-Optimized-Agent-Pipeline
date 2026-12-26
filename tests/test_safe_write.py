"""Tests for hooks/safe_write.py (R7-5): no symbolic link below the root is
followed, on the read side or the write side, and a refusal raises."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hooks import safe_write

TARGET = "a/b/file.json"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """An empty project root next to an `outside` directory."""
    (tmp_path / "project").mkdir()
    (tmp_path / "outside").mkdir()
    return tmp_path / "project"


def _outside(project: Path) -> Path:
    return project.parent / "outside"


def test_replace_creates_directories_and_read_returns_the_content(project: Path) -> None:
    safe_write.replace_bytes(TARGET, b"one", project)
    safe_write.replace_bytes(TARGET, b"two", project)

    assert safe_write.read_bytes(TARGET, project) == b"two"
    assert os.listdir(project / "a" / "b") == ["file.json"]


@pytest.mark.parametrize("path", ["missing.json", "no/such/dir.json"])
def test_read_of_an_absent_file_is_none(project: Path, path: str) -> None:
    assert safe_write.read_bytes(path, project) is None
    assert os.listdir(project) == []


def test_a_root_that_is_a_link_is_accepted(project: Path) -> None:
    link = project.parent / "alias"
    link.symlink_to(project)

    safe_write.replace_bytes(TARGET, b"x", link)

    assert (project / TARGET).read_bytes() == b"x"


@pytest.mark.parametrize("linked", ["a", "a/b", TARGET])
def test_a_link_in_any_component_is_refused(project: Path, linked: str) -> None:
    outside = _outside(project)
    (outside / "b").mkdir()
    victims = [outside / "file.json", outside / "b" / "file.json"]
    for victim in victims:
        victim.write_bytes(b"secret")
    destination = {"a": outside, "a/b": outside, TARGET: outside / "file.json"}[linked]
    (project / linked).parent.mkdir(parents=True, exist_ok=True)
    (project / linked).symlink_to(destination)

    with pytest.raises(safe_write.Refused):
        safe_write.replace_bytes(TARGET, b"planted", project)
    with pytest.raises(safe_write.Refused):
        safe_write.read_bytes(TARGET, project)

    assert [v.read_bytes() for v in victims] == [b"secret", b"secret"]
    assert sorted(os.listdir(outside)) == ["b", "file.json"]


def test_a_dangling_link_creates_nothing(project: Path) -> None:
    (project / "file.json").symlink_to(_outside(project) / "new")

    with pytest.raises(safe_write.Refused):
        safe_write.replace_bytes("file.json", b"x", project)

    assert os.listdir(_outside(project)) == []


@pytest.mark.parametrize("call", ["replace", "read"])
def test_a_link_swapped_in_during_the_call_is_not_followed(
    project: Path, monkeypatch: pytest.MonkeyPatch, call: str
) -> None:
    """The component becomes a link right before it is opened."""
    outside = _outside(project)
    (outside / "file.json").write_bytes(b"secret")
    (project / "a").mkdir()
    (project / "a" / "file.json").write_bytes(b"inside")
    real = safe_write._open_entry

    def swap_then_open(name, flags, dir_fd, shown):
        if name == "a":
            (project / "a").rename(project / "moved")
            (project / "a").symlink_to(outside)
        return real(name, flags, dir_fd, shown)

    monkeypatch.setattr(safe_write, "_open_entry", swap_then_open)

    with pytest.raises(safe_write.Refused):
        if call == "replace":
            safe_write.replace_bytes("a/file.json", b"planted", project)
        else:
            safe_write.read_bytes("a/file.json", project)

    assert (outside / "file.json").read_bytes() == b"secret"


def test_a_hard_link_is_neither_read_nor_written_through(project: Path) -> None:
    victim = _outside(project) / "victim"
    victim.write_bytes(b"secret")
    os.link(victim, project / "file.json")

    with pytest.raises(safe_write.Refused):
        safe_write.read_bytes("file.json", project)
    safe_write.replace_bytes("file.json", b"new", project)

    assert victim.read_bytes() == b"secret"
    assert (project / "file.json").read_bytes() == b"new"


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="no FIFO on this platform")
@pytest.mark.parametrize("path", ["pipe", "pipe/file.json"])
def test_a_fifo_is_refused_without_blocking(project: Path, path: str) -> None:
    os.mkfifo(project / "pipe")

    with pytest.raises(safe_write.Refused):
        safe_write.read_bytes(path, project)
    with pytest.raises(safe_write.Refused):
        safe_write.replace_bytes(path, b"x", project)


def _open_descriptors() -> int:
    """Counts the descriptors of this process."""
    count = 0
    for fd in range(256):
        try:
            os.fstat(fd)
        except OSError:
            continue
        count += 1
    return count


@pytest.mark.parametrize("call", ["replace", "read"])
def test_a_directory_at_the_path_is_refused_without_a_leak(project: Path, call: str) -> None:
    (project / "file.json").mkdir()
    before = _open_descriptors()

    with pytest.raises(safe_write.Refused):
        if call == "replace":
            safe_write.replace_bytes("file.json", b"x", project)
        else:
            safe_write.read_bytes("file.json", project)

    assert _open_descriptors() == before
    assert os.listdir(project) == ["file.json"]
    assert os.listdir(project / "file.json") == []


def test_a_directory_made_during_a_replace_is_refused(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The directory appears after the destination was judged."""
    real = safe_write._fill

    def fill_then_mkdir(fd, data, mode):
        real(fd, data, mode)
        (project / "file.json").mkdir()

    monkeypatch.setattr(safe_write, "_fill", fill_then_mkdir)

    with pytest.raises(safe_write.Refused):
        safe_write.replace_bytes("file.json", b"x", project)

    assert os.listdir(project) == ["file.json"]


@pytest.mark.parametrize("call", ["replace", "read"])
def test_on_windows_a_directory_is_refused(
    project: Path, monkeypatch: pytest.MonkeyPatch, call: str
) -> None:
    _windows(monkeypatch)
    (project / "file.json").mkdir()

    with pytest.raises(safe_write.Refused):
        if call == "replace":
            safe_write.replace_bytes("file.json", b"x", project)
        else:
            safe_write.read_bytes("file.json", project)


@pytest.mark.parametrize("path", ["../escape", "a/../../escape", "/etc/hosts", ""])
def test_a_path_that_leaves_the_root_is_refused(project: Path, path: str) -> None:
    with pytest.raises(safe_write.Refused):
        safe_write.replace_bytes(path, b"x", project)
    with pytest.raises(safe_write.Refused):
        safe_write.read_bytes(path, project)


def test_an_unsupported_platform_touches_nothing(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(safe_write, "SUPPORTED", False)

    with pytest.raises(safe_write.Refused):
        safe_write.replace_bytes("file.json", b"x", project)

    assert os.listdir(project) == []


@pytest.mark.parametrize("mode", [0o600, 0o664, 0o755])
def test_a_replaced_file_keeps_its_permission_bits(project: Path, mode: int) -> None:
    target = project / "file.json"
    target.write_bytes(b"old")
    target.chmod(mode)

    safe_write.replace_bytes("file.json", b"new", project)

    assert target.stat().st_mode & 0o777 == mode
    assert target.read_bytes() == b"new"


def _windows(monkeypatch: pytest.MonkeyPatch) -> None:
    """Simulates native Windows: no `O_NOFOLLOW`, no `dir_fd`."""
    monkeypatch.setattr(safe_write, "SUPPORTED", False)
    monkeypatch.setattr(safe_write, "WINDOWS", True, raising=False)


def test_on_windows_reads_and_writes_are_plain(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _windows(monkeypatch)

    assert safe_write.read_bytes(TARGET, project) is None
    safe_write.replace_bytes(TARGET, b"one", project)

    assert safe_write.read_bytes(TARGET, project) == b"one"
    with pytest.raises(safe_write.Refused):
        safe_write.replace_bytes("../escape", b"x", project)


def test_a_failed_rename_leaves_no_temporary_file(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*args, **kwargs):
        raise OSError("boom")

    monkeypatch.setattr(safe_write.os, "replace", fail)

    with pytest.raises(OSError, match="boom"):
        safe_write.replace_bytes("file.json", b"x", project)

    assert os.listdir(project) == []
