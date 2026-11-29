"""Tests for scripts/check_dependency_advisories.py; urlopen is always mocked."""

import io
import json
import sys
import urllib.error
from pathlib import Path
from typing import Self
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import check_dependency_advisories as cda

REQS = (
    "# comment\n"
    "--index-url https://example.invalid\n"
    "alpha==1.0 \\\n"
    "    --hash=sha256:abc \\\n"
    "    --hash=sha256:def\n"
    'beta==2.1.0 ; python_version < "3.11"\n'
    "gamma[extra]==3.0  # trailing\n"
    "delta>=1.0\n"
)


class FakeResponse(io.BytesIO):
    """Context-manager response body."""

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


def _root(tmp_path: Path, text: str = REQS) -> Path:
    (tmp_path / "requirements-test.txt").write_text(text, encoding="utf-8")
    return tmp_path


def _answer(body: object) -> FakeResponse:
    raw = body if isinstance(body, bytes) else json.dumps(body).encode()
    return FakeResponse(raw)


def test_parse_ignores_noise(tmp_path: Path) -> None:
    pins = cda.parse_requirements(_root(tmp_path) / "requirements-test.txt", "requirements-test.txt")
    assert [(p.name, p.version, p.line) for p in pins] == [
        ("alpha", "1.0", 3),
        ("beta", "2.1.0", 6),
        ("gamma", "3.0", 7),
    ]


def test_clean_is_zero(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    body: dict[str, list[dict[str, str]]] = {"results": [{}, {}, {}]}
    with mock.patch("urllib.request.urlopen", return_value=_answer(body)):
        assert cda.main(["--check", "--root", str(_root(tmp_path))]) == 0
    assert "3 pins" in capsys.readouterr().out


def test_vuln_is_two_and_prints_id(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    body = {"results": [{}, {"vulns": [{"id": "GHSA-xxxx"}, {"id": "PYSEC-1"}]}, {}]}
    with mock.patch("urllib.request.urlopen", return_value=_answer(body)):
        assert cda.main(["--check", "--root", str(_root(tmp_path))]) == 2
    out = capsys.readouterr().out
    assert "requirements-test.txt:6 beta==2.1.0 GHSA-xxxx PYSEC-1" in out


def test_urlerror_is_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("down")):
        assert cda.main(["--check", "--root", str(_root(tmp_path))]) == 2
    assert "OSV request failed" in capsys.readouterr().err


def test_malformed_json_is_two(tmp_path: Path) -> None:
    with mock.patch("urllib.request.urlopen", return_value=_answer(b"not json")):
        assert cda.main(["--check", "--root", str(_root(tmp_path))]) == 2


def test_wrong_length_is_two(tmp_path: Path) -> None:
    with mock.patch("urllib.request.urlopen", return_value=_answer({"results": [{}]})):
        assert cda.main(["--check", "--root", str(_root(tmp_path))]) == 2


def test_no_pins_is_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = _root(tmp_path, "# only a comment\n")
    with mock.patch("urllib.request.urlopen") as opened:
        assert cda.main(["--check", "--root", str(root)]) == 2
    opened.assert_not_called()
    assert "no exact pin" in capsys.readouterr().err


def test_unexpected_exception_is_two(tmp_path: Path) -> None:
    with mock.patch.object(cda, "run", side_effect=RuntimeError("boom")):
        assert cda.main(["--check", "--root", str(tmp_path)]) == 2
