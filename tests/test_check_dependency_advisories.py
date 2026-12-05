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


class GhResponse(FakeResponse):
    """GitHub response body with headers."""

    def __init__(self, body: object, link: str = "") -> None:
        super().__init__(json.dumps(body).encode())
        self.headers = {"Link": link} if link else {}


def _adv(ghsa: str, package: str) -> dict[str, object]:
    return {"ghsa_id": ghsa, "vulnerabilities": [{"package": {"name": package}}]}


def _fallback(github: object, calls: list[str] | None = None) -> object:
    """Build a urlopen stub: OSV is down, GitHub answers `github(url)`."""

    def opener(request: object, timeout: float = 0) -> GhResponse:
        url = request.full_url  # type: ignore[attr-defined]
        if "osv.dev" in url:
            raise urllib.error.URLError("refused")
        if calls is not None:
            calls.append(url)
        result = github(url)  # type: ignore[operator]
        if isinstance(result, Exception):
            raise result
        return result  # type: ignore[no-any-return]

    return opener


def _run_gh(tmp_path: Path, text: str, github: object, calls: list[str] | None = None) -> int:
    with mock.patch("urllib.request.urlopen", side_effect=_fallback(github, calls)):
        return cda.main(["--check", "--root", str(_root(tmp_path, text))])


def test_fallback_advisory_is_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = _run_gh(
        tmp_path, "graphifyy==0.8.30\n", lambda u: GhResponse([_adv("GHSA-pcc4-rvhr-2pr8", "graphifyy")])
    )
    out = capsys.readouterr().out
    assert code == 2
    assert "GHSA-pcc4-rvhr-2pr8" in out
    assert "source: github-advisories (fallback: OSV unreachable: <urlopen error refused>)" in out


def test_fallback_clean_is_zero(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _run_gh(tmp_path, "alpha==1.0\n", lambda u: GhResponse([])) == 0
    out = capsys.readouterr().out
    assert "source: github-advisories" in out
    assert "github requests: 1 (entries per request: 1)" in out


def test_osv_source_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    with mock.patch("urllib.request.urlopen", return_value=_answer({"results": [{}, {}, {}]})):
        cda.main(["--check", "--root", str(_root(tmp_path))])
    assert "source: osv" in capsys.readouterr().out


def test_both_fail_is_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _run_gh(tmp_path, "alpha==1.0\n", lambda u: urllib.error.URLError("gh down")) == 2
    err = capsys.readouterr().err
    assert "OSV request failed" in err
    assert "gh down" in err


def test_link_next_page_followed(tmp_path: Path) -> None:
    calls: list[str] = []
    page2 = "https://api.github.com/advisories?page=2"

    def github(url: str) -> GhResponse:
        if "page=2" in url:
            return GhResponse([_adv("GHSA-2", "alpha")])
        return GhResponse([], f'<{page2}>; rel="next", <{page2}>; rel="last"')

    assert _run_gh(tmp_path, "alpha==1.0\n", github, calls) == 2
    assert len(calls) == 2


def test_only_lowercase_spelling_matches(tmp_path: Path) -> None:
    assert _run_gh(tmp_path, "PyYAML==5.3\n", lambda u: GhResponse([_adv("GHSA-6757-jp84-gxfx", "pyyaml")])) == 2


def test_both_spellings_in_affects(tmp_path: Path) -> None:
    calls: list[str] = []
    _run_gh(tmp_path, "PyYAML==5.3\n", lambda u: GhResponse([]), calls)
    assert "PyYAML%405.3%2Cpyyaml%405.3" in calls[0]


def test_huggingface_names_match_as_one(tmp_path: Path) -> None:
    assert _run_gh(tmp_path, "huggingface_hub==0.1\n", lambda u: GhResponse([_adv("GHSA-h", "huggingface-hub")])) == 2


def test_two_versions_two_requests_no_cross_flag(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    calls: list[str] = []

    def github(url: str) -> GhResponse:
        return GhResponse([_adv("GHSA-old", "alpha")] if "alpha%401.0" in url else [])

    assert _run_gh(tmp_path, "alpha==1.0\nalpha==2.0\n", github, calls) == 2
    out = capsys.readouterr().out
    assert len(calls) == 2
    assert "requirements-test.txt:1 alpha==1.0 GHSA-old" in out
    assert "alpha==2.0" not in out


def test_150_entries_two_requests(tmp_path: Path) -> None:
    calls: list[str] = []
    text = "".join(f"pkg{i}==1.0\n" for i in range(150))
    assert _run_gh(tmp_path, text, lambda u: GhResponse([]), calls) == 0
    assert len(calls) == 2


def test_deadline_is_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    clock = iter([0.0, 26.0, 26.0, 26.0])
    with mock.patch.object(cda.time, "monotonic", side_effect=lambda: next(clock)):
        assert _run_gh(tmp_path, "alpha==1.0\n", lambda u: GhResponse([])) == 2
    assert "fallback deadline" in capsys.readouterr().err


@pytest.mark.parametrize("code", [403, 429])
def test_rate_limit_is_two(tmp_path: Path, capsys: pytest.CaptureFixture[str], code: int) -> None:
    err = urllib.error.HTTPError(cda.GITHUB_URL, code, "limit", {}, None)  # type: ignore[arg-type]
    assert _run_gh(tmp_path, "alpha==1.0\n", lambda u: err) == 2
    assert "rate limited" in capsys.readouterr().err
