"""Tests for scripts/check_host_terms.py; every repository is a temporary one."""

import hashlib
import io
import json
import logging
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import check_host_terms as cht

TERM = "zorbax"
NOT_MEASURABLE = "host terms: not measurable, no term derived and no local list"
REAL_DERIVE = cht.derive_terms
NO_DERIVED = (frozenset[str](), 0, 0)
NOT_MEASURABLE_NUCLEUS = NOT_MEASURABLE + ", 0 hosts found"


@pytest.fixture(autouse=True)
def no_derived(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep every test independent of the checkout, its registry and its mode."""
    monkeypatch.setattr(cht, "is_nucleus", lambda: True)
    monkeypatch.setattr(cht, "derive_terms", lambda *_a: NO_DERIVED)


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
    )
    return done.stdout.strip()


def make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.name", "Test")
    git(repo, "config", "user.email", "test@example.invalid")
    git(repo, "config", "commit.gpgsign", "false")
    git(repo, "config", "core.hooksPath", "/dev/null")
    return repo


def commit(repo: Path, message: str) -> str:
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def write_hashes(tmp_path: Path, *terms: str, name: str = "hashes.json") -> Path:
    path = tmp_path / name
    path.write_text(
        json.dumps({"algorithm": "sha256", "hashes": [digest(t) for t in terms]}),
        encoding="utf-8",
    )
    return path


def run(
    capsys: pytest.CaptureFixture[str], *argv: str
) -> tuple[int, str, str]:
    records: list[str] = []

    class Collect(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(record.getMessage())

    handler = Collect()
    cht.LOGGER.addHandler(handler)
    try:
        code = cht.main(list(argv))
    finally:
        cht.LOGGER.removeHandler(handler)
    captured = capsys.readouterr()
    return code, captured.out, captured.err + "\n".join(records)


def test_tree_finding_prints_location_not_term(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "a.txt").write_text(f"clean\nuses {TERM} here\n", encoding="utf-8")
    commit(repo, "add")
    hashes = write_hashes(tmp_path, TERM)
    code, out, err = run(capsys, "--root", str(repo), "--hashes", str(hashes))
    assert code == 2
    assert out.splitlines()[0] == f"a.txt:2: host term (sha256 {digest(TERM)[:12]})"
    assert out.splitlines()[1] == (
        "host terms: 0 derived, 1 listed, 0 hosts skipped, 0 hosts found"
    )
    assert TERM not in out + err
    assert "uses" not in out + err


def test_case_and_hyphen_part_matching(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "a.txt").write_text("see Foo-Bar now\n", encoding="utf-8")
    commit(repo, "add")
    for term in ("foo", "foo-bar", "bar"):
        hashes = write_hashes(tmp_path, term)
        code, out, _ = run(capsys, "--root", str(repo), "--hashes", str(hashes))
        assert code == 2
        assert out.startswith("a.txt:1: host term")


def test_clean_tree_exits_zero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "a.txt").write_text("nothing here\n", encoding="utf-8")
    commit(repo, "add")
    hashes = write_hashes(tmp_path, TERM)
    code, out, _ = run(capsys, "--root", str(repo), "--hashes", str(hashes))
    assert code == 0
    assert out.splitlines()[0] == "host terms: 0 findings in 1 files"
    assert out.splitlines()[1] == (
        "host terms: 0 derived, 1 listed, 0 hosts skipped, 0 hosts found"
    )


def test_binary_and_missing_tracked_files_are_skipped(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "bin.dat").write_bytes(b"\0" + TERM.encode())
    (repo / "gone.txt").write_text(TERM, encoding="utf-8")
    commit(repo, "add")
    (repo / "gone.txt").unlink()
    hashes = write_hashes(tmp_path, TERM)
    code, out, _ = run(capsys, "--root", str(repo), "--hashes", str(hashes))
    assert code == 0
    assert "in 0 files" in out


def test_hash_file_inside_tree_is_excluded(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    hashes = repo / "config.json"
    hashes.write_text(
        json.dumps({"algorithm": "sha256", "hashes": [digest(TERM)], "note": TERM}),
        encoding="utf-8",
    )
    (repo / "a.txt").write_text("clean\n", encoding="utf-8")
    commit(repo, "add")
    code, out, _ = run(capsys, "--root", str(repo), "--hashes", str(hashes))
    assert code == 0
    assert "in 1 files" in out


def test_missing_hash_file_exits_three(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    code, out, err = run(
        capsys, "--root", str(repo), "--hashes", str(tmp_path / "absent.json")
    )
    assert code == 3
    assert out.strip() == NOT_MEASURABLE_NUCLEUS
    assert "absent.json" not in out + err


@pytest.mark.parametrize(
    "payload",
    [
        "not json",
        "[]",
        json.dumps({"algorithm": "md5", "hashes": [digest(TERM)]}),
        json.dumps({"algorithm": "sha256", "hashes": []}),
        json.dumps({"algorithm": "sha256"}),
        json.dumps({"algorithm": "sha256", "hashes": ["abc"]}),
        json.dumps({"algorithm": "sha256", "hashes": [digest(TERM).upper()]}),
        json.dumps({"algorithm": "sha256", "hashes": [5]}),
    ],
)
def test_invalid_hash_file_exits_two(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], payload: str
) -> None:
    repo = make_repo(tmp_path)
    (repo / "a.txt").write_text("clean\n", encoding="utf-8")
    commit(repo, "add")
    hashes = tmp_path / "bad.json"
    hashes.write_text(payload, encoding="utf-8")
    code, out, err = run(capsys, "--root", str(repo), "--hashes", str(hashes))
    assert code == 2
    assert out == ""
    assert len(err.strip().split("\n")) == 1


def test_history_finds_added_then_deleted_term(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "keep.txt").write_text("ok\n", encoding="utf-8")
    (repo / "secret.txt").write_text(f"line one\nthe {TERM}\n", encoding="utf-8")
    adding = commit(repo, "add files")
    (repo / "secret.txt").unlink()
    commit(repo, "remove file")
    hashes = write_hashes(tmp_path, TERM)
    assert run(capsys, "--root", str(repo), "--hashes", str(hashes))[0] == 0
    code, out, err = run(
        capsys, "--root", str(repo), "--hashes", str(hashes), "--history", "HEAD"
    )
    assert code == 2
    assert out.splitlines()[0] == f"{adding}:secret.txt:2: host term (sha256 {digest(TERM)[:12]})"
    assert TERM not in out + err


def test_history_finds_term_in_commit_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "a.txt").write_text("ok\n", encoding="utf-8")
    sha = commit(repo, f"subject\n\nbody mentions {TERM.upper()}")
    hashes = write_hashes(tmp_path, TERM)
    code, out, _ = run(
        capsys, "--root", str(repo), "--hashes", str(hashes), "--history", "HEAD"
    )
    assert code == 2
    assert out.splitlines()[0] == f"{sha}:<message>:3: host term (sha256 {digest(TERM)[:12]})"


def test_history_header_lookalike_content_does_not_change_path(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "real.txt").write_text(f"++ b/decoy.txt\n{TERM}\n", encoding="utf-8")
    sha = commit(repo, "add")
    hashes = write_hashes(tmp_path, TERM)
    code, out, _ = run(
        capsys, "--root", str(repo), "--hashes", str(hashes), "--history", "HEAD"
    )
    assert code == 2
    assert out.startswith(f"{sha}:real.txt:2: host term")


def test_history_clean_counts_commits(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "a.txt").write_text("ok\n", encoding="utf-8")
    commit(repo, "one")
    (repo / "a.txt").write_text("ok again\n", encoding="utf-8")
    commit(repo, "two")
    hashes = write_hashes(tmp_path, TERM)
    code, out, _ = run(
        capsys, "--root", str(repo), "--hashes", str(hashes), "--history", "HEAD"
    )
    assert code == 0
    assert out.splitlines()[0] == "host terms: 0 findings in 2 commits"


def test_history_bad_ref_and_option_ref_exit_two(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "a.txt").write_text("ok\n", encoding="utf-8")
    commit(repo, "one")
    hashes = write_hashes(tmp_path, TERM)
    for ref in ("no-such-ref", "--all"):
        code, _, err = run(
            capsys, "--root", str(repo), "--hashes", str(hashes), f"--history={ref}"
        )
        assert code == 2
        assert err.strip()


def test_not_a_repository_exits_two(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    hashes = write_hashes(tmp_path, TERM)
    plain = tmp_path / "plain"
    plain.mkdir()
    code, _, err = run(capsys, "--root", str(plain), "--hashes", str(hashes))
    assert code == 2
    assert "git ls-files failed" in err


def test_missing_git_exits_two(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def no_git(*_args: object, **_kwargs: object) -> None:
        raise FileNotFoundError("git")

    monkeypatch.setattr(cht.subprocess, "run", no_git)
    hashes = write_hashes(tmp_path, TERM)
    code, _, err = run(capsys, "--root", str(tmp_path), "--hashes", str(hashes))
    assert code == 2
    assert "git could not be run" in err


def test_unexpected_exception_exits_two(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    class Fresh(Exception):
        pass

    def boom(*_args: object, **_kwargs: object) -> None:
        raise Fresh(TERM)

    monkeypatch.setattr(cht, "scan_tree", boom)
    hashes = write_hashes(tmp_path, TERM)
    code, out, err = run(capsys, "--root", str(tmp_path), "--hashes", str(hashes))
    assert code == 2
    assert out == ""
    assert "Fresh" in err
    assert TERM not in err


def test_hash_mode_prints_digest_not_term(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(f"  {TERM.upper()}  \n\nFoo-Bar\n"))
    code, out, err = run(capsys, "--hash")
    assert code == 0
    assert out.split("\n")[:-1] == [digest(TERM), digest("foo-bar")]
    assert TERM not in (out + err).lower()


def test_hash_mode_empty_stdin_exits_two(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("\n  \n"))
    code, out, err = run(capsys, "--hash")
    assert code == 2
    assert out == ""
    assert "no term" in err


@pytest.fixture
def fake_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    return home


def test_default_hash_path_is_under_home(fake_home: Path) -> None:
    expected = fake_home / ".config" / "agents" / "host_term_hashes.json"
    assert cht.default_hashes_path() == expected
    assert cht.parse_args([]).hashes == expected


def test_default_list_absent_exits_three(
    fake_home: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    code, out, _ = run(capsys, "--root", str(repo))
    assert code == 3
    assert out.strip() == NOT_MEASURABLE_NUCLEUS
    assert not (fake_home / ".config").exists()


def feed(monkeypatch: pytest.MonkeyPatch, text: str) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))


def test_add_creates_list_mode_0600_and_prints_count_only(
    fake_home: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    feed(monkeypatch, f"  {TERM.upper()} \n\nfoo-bar\n")
    code, out, err = run(capsys, "--add")
    target = fake_home / ".config" / "agents" / "host_term_hashes.json"
    assert code == 0
    assert out == "2\n"
    assert TERM not in (out + err).lower()
    assert target.is_file()
    assert target.stat().st_mode & 0o777 == 0o600
    data = json.loads(target.read_text(encoding="utf-8"))
    assert data == {"algorithm": "sha256", "hashes": [digest(TERM), digest("foo-bar")]}


def test_add_twice_does_not_duplicate(
    fake_home: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    target = fake_home / "list.json"
    feed(monkeypatch, f"{TERM}\n{TERM}\n")
    assert run(capsys, "--add", "--hashes", str(target))[1] == "1\n"
    feed(monkeypatch, f"{TERM}\nother\n")
    assert run(capsys, "--add", "--hashes", str(target))[1] == "1\n"
    data = json.loads(target.read_text(encoding="utf-8"))
    assert data["hashes"] == [digest(TERM), digest("other")]


@pytest.mark.parametrize(
    "payload", ["not json", '{"algorithm": "md5", "hashes": []}', '{"algorithm": "sha256", "hashes": ["zz"]}']
)
def test_add_on_malformed_list_exits_two_and_keeps_bytes(
    fake_home: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    payload: str,
) -> None:
    target = fake_home / "list.json"
    target.write_text(payload, encoding="utf-8")
    before = target.read_bytes()
    feed(monkeypatch, f"{TERM}\n")
    code, out, _ = run(capsys, "--add", "--hashes", str(target))
    assert code == 2
    assert out == ""
    assert target.read_bytes() == before


def test_add_empty_input_exits_two(
    fake_home: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    feed(monkeypatch, "\n  \n")
    code, out, err = run(capsys, "--add")
    assert code == 2
    assert out == ""
    assert "no term" in err
    assert not (fake_home / ".config").exists()


def test_file_mode_finds_term_without_printing_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    hashes = write_hashes(tmp_path, TERM)
    target = tmp_path / "doc.txt"
    target.write_text(f"clean\nuses {TERM}\n", encoding="utf-8")
    code, out, _ = run(capsys, "--file", str(target), "--hashes", str(hashes))
    assert code == 2
    assert out.splitlines()[0] == f"{target}:2: host term (sha256 {digest(TERM)[:12]})"


def test_file_mode_clean_exits_zero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    hashes = write_hashes(tmp_path, TERM)
    target = tmp_path / "doc.txt"
    target.write_text("clean\n", encoding="utf-8")
    code, out, _ = run(capsys, "--file", str(target), "--hashes", str(hashes))
    assert code == 0
    assert "in 1 files" in out


def test_file_mode_excludes_the_list_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    hashes = write_hashes(tmp_path, TERM)
    hashes.write_text(
        json.dumps({"algorithm": "sha256", "hashes": [digest(TERM)], "note": TERM}),
        encoding="utf-8",
    )
    code, out, _ = run(capsys, "--file", str(hashes), "--hashes", str(hashes))
    assert code == 0
    assert "in 0 files" in out


def test_file_mode_missing_path_exits_two(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    hashes = write_hashes(tmp_path, TERM)
    code, out, _ = run(
        capsys, "--file", str(tmp_path / "nope.txt"), "--hashes", str(hashes)
    )
    assert code == 2
    assert out == ""


@pytest.mark.parametrize(
    "payload", ["not json", '{"algorithm": "md5", "hashes": []}', '{"algorithm": "sha256", "hashes": []}', '{"algorithm": "sha256", "hashes": ["zz"]}']
)
def test_load_hashes_messages_never_contain_the_path(
    tmp_path: Path, payload: str
) -> None:
    target = tmp_path / "secretname.json"
    target.write_text(payload, encoding="utf-8")
    with pytest.raises(cht.HostTermError) as info:
        cht.load_hashes(target)
    assert "secretname" not in str(info.value)
    with pytest.raises(cht.HostTermError) as missing:
        cht.load_hashes(tmp_path / "secretname-absent.json")
    assert "secretname" not in str(missing.value)
    with pytest.raises(cht.HostTermError) as directory:
        cht.load_hashes(tmp_path)
    assert str(tmp_path) not in str(directory.value)


def make_host(tmp_path: Path, name: str, origin: str | None) -> Path:
    """Create `<tmp>/<name>/.agents` inside a repository; return the host root."""
    host = tmp_path / name
    (host / ".agents").mkdir(parents=True)
    git(host, "init", "-q")
    git(host / ".agents", "init", "-q")
    git(host / ".agents", "remote", "add", "origin", "https://example.invalid/o/frameworkrepo.git")
    if origin is not None:
        git(host, "remote", "add", "origin", f"https://example.invalid/owner/{origin}.git")
    return host


def use_real(monkeypatch: pytest.MonkeyPatch, mode: str, framework: Path) -> None:
    monkeypatch.setattr(cht, "is_nucleus", lambda: mode == "nucleus")
    monkeypatch.setattr(cht, "agents_root", lambda: framework)
    monkeypatch.setattr(
        cht, "derive_terms", lambda m, f, r: REAL_DERIVE(m, f, r)
    )


def write_registry(root: Path, hosts: list[dict[str, str]]) -> None:
    (root / ".upstream_hosts.json").write_text(
        json.dumps({"hosts": hosts}), encoding="utf-8"
    )


def outbox_of(host: Path) -> str:
    return str(host / "docs" / "audits" / "UPSTREAM_OUTBOX.json")


def scan_target(tmp_path: Path, text: str) -> Path:
    target = tmp_path / "scan.txt"
    target.write_text(text, encoding="utf-8")
    return target


def test_host_finds_its_own_folder_and_origin_names_without_list(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    host = make_host(tmp_path, "zorbaxhost", "quuxrepo")
    use_real(monkeypatch, "host", host / ".agents")
    for term in ("zorbaxhost", "quuxrepo"):
        target = scan_target(tmp_path, f"see {term} here\n")
        code, out, err = run(
            capsys, "--file", str(target), "--hashes", str(tmp_path / "none.json")
        )
        assert code == 2
        assert term not in out + err
        assert out.splitlines()[-1] == "host terms: 2 derived, 0 listed, 0 hosts skipped"
        assert str(tmp_path) not in err


def test_host_without_origin_derives_folder_name_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    host = make_host(tmp_path, "zorbaxhost", None)
    digests, skipped, found = REAL_DERIVE("host", host / ".agents", host / ".agents")
    assert digests == {digest("zorbaxhost")}
    assert (skipped, found) == (0, 0)


def test_host_in_a_plain_directory_derives_folder_name_only(tmp_path: Path) -> None:
    (tmp_path / "plainhost" / ".agents").mkdir(parents=True)
    root = tmp_path / "plainhost" / ".agents"
    assert REAL_DERIVE("host", root, root)[0] == {digest("plainhost")}


@pytest.mark.parametrize(
    "url", ["git@example.invalid:owner/quuxrepo.git", "https://example.invalid/o/quuxrepo.git", "https://example.invalid/o/quuxrepo"]
)
def test_repo_name_extraction(url: str) -> None:
    assert cht.repo_name(url) == "quuxrepo"


def test_nucleus_derives_registered_name_and_origin_name(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    nucleus = tmp_path / "nucleus"
    nucleus.mkdir()
    host = make_host(tmp_path, "zorbaxhost", "quuxrepo")
    write_registry(nucleus, [{"name": "label-one", "outbox": outbox_of(host)}])
    digests, skipped, found = REAL_DERIVE("nucleus", nucleus, nucleus)
    assert digests == {digest(t) for t in ("label-one", "zorbaxhost", "quuxrepo")}
    assert (skipped, found) == (0, 0)


def test_nucleus_without_registry_derives_nothing(tmp_path: Path) -> None:
    nucleus = tmp_path / "nucleus"
    nucleus.mkdir()
    assert REAL_DERIVE("nucleus", nucleus, nucleus) == (frozenset(), 0, 0)


def test_short_common_and_framework_names_are_dropped(tmp_path: Path) -> None:
    nucleus = tmp_path / ".agents"
    nucleus.mkdir()
    git(nucleus, "init", "-q")
    git(nucleus, "remote", "add", "origin", "https://example.invalid/owner/fwkname.git")
    short = make_host(tmp_path, "abc", "Server")
    same = make_host(tmp_path, "agents", "FwkName")
    write_registry(
        nucleus,
        [
            {"name": "web", "outbox": outbox_of(short)},
            {"name": "keepname", "outbox": outbox_of(same)},
        ],
    )
    digests, skipped, found = REAL_DERIVE("nucleus", nucleus, nucleus)
    assert digests == {digest("keepname")}
    assert (skipped, found) == (0, 0)


def test_host_folder_equal_to_framework_name_is_not_derived(tmp_path: Path) -> None:
    host = make_host(tmp_path, "fwkfolder", None)
    framework = host / ".agents"
    git(framework, "init", "-q")
    git(framework, "remote", "set-url", "origin", "https://example.invalid/owner/fwkfolder.git")
    assert REAL_DERIVE("host", framework, framework) == (frozenset(), 0, 0)


@pytest.mark.parametrize(
    "payload", ["not json", '{"hosts": [{"name": "x"}]}', '{"hosts": 5}']
)
def test_malformed_registry_exits_two(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    payload: str,
) -> None:
    nucleus = tmp_path / "nucleus"
    nucleus.mkdir()
    (nucleus / ".upstream_hosts.json").write_text(payload, encoding="utf-8")
    use_real(monkeypatch, "nucleus", nucleus)
    hashes = write_hashes(tmp_path, TERM)
    code, out, err = run(capsys, "--hashes", str(hashes), "--root", str(tmp_path))
    assert code == 2
    assert "registry is malformed" in err
    assert str(tmp_path) not in out + err


def test_wrong_outbox_tail_and_missing_root_are_skipped_and_counted(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    nucleus = tmp_path / "nucleus"
    nucleus.mkdir()
    good = make_host(tmp_path, "zorbaxhost", None)
    write_registry(
        nucleus,
        [
            {"name": "labelone", "outbox": str(tmp_path / "other" / "OUTBOX.json")},
            {"name": "labeltwo", "outbox": outbox_of(tmp_path / "missing")},
            {"name": "labelthree", "outbox": outbox_of(good)},
        ],
    )
    use_real(monkeypatch, "nucleus", nucleus)
    target = scan_target(tmp_path, "nothing to see\n")
    code, out, err = run(
        capsys, "--file", str(target), "--hashes", str(tmp_path / "none.json")
    )
    assert code == 0
    assert "4 derived, 0 listed, 2 hosts skipped, 0 hosts found" in out
    for text in ("labelone", "labeltwo", "labelthree", "zorbaxhost", str(tmp_path)):
        assert text not in out + err


def test_derived_digests_join_the_local_list(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cht, "derive_terms", lambda *_a: (frozenset({digest(TERM)}), 3, 2))
    hashes = write_hashes(tmp_path, "otherterm")
    target = scan_target(tmp_path, f"has {TERM}\n")
    code, out, _ = run(capsys, "--file", str(target), "--hashes", str(hashes))
    assert code == 2
    assert "1 derived, 1 listed, 3 hosts skipped, 2 hosts found" in out
    assert TERM not in out


def test_git_missing_exits_two_when_deriving(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    host = make_host(tmp_path, "zorbaxhost", "quuxrepo")
    use_real(monkeypatch, "host", host / ".agents")

    def no_git(*_args: object, **_kwargs: object) -> None:
        raise FileNotFoundError("git")

    monkeypatch.setattr(cht.subprocess, "run", no_git)
    target = scan_target(tmp_path, "x\n")
    code, out, err = run(
        capsys, "--file", str(target), "--hashes", str(tmp_path / "none.json")
    )
    assert code == 2
    assert "git could not be run" in err
    assert "zorbaxhost" not in out + err


def test_other_git_failure_exits_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class Done:
        returncode = 128
        stdout = b""
        stderr = b"fatal"

    monkeypatch.setattr(cht.subprocess, "run", lambda *_a, **_k: Done())
    with pytest.raises(cht.HostTermError):
        cht.origin_url(tmp_path)


def nucleus_with_origin(tmp_path: Path, origin: str | None = "owner/fwkname") -> Path:
    """Create `<tmp>/work/.agents`, a nucleus checkout; return its root."""
    nucleus = tmp_path / "work" / ".agents"
    nucleus.mkdir(parents=True)
    git(nucleus, "init", "-q")
    if origin is not None:
        git(nucleus, "remote", "add", "origin", f"https://example.invalid/{origin}.git")
    return nucleus


def add_submodule_host(
    parent: Path, relative: str, url: str = "https://example.invalid/owner/fwkname.git"
) -> Path:
    """Create a directory at `parent/relative` whose `.gitmodules` lists `url`."""
    host = parent / relative
    host.mkdir(parents=True)
    (host / ".gitmodules").write_text(
        f'[submodule ".agents"]\n\tpath = .agents\n\turl = {url}\n', encoding="utf-8"
    )
    return host


def test_host_at_depth_two_is_found(tmp_path: Path) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    host = add_submodule_host(nucleus.parent, "group/zorbaxhost")
    assert cht.discover_hosts(nucleus) == [host.resolve()]


def test_host_at_depth_four_is_not_found(tmp_path: Path) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    add_submodule_host(nucleus.parent, "one/two/three/zorbaxhost")
    assert cht.discover_hosts(nucleus) == []


def test_host_at_depth_three_is_found(tmp_path: Path) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    host = add_submodule_host(nucleus.parent, "one/two/zorbaxhost")
    assert cht.discover_hosts(nucleus) == [host.resolve()]


def test_gitmodules_naming_another_repository_does_not_count(tmp_path: Path) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    add_submodule_host(nucleus.parent, "zorbaxhost", "https://example.invalid/owner/otherrepo.git")
    assert cht.discover_hosts(nucleus) == []


def test_fork_under_another_owner_counts(tmp_path: Path) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    host = add_submodule_host(
        nucleus.parent, "zorbaxhost", "git@example.invalid:someoneelse/FwkName.git"
    )
    assert cht.discover_hosts(nucleus) == [host.resolve()]


def test_framework_without_origin_finds_nothing_and_exits_three(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    nucleus = nucleus_with_origin(tmp_path, origin=None)
    add_submodule_host(nucleus.parent, "zorbaxhost")
    assert cht.discover_hosts(nucleus) == []
    use_real(monkeypatch, "nucleus", nucleus)
    code, out, err = run(
        capsys, "--root", str(nucleus), "--hashes", str(tmp_path / "none.json")
    )
    assert code == 3
    assert out.strip() == NOT_MEASURABLE_NUCLEUS
    assert str(tmp_path) not in out + err


def test_no_term_run_exits_three_and_reports_zero_hosts_found(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    nucleus = nucleus_with_origin(tmp_path, origin=None)
    add_submodule_host(nucleus.parent, "neighbour", "https://example.invalid/owner/otherrepo.git")
    use_real(monkeypatch, "nucleus", nucleus)
    code, out, err = run(
        capsys, "--root", str(nucleus), "--hashes", str(tmp_path / "none.json")
    )
    assert code == 3
    assert "0 hosts found" in out
    assert "neighbour" not in out + err


@pytest.mark.parametrize("hidden", [".hidden", "node_modules", "venv", "__pycache__", "site-packages"])
def test_hidden_and_skipped_directories_are_not_walked(tmp_path: Path, hidden: str) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    add_submodule_host(nucleus.parent, f"{hidden}/zorbaxhost")
    assert cht.discover_hosts(nucleus) == []


def test_discovered_host_contributes_terms_without_a_registry(tmp_path: Path) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    host = add_submodule_host(nucleus.parent, "zorbaxhost")
    git(host, "init", "-q")
    git(host, "remote", "add", "origin", "https://example.invalid/owner/quuxrepo.git")
    digests, skipped, found = REAL_DERIVE("nucleus", nucleus, nucleus)
    assert digests == {digest("zorbaxhost"), digest("quuxrepo")}
    assert (skipped, found) == (0, 1)


def test_discovery_runs_only_in_nucleus_mode(tmp_path: Path) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    add_submodule_host(nucleus.parent, "zorbaxhost")
    digests, _, found = REAL_DERIVE("host", nucleus, nucleus)
    assert found == 0
    assert digest("zorbaxhost") not in digests


def test_result_line_counts_hosts_found_and_prints_no_term_or_path(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    add_submodule_host(nucleus.parent, "zorbaxhost")
    use_real(monkeypatch, "nucleus", nucleus)
    target = scan_target(tmp_path, "nothing to see\n")
    code, out, err = run(
        capsys, "--file", str(target), "--hashes", str(tmp_path / "none.json")
    )
    assert code == 0
    assert out.splitlines()[-1] == (
        "host terms: 1 derived, 0 listed, 0 hosts skipped, 1 hosts found"
    )
    assert "zorbaxhost" not in out + err
    assert str(tmp_path) not in out + err


def test_symlink_to_a_host_is_not_found(tmp_path: Path) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    real = add_submodule_host(tmp_path / "elsewhere", "zorbaxhost")
    (nucleus.parent / "link").symlink_to(real, target_is_directory=True)
    assert cht.discover_hosts(nucleus) == []


def test_unreadable_directory_and_gitmodules_do_not_abort_or_print_a_path(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    locked = nucleus.parent / "locked"
    locked.mkdir()
    broken = add_submodule_host(nucleus.parent, "broken")
    (broken / ".gitmodules").chmod(0)
    good = add_submodule_host(nucleus.parent, "zorbaxhost")
    locked.chmod(0)
    try:
        with caplog.at_level(logging.DEBUG, logger="check_host_terms"):
            assert cht.discover_hosts(nucleus) == [good.resolve()]
    finally:
        locked.chmod(0o700)
        (broken / ".gitmodules").chmod(0o600)
    assert str(tmp_path) not in caplog.text


def test_unreadable_gitmodules_is_logged_without_a_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    host = add_submodule_host(tmp_path, "zorbaxhost")

    def refuse(*_a: object, **_k: object) -> None:
        raise PermissionError(13, "denied", str(host))

    monkeypatch.setattr(Path, "open", refuse)
    with caplog.at_level(logging.DEBUG, logger="check_host_terms"):
        assert cht.is_host_dir(host, "fwkname") is False
    assert "PermissionError" in caplog.text
    assert str(tmp_path) not in caplog.text


def test_framework_root_is_not_walked(tmp_path: Path) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    (nucleus / ".gitmodules").write_text(
        "[submodule \"x\"]\n\turl = https://example.invalid/owner/fwkname.git\n",
        encoding="utf-8",
    )
    add_submodule_host(nucleus, "inner/zorbaxhost")
    assert cht.discover_hosts(nucleus) == []


def test_match_inside_a_found_host_is_not_counted_again(tmp_path: Path) -> None:
    nucleus = nucleus_with_origin(tmp_path)
    host = add_submodule_host(nucleus.parent, "zorbaxhost")
    add_submodule_host(host, "vendor/nested")
    assert cht.discover_hosts(nucleus) == [host.resolve()]


def test_derive_names_returns_names_in_digest_order(tmp_path: Path) -> None:
    nucleus = tmp_path / "nucleus"
    nucleus.mkdir()
    host = make_host(tmp_path, "zorbaxhost", "quuxrepo")
    write_registry(nucleus, [{"name": "label-one", "outbox": outbox_of(host)}])
    names, skipped, found = cht.derive_names("nucleus", nucleus, nucleus)
    assert sorted(names) == sorted(["label-one", "zorbaxhost", "quuxrepo"])
    assert [digest(n) for n in names] == sorted(digest(n) for n in names)
    assert (skipped, found) == (0, 0)


def test_derive_terms_digests_equal_the_digests_of_derive_names(tmp_path: Path) -> None:
    nucleus = tmp_path / "nucleus"
    nucleus.mkdir()
    host = make_host(tmp_path, "zorbaxhost", "quuxrepo")
    write_registry(nucleus, [{"name": "label-one", "outbox": outbox_of(host)}])
    names, *_ = cht.derive_names("nucleus", nucleus, nucleus)
    digests, skipped, found = REAL_DERIVE("nucleus", nucleus, nucleus)
    assert digests == frozenset(digest(n) for n in names)
    assert digests == {digest(t) for t in ("label-one", "zorbaxhost", "quuxrepo")}
    assert (skipped, found) == (0, 0)


def test_history_finds_term_in_annotated_tag_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "a.txt").write_text("ok\n", encoding="utf-8")
    commit(repo, "one")
    git(repo, "tag", "-a", "v1", "-m", f"release\nfor {TERM.upper()}")
    git(repo, "tag", "light")
    hashes = write_hashes(tmp_path, TERM)
    code, out, err = run(
        capsys, "--root", str(repo), "--hashes", str(hashes), "--history", "HEAD"
    )
    assert code == 2
    assert f"tag:v1:2: host term (sha256 {digest(TERM)[:12]})" in out.splitlines()
    assert TERM not in (out + err).casefold()


def test_history_finds_term_in_file_path_and_prints_no_name(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "docs").mkdir()
    (repo / "docs" / f"notes-{TERM}.txt").write_text("ok\n", encoding="utf-8")
    (repo / "clean.txt").write_text("ok\n", encoding="utf-8")
    sha = commit(repo, "add")
    hashes = write_hashes(tmp_path, TERM)
    code, out, err = run(
        capsys, "--root", str(repo), "--hashes", str(hashes), "--history", "HEAD"
    )
    assert code == 2
    expected = f"{sha}:docs/notes-<host-term>.txt:path:1: host term (sha256 {digest(TERM)[:12]})"
    assert out.splitlines()[0] == expected
    assert TERM not in (out + err).casefold()
    assert "clean.txt:path" not in out


def test_history_paths_of_several_commits_keep_their_commit(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = make_repo(tmp_path)
    (repo / "a.txt").write_text("ok\n", encoding="utf-8")
    commit(repo, "one")
    (repo / f"{TERM}.txt").write_text("ok\n", encoding="utf-8")
    second = commit(repo, "two")
    hashes = write_hashes(tmp_path, TERM)
    _, out, _ = run(
        capsys, "--root", str(repo), "--hashes", str(hashes), "--history", "HEAD"
    )
    assert out.splitlines()[0].startswith(f"{second}:<host-term>.txt:path:1:")
