"""Tests for scripts/check_changelog_tags.py (KI-056-8)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_changelog_tags as cct
import sync_agents_pin

TAGS = ["v4.38.0", "v4.37.0", "v3.4.0", "v3.5.2"]
GAPS = ["v3.4.0", "v3.5.2"]
CLEAN = "# Changelog\n\n## [Unreleased]\n\n## [4.38.0] - x\n- a\n\n## [4.37.0] - y\n- b\n"


def test_clean_pass() -> None:
    assert cct.check(TAGS, CLEAN) == []


def test_deleted_header_fused_into_bullet() -> None:
    text = CLEAN.replace("## [4.38.0] - x\n- a", "- a")
    text = text.replace("- a", "- a ## [4.38.0] - x")
    errors = cct.check(TAGS, text)
    assert len(errors) == 1
    assert "v4.38.0" in errors[0]


def test_out_of_order() -> None:
    text = "## [4.37.0]\n\n## [4.38.0]\n"
    errors = cct.check(["v4.37.0", "v4.38.0", *GAPS], text)
    assert errors and "header order" in errors[0]


def test_numeric_order() -> None:
    tags = ["v4.9.0", "v4.10.0", *GAPS]
    assert cct.check(tags, "## [4.10.0]\n\n## [4.9.0]\n") == []
    assert cct.check(tags, "## [4.9.0]\n\n## [4.10.0]\n") != []


def test_duplicate_header_is_not_descending() -> None:
    assert cct.check(["v1.0.0", *GAPS], "## [1.0.0]\n## [1.0.0]\n") != []


def test_gap_entry_skipped() -> None:
    assert "v3.4.0" in cct.HISTORICAL_GAPS
    assert cct.check_presence(cct.parse_tags(["v3.4.0", "v3.5.2"]), set()) == []


def test_stale_gap_entry_no_tag() -> None:
    errors = cct.check_presence(cct.parse_tags([]), set())
    assert any("no longer a tag" in e for e in errors)


def test_stale_gap_entry_has_header() -> None:
    errors = cct.check_presence(cct.parse_tags(["v3.4.0", "v3.5.2"]), {(3, 4, 0), (3, 5, 2)})
    assert sum("now has its header" in e for e in errors) == 2


def test_non_semver_tags_ignored() -> None:
    tags = ["v4.38.0", "v4.37.0", "v3.4.0", "v3.5.2", "v5.0", "release-1", "v1.2.3-rc1"]
    assert cct.check(tags, CLEAN) == []


def test_missing_changelog_exits_2(tmp_path: Path) -> None:
    assert cct.main(["--changelog", str(tmp_path / "absent.md")]) == 2


def test_zero_tags_good_order_skips_presence() -> None:
    assert cct.check([], CLEAN) == []
    assert cct.check(["v5.0", "release-1"], CLEAN) == []
    assert cct.NO_TAGS_NOTICE.startswith("no semver tags visible")


@pytest.fixture
def empty_register(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the register check at a file with no rows (`raising` off for the base)."""
    path = tmp_path / "register.md"
    path.write_text("# Register\n", encoding="utf-8")
    monkeypatch.setattr(cct, "REGISTER", path, raising=False)
    return path


@pytest.mark.usefixtures("empty_register")
def test_zero_tags_bad_order_exits_2(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cct, "read_git_tags", list)
    bad = tmp_path / "CHANGELOG.md"
    bad.write_text("## [4.37.0]\n\n## [4.38.0]\n", encoding="utf-8")
    assert cct.main(["--changelog", str(bad)]) == 2
    good = tmp_path / "good.md"
    good.write_text(CLEAN, encoding="utf-8")
    assert cct.main(["--changelog", str(good)]) == 0


@pytest.mark.usefixtures("empty_register")
def test_relative_changelog_resolves_from_invocation_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """QA1-8: `--changelog` is read from the caller's directory, not the framework root."""
    monkeypatch.setattr(cct, "read_git_tags", list)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "good.md").write_text(CLEAN, encoding="utf-8")
    assert cct.main(["--changelog", "good.md"]) == 0


def test_notice_printed_on_stderr(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(cct, "read_git_tags", list)
    good = tmp_path / "good.md"
    good.write_text(CLEAN, encoding="utf-8")
    cct.main(["--changelog", str(good)])
    assert cct.NO_TAGS_NOTICE in capsys.readouterr().err


def test_real_repo() -> None:
    assert cct.main([]) == 0


@pytest.mark.parametrize("version", [(4, 10, 0)])
def test_fmt(version: tuple[int, int, int]) -> None:
    assert cct.fmt(version) == "4.10.0"


GIT_ENV = ["-c", "user.email=t@example.com", "-c", "user.name=t"]


def make_repo(root: Path) -> str:
    """Create a one-commit git repo in `root` and return its commit SHA."""
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(
        ["git", "-C", str(root), *GIT_ENV, "commit", "-q", "--allow-empty", "-m", "x"],
        check=True,
    )
    out = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    )
    return out.stdout.strip()


BAD = "deadbee1"


def ledger(unreleased: str = "", v444: str = "", v443: str = "") -> str:
    return (
        f"## [Unreleased]\n- {unreleased}\n\n## [4.44.0] - 2026-12-20\n- {v444}\n\n"
        f"## [4.43.0] - 2026-12-13\n- {v443}\n"
    )


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    sha = make_repo(tmp_path / "r")
    monkeypatch.chdir(tmp_path / "r")
    return sha


def test_citation_resolvable_in_unreleased(repo: str) -> None:
    assert cct.check_citations(ledger(unreleased=f"fix `{repo[:8]}`")) == []


def test_citation_unresolvable_in_unreleased(repo: str) -> None:
    errors = cct.check_citations(ledger(unreleased=f"fix `{BAD}`"))
    assert errors == [f"SHA {BAD} cited in [Unreleased] does not resolve to a commit"]


def test_citation_unresolvable_in_4_44_0(repo: str) -> None:
    errors = cct.check_citations(ledger(v444=f"fix `{BAD}`"))
    assert errors == [f"SHA {BAD} cited in [4.44.0] does not resolve to a commit"]


def test_citation_unresolvable_in_older_section_ignored(repo: str) -> None:
    assert cct.check_citations(ledger(v443=f"orphaned `{BAD}`")) == []


def test_non_sha_tokens_not_citations() -> None:
    text = ledger(
        unreleased="`4.44.0` `2026-12-13` `20261213` #104 `GHSA-abcd-1234` `defaced` "
        "`abcdef` `deadbee1x` `DEADBEE1`"
    )
    assert cct.cited_shas(text)["Unreleased"] == ["20261213"]


def test_sha_forms_recognized() -> None:
    text = ledger(unreleased="`ee672119` `ee672119` `" + "a1" * 20 + "`")
    assert cct.cited_shas(text)["Unreleased"] == ["ee672119", "a1" * 20]


def test_shallow_clone_exits_2(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(cct, "read_git_tags", list)
    real = cct.run_git

    def fake(args: list[str]) -> subprocess.CompletedProcess[str]:
        if args[0] == "rev-parse":
            return subprocess.CompletedProcess(args, 0, "true\n", "")
        return real(args)

    monkeypatch.setattr(cct, "run_git", fake)
    good = tmp_path / "good.md"
    good.write_text(CLEAN, encoding="utf-8")
    assert cct.main(["--changelog", str(good)]) == 2
    assert "shallow clone" in capsys.readouterr().err


def test_git_failure_exits_2(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cct, "read_git_tags", list)

    def fail(args: list[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(args, 128, "", "fatal")

    monkeypatch.setattr(cct, "run_git", fail)
    good = tmp_path / "good.md"
    good.write_text(CLEAN, encoding="utf-8")
    assert cct.main(["--changelog", str(good)]) == 2


def run_on(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str) -> int:
    """Run `main` on `text` as the CHANGELOG, with no tags."""
    monkeypatch.setattr(cct, "read_git_tags", list)
    path = tmp_path / "CHANGELOG.md"
    path.write_text(text, encoding="utf-8")
    return cct.main(["--changelog", str(path)])


@pytest.mark.parametrize(
    "bad", ["host:`H-X-1`", "host: H-X-1", "host:", "host:<id>", "(host:-x)", "host:\nH-X-1"]
)
def test_unreadable_citation_in_unreleased_exits_2(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    empty_register: Path,
    bad: str,
) -> None:
    assert run_on(tmp_path, monkeypatch, ledger(unreleased=f"fix {bad}")) == 2
    assert "line 2 [Unreleased]" in capsys.readouterr().err


@pytest.mark.parametrize("fine", ["host:H-X-1", "host:H-X-1.", "localhost: up", "Host: text", "x-host: y"]
)
def test_readable_or_unrelated_text_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, empty_register: Path, fine: str
) -> None:
    assert run_on(tmp_path, monkeypatch, ledger(unreleased=fine)) == 0


def test_sealed_sections_keep_the_old_form(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, empty_register: Path
) -> None:
    text = ledger(v444="host:`H-X-1`", v443="host: H-X-2")
    assert run_on(tmp_path, monkeypatch, text) == 0


def row(first: str, last: str) -> str:
    return rf"| {first} | `a \| b` | x \| Fixed in no | {last} |"


@pytest.mark.parametrize(
    ("cited", "code"),
    [
        ("", 2),
        ("host:`S1-N2`", 2),
        ("host:S1-N2-R", 2),
        ("host:S1-N", 2),
        ("host:S1-N2.", 2),
        ("host:S1-N2", 0),
        ("(host:S1-N2).", 0),
    ],
)
def test_fixed_row_needs_a_readable_citation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    empty_register: Path,
    cited: str,
    code: int,
) -> None:
    empty_register.write_text(row("`S1-N2`", "Fixed in `abc1234`"), encoding="utf-8")
    assert run_on(tmp_path, monkeypatch, ledger(v443=cited)) == code


@pytest.mark.parametrize("last", ["Accepted; not Fixed in yet", "Deferred"])
def test_other_last_cells_need_no_citation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, empty_register: Path, last: str
) -> None:
    empty_register.write_text(row("`S1-N2`", last), encoding="utf-8")
    assert run_on(tmp_path, monkeypatch, ledger()) == 0


@pytest.mark.parametrize(
    "table", ["| `A-1` | Fixed in x |", "  | `A-1` | a | b | c | d | e | Fixed in x"]
)
def test_fixed_rows_any_column_count(table: str) -> None:
    assert cct.fixed_rows(f"intro\n{table}\n") == [(2, "A-1")]


def test_fixed_in_outside_the_last_cell_is_not_a_fixed_row() -> None:
    assert cct.fixed_rows("| A-1 | Fixed in x | Deferred |") == []


def test_escaped_pipe_in_the_last_cell_does_not_split_it() -> None:
    table = r"| A-1 | Fixed in `x` (a \| b) |"
    assert cct.fixed_rows(table) == [(1, "A-1")]


@pytest.mark.parametrize("first", ["", "`A-1` / `B-2`", "**A-1**"])
def test_fixed_row_without_one_id_is_reported(first: str) -> None:
    errors = cct.check_register("host:A-1 host:B-2", f"| {first} | Fixed in x |")
    assert len(errors) == 1 and "is not one id" in errors[0]


@pytest.mark.parametrize("content", [None, b"\xff\xfe|"])
def test_missing_or_undecodable_register_exits_2(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    empty_register: Path,
    content: bytes | None,
) -> None:
    empty_register.unlink()
    if content is not None:
        empty_register.write_bytes(content)
    assert run_on(tmp_path, monkeypatch, ledger()) == 2


def test_citation_pattern_is_the_one_the_host_reads() -> None:
    assert cct.HOST_CITATION is sync_agents_pin.HOST_CITATION


def test_real_register_rows_are_all_cited() -> None:
    root = Path(__file__).resolve().parent.parent
    register = (root / cct.REGISTER).read_text(encoding="utf-8")
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    assert len(cct.fixed_rows(register)) >= 10
    assert cct.check_register(changelog, register) == []
    assert cct.check_readable_citations(changelog) == []
