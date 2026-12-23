"""Tests for `.github/workflows/release.yml` (Sprint 062 unit G-09).

The whole workflow must equal the reviewed copy below. The version and body
steps are also run with `bash` on temporary changelogs. The signing, push and
Release steps are not run by any test.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import release_preflight

WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"

OLDER = "## [1.2.2]\n\n- Old.\n"
SECTION = "### Fixed\n\n- Change.\n\n"
VALID = f"# Ledger\n\n## [Unreleased]\n\n## [1.2.3] - 2026-01-02\n\n{SECTION}{OLDER}"

BAD_HEADINGS = [
    "## [v1.3.0]",
    "## [1.3]",
    "## [1.3.0.1]",
    "## [1.3.0-rc1]",
    "## [01.3.0]",
    "## [1.3.0]suffix",
    "## [1.3.0]]",
    "## [1.3.\u0663]",
    "## [1.3.0",
    "## [Unreleased] - soon",
    "## [Unreleased] ",
    "## [1.3.0\n1.4.0]",
    "## [1.3.0\\n1.4.0]",
]

REVIEWED = r"""# Signs and publishes a nucleus release (Sprint 062 G-09, ADR-0040, plan D7-D9).
# The release job holds the signing and deploy keys, so it takes no input and no
# job output, runs no code from the checkout and reads its files only as data.
# tests/test_release_workflow.py pins this whole file to a reviewed copy.
#
# invoked_by: workflows/deployment_workflow.md
name: release

on: workflow_dispatch

permissions: {}

concurrency:
  group: release
  cancel-in-progress: false

defaults:
  run:
    # `bash` named explicitly runs with -eo pipefail; the implicit shell has no pipefail.
    shell: bash

jobs:
  # No environment and no secrets: this job only passes or fails.
  preflight:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false

      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5
        with:
          python-version: "3.12"

      - name: Preflight
        run: python3 scripts/release_preflight.py --commit "$GITHUB_SHA"

  release:
    needs: preflight
    runs-on: ubuntu-latest
    timeout-minutes: 10
    environment: release
    permissions:
      contents: write
    steps:
      # A tag push from a shallow clone can be rejected; full history also brings the tags.
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
          fetch-depth: 0

      # Both parsing steps run before any key is on disk. They never echo changelog
      # text: a log line that starts with `::` is a workflow command.
      - name: Version
        id: version
        run: |
          export LC_ALL=C
          if [ ! -f CHANGELOG.md ] || [ -L CHANGELOG.md ]; then
            echo "error: CHANGELOG.md is missing or not a regular file" >&2
            exit 1
          fi
          # Same rules as release_version in scripts/release_preflight.py.
          if ! version="$(awk '
            NR == 1 { sub(/^\357\273\277/, "") }
            { sub(/\r+$/, "") }
            index($0, "## [") != 1 || $0 == "## [Unreleased]" { next }
            {
              if ($0 !~ /^## \[(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\]([[:space:]].*)?$/) exit 1
              sub(/^## \[/, "")
              sub(/\].*/, "")
              print
              found = 1
              exit 0
            }
            END { if (!found) exit 1 }
          ' CHANGELOG.md)"; then
            echo "error: the first version heading of CHANGELOG.md is not a complete X.Y.Z" >&2
            exit 1
          fi
          full='^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$'
          if [[ ! "$version" =~ $full ]]; then
            echo "error: the version read from CHANGELOG.md is not X.Y.Z" >&2
            exit 1
          fi
          printf 'version=%s\n' "$version" >> "$GITHUB_OUTPUT"

      - name: Body
        id: body
        env:
          VERSION: ${{ steps.version.outputs.version }}
        run: |
          export LC_ALL=C
          if [ ! -f CHANGELOG.md ] || [ -L CHANGELOG.md ]; then
            echo "error: CHANGELOG.md is missing or not a regular file" >&2
            exit 1
          fi
          if ! awk '
            NR == 1 { sub(/^\357\273\277/, "") }
            { line = $0; sub(/\r+$/, "", line) }
            inside && index(line, "## [") == 1 { exit }
            inside {
              if (line ~ /[^[:space:]]/) text = 1
              if (text) print
              next
            }
            index(line, "## [") == 1 && line != "## [Unreleased]" {
              heading = "## [" ENVIRON["VERSION"] "]"
              rest = substr(line, length(heading) + 1)
              if (index(line, heading) != 1 || (rest != "" && rest !~ /^[[:space:]]/)) exit
              inside = 1
            }
            END { exit !text }
          ' CHANGELOG.md > "$RUNNER_TEMP/release-body.md"; then
            echo "error: no text under the CHANGELOG.md heading of the version to release" >&2
            exit 1
          fi

      - name: Sign
        env:
          VERSION: ${{ steps.version.outputs.version }}
          SIGNING_KEY: ${{ secrets.RELEASE_SIGNING_KEY }}
        run: |
          if [ -z "$SIGNING_KEY" ]; then
            echo "error: the secret RELEASE_SIGNING_KEY is empty" >&2
            exit 1
          fi
          umask 077
          key_dir="$RUNNER_TEMP/signing-key"
          trap 'rm -rf "$RUNNER_TEMP/signing-key"' EXIT
          mkdir "$key_dir"
          printf '%s\n' "$SIGNING_KEY" > "$key_dir/key"
          git -c gpg.format=ssh -c user.signingkey="$key_dir/key" \
            -c user.name=agents-broker -c user.email=agents-broker \
            tag -s -m "Release v$VERSION" "v$VERSION" "$GITHUB_SHA"
          git -c gpg.format=ssh -c gpg.ssh.allowedSignersFile=config/allowed_signers \
            verify-tag "v$VERSION"
          tagged="$(git rev-parse --verify "v$VERSION^{commit}")"
          if [ "$tagged" != "$GITHUB_SHA" ]; then
            echo "error: the tag does not point at the commit of this run" >&2
            exit 1
          fi

      - name: Push
        env:
          VERSION: ${{ steps.version.outputs.version }}
          DEPLOY_KEY: ${{ secrets.RELEASE_DEPLOY_KEY }}
        run: |
          if [ -z "$DEPLOY_KEY" ]; then
            echo "error: the secret RELEASE_DEPLOY_KEY is empty" >&2
            exit 1
          fi
          umask 077
          key_dir="$RUNNER_TEMP/deploy-key"
          trap 'rm -rf "$RUNNER_TEMP/deploy-key"' EXIT
          mkdir "$key_dir"
          printf '%s\n' "$DEPLOY_KEY" > "$key_dir/key"
          # GitHub's published ed25519 host key (https://api.github.com/meta).
          printf '%s %s %s\n' github.com ssh-ed25519 \
            AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl \
            > "$key_dir/known_hosts"
          ssh_options="-F /dev/null -i $key_dir/key -o IdentitiesOnly=yes -o IdentityAgent=none"
          ssh_options="$ssh_options -o StrictHostKeyChecking=yes -o GlobalKnownHostsFile=/dev/null"
          export GIT_SSH_COMMAND="ssh $ssh_options -o UserKnownHostsFile=$key_dir/known_hosts"
          git push "git@github.com:$GITHUB_REPOSITORY.git" "refs/tags/v$VERSION:refs/tags/v$VERSION"

      # In case a trap did not run.
      - name: Remove keys
        if: always()
        run: rm -rf "$RUNNER_TEMP/signing-key" "$RUNNER_TEMP/deploy-key"

      # --verify-tag: fail instead of creating a tag that is not on the remote.
      - name: Release
        env:
          VERSION: ${{ steps.version.outputs.version }}
          GH_TOKEN: ${{ github.token }}
        run: |
          gh release create "v$VERSION" --repo "$GITHUB_REPOSITORY" --verify-tag \
            --title "v$VERSION" --notes-file "$RUNNER_TEMP/release-body.md"
"""


def test_workflow_equals_reviewed_copy() -> None:
    assert WORKFLOW.read_bytes().decode("utf-8") == REVIEWED, (
        "release.yml differs from its reviewed copy. The signing job receives the "
        "signing and deploy keys, so review this change before updating REVIEWED."
    )


def step_script(step_id: str) -> str:
    """Return the `run:` text of the release step with this id."""
    steps = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]["release"]["steps"]
    return next(step["run"] for step in steps if step.get("id") == step_id)


def run_step(work: Path, step_id: str, **env: str) -> subprocess.CompletedProcess[str]:
    """Run one step with `bash` in `work`, as the runner would."""
    script = work / f"{step_id}.sh"
    script.write_text(step_script(step_id), encoding="utf-8")
    return subprocess.run(
        ["bash", "--noprofile", "--norc", "-eo", "pipefail", str(script)],
        cwd=work,
        env={
            "PATH": os.environ["PATH"],
            "GITHUB_OUTPUT": str(work / "output"),
            "RUNNER_TEMP": str(work),
            **env,
        },
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def make_work(tmp_path: Path, changelog: str) -> Path:
    """Write the changelog byte for byte and an empty output file."""
    (tmp_path / "CHANGELOG.md").write_bytes(changelog.encode("utf-8"))
    (tmp_path / "output").write_bytes(b"")
    return tmp_path


def body_of(work: Path) -> str:
    """Return the body file as written, without newline translation."""
    return (work / "release-body.md").read_bytes().decode("utf-8")


def test_sealed_version_and_its_body(tmp_path: Path) -> None:
    work = make_work(tmp_path, VALID)

    version = run_step(work, "version")
    body = run_step(work, "body", VERSION="1.2.3")

    assert version.returncode == 0, version.stderr
    assert (work / "output").read_bytes() == b"version=1.2.3\n"
    assert body.returncode == 0, body.stderr
    assert body_of(work) == SECTION


@pytest.mark.parametrize(
    "changelog",
    [f"## [Unreleased]\n\n{heading}\n\n- New.\n\n{VALID}" for heading in BAD_HEADINGS]
    + ["", "# Ledger\n\n## [Unreleased]\n\n- Pending.\n"],
)
def test_no_valid_first_version(tmp_path: Path, changelog: str) -> None:
    work = make_work(tmp_path, changelog)

    version = run_step(work, "version")
    body = run_step(work, "body", VERSION="1.2.3")

    assert version.returncode != 0
    assert (work / "output").read_bytes() == b""
    assert body.returncode != 0
    assert "::" not in version.stdout + version.stderr + body.stdout + body.stderr


@pytest.mark.parametrize("tail", ["", "\n\n   \n\t\n", f"\r\n\r\n{OLDER}", f"\n{OLDER}"])
def test_empty_section_fails_the_body_step(tmp_path: Path, tail: str) -> None:
    work = make_work(tmp_path, f"## [1.2.3] - 2026-01-02{tail}")

    assert run_step(work, "body", VERSION="1.2.3").returncode != 0


@pytest.mark.parametrize("received", ["1.2.2", "1.2", "1.2.30", "", "1\\.2.3"])
def test_body_step_rejects_another_version(tmp_path: Path, received: str) -> None:
    work = make_work(tmp_path, VALID)

    assert run_step(work, "body", VERSION=received).returncode != 0


@pytest.mark.parametrize("kind", ["missing", "symlink", "directory"])
@pytest.mark.parametrize("step_id", ["version", "body"])
def test_changelog_not_a_regular_file(tmp_path: Path, step_id: str, kind: str) -> None:
    work = make_work(tmp_path, VALID)
    path = work / "CHANGELOG.md"
    path.unlink()
    if kind == "symlink":
        (work / "elsewhere.md").write_text(VALID, encoding="utf-8")
        path.symlink_to(work / "elsewhere.md")
    if kind == "directory":
        path.mkdir()

    result = run_step(work, step_id, VERSION="1.2.3")

    assert result.returncode != 0
    assert (work / "output").read_bytes() == b""


def test_hostile_text_is_data(tmp_path: Path) -> None:
    section = (
        "::error::injected\n"
        "  ::add-mask::x\n"
        "$(touch pwned) `touch pwned` ${HOME} \"quoted\" 'single' \\n %s\n"
        "-n\n"
        "### [9.9.9] is not a `## [` line\n"
        "\n"
    )
    work = make_work(tmp_path, f"## [1.2.3] $(touch pwned)\n\n{section}{OLDER}")

    results = [run_step(work, "version"), run_step(work, "body", VERSION="1.2.3")]

    assert [result.returncode for result in results] == [0, 0]
    assert body_of(work) == section
    assert [result.stdout + result.stderr for result in results] == ["", ""]
    assert not (work / "pwned").exists()


def preflight_version(changelog: str) -> str | None:
    """Return what `release_preflight` reads from these bytes, or None."""
    try:
        return release_preflight.release_version(changelog.encode("utf-8").decode("utf-8-sig"))
    except release_preflight.PreflightError:
        return None


@pytest.mark.parametrize(
    "changelog",
    [
        VALID,
        "\ufeff" + VALID,
        "\ufeff## [1.2.3]\n\n- Change.\n",
        VALID.replace("\n", "\r\n"),
        VALID.replace("\n", "\r\r\n"),
        "## [0.0.0]\n\n- Change.\n",
        "## [10.20.30]\t- soon\n\n- Change.\n",
        "## [1.2.3] \n\n- Change.\n",
        "## [1.2.3]\n- Change.",
        " ## [9.9.9]\n##  [8.8.8]\n\ufeff## [7.7.7]\n" + VALID,
        "# Ledger\n",
    ]
    + [f"{heading}\n\n- New.\n\n{VALID}" for heading in BAD_HEADINGS],
)
def test_version_step_agrees_with_preflight(tmp_path: Path, changelog: str) -> None:
    work = make_work(tmp_path, changelog)

    result = run_step(work, "version")

    expected = preflight_version(changelog)
    output = (work / "output").read_bytes().decode("utf-8")
    assert (result.returncode == 0) == (expected is not None), result.stderr
    assert output == ("" if expected is None else f"version={expected}\n")
