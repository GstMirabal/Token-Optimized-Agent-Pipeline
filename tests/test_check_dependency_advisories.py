"""Tests for scripts/check_dependency_advisories.py; urlopen is always mocked."""

import datetime
import io
import json
import os
import ssl
import subprocess
import sys
import types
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

    def opener(request: object, timeout: float = 0, context: object = None) -> GhResponse:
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


# CA source (Y-01, D27): simulated paths, environment and certifi; no network.

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_dependency_advisories.py"


def _paths(cafile: Path | None, capath: Path | None) -> types.SimpleNamespace:
    return types.SimpleNamespace(
        cafile=str(cafile) if cafile else None, capath=str(capath) if capath else None
    )


@pytest.fixture
def clean_env(monkeypatch: pytest.MonkeyPatch) -> pytest.MonkeyPatch:
    monkeypatch.delenv("SSL_CERT_FILE", raising=False)
    monkeypatch.delenv("SSL_CERT_DIR", raising=False)
    return monkeypatch


def _fake_certifi(monkeypatch: pytest.MonkeyPatch, bundle: str = "/fake/cacert.pem") -> None:
    module = types.ModuleType("certifi")
    module.where = lambda: bundle  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "certifi", module)


def _no_certifi(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "certifi", None)  # the import raises ImportError


@pytest.mark.parametrize("name", ["SSL_CERT_FILE", "SSL_CERT_DIR"])
def test_env_variable_selects_env(clean_env: pytest.MonkeyPatch, name: str) -> None:
    clean_env.setenv(name, "/anywhere")
    assert cda.select_ca_source() == "env"
    assert cda.build_context("env") is None


def test_existing_cafile_is_system(clean_env: pytest.MonkeyPatch, tmp_path: Path) -> None:
    bundle = tmp_path / "cert.pem"
    bundle.write_text("x", encoding="utf-8")
    clean_env.setattr(cda.ssl, "get_default_verify_paths", lambda: _paths(bundle, None))
    assert cda.select_ca_source() == "system"


def test_capath_with_entries_is_system(clean_env: pytest.MonkeyPatch, tmp_path: Path) -> None:
    capath = tmp_path / "certs"
    capath.mkdir()
    (capath / "abc.0").write_text("x", encoding="utf-8")
    clean_env.setattr(cda.ssl, "get_default_verify_paths", lambda: _paths(tmp_path / "none.pem", capath))
    assert cda.select_ca_source() == "system"


def test_empty_capath_falls_to_certifi(clean_env: pytest.MonkeyPatch, tmp_path: Path) -> None:
    capath = tmp_path / "certs"
    capath.mkdir()
    clean_env.setattr(cda.ssl, "get_default_verify_paths", lambda: _paths(tmp_path / "none.pem", capath))
    _fake_certifi(clean_env)
    assert cda.select_ca_source() == "certifi"


def test_certifi_context_carries_its_cafile(clean_env: pytest.MonkeyPatch) -> None:
    clean_env.setattr(cda.ssl, "get_default_verify_paths", lambda: _paths(None, None))
    _fake_certifi(clean_env, "/fake/cacert.pem")
    seen: dict[str, object] = {}

    def create(**kwargs: object) -> str:
        seen.update(kwargs)
        return "ctx"

    clean_env.setattr(cda.ssl, "create_default_context", create)
    assert cda.select_ca_source() == "certifi"
    assert cda.build_context("certifi") == "ctx"
    assert seen == {"cafile": "/fake/cacert.pem"}


def test_no_store_no_certifi_is_none(clean_env: pytest.MonkeyPatch) -> None:
    clean_env.setattr(cda.ssl, "get_default_verify_paths", lambda: _paths(None, None))
    _no_certifi(clean_env)
    assert cda.select_ca_source() == "none"
    assert cda.build_context("none") is None


def test_none_names_the_reason_on_tls_error(
    clean_env: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    clean_env.setattr(cda.ssl, "get_default_verify_paths", lambda: _paths(None, None))
    _no_certifi(clean_env)
    error = urllib.error.URLError(ssl.SSLCertVerificationError("unable to get local issuer"))

    def refuse(*args: object, **kwargs: object) -> None:
        raise error

    clean_env.setattr(cda.urllib.request, "urlopen", refuse)
    assert cda.main(["--check", "--root", str(_root(tmp_path))]) == 2
    captured = capsys.readouterr()
    assert captured.out.splitlines()[0] == "ca: none"
    assert cda.NO_CA_HINT in captured.err


def test_verification_is_never_disabled() -> None:
    text = SCRIPT.read_text(encoding="utf-8")
    assert "CERT_NONE" not in text
    assert "check_hostname" not in text


def test_failing_run_prints_ca_first_in_merged_output(tmp_path: Path) -> None:
    """Subprocess with stdout and stderr merged; urlopen fails through a sitecustomize."""
    hook = tmp_path / "hook"
    hook.mkdir()
    (hook / "sitecustomize.py").write_text(
        "import urllib.error\n"
        "import urllib.request\n"
        "def _down(*a, **k):\n"
        "    raise urllib.error.URLError('stubbed: no network')\n"
        "urllib.request.urlopen = _down\n",
        encoding="utf-8",
    )
    root = tmp_path / "root"
    root.mkdir()
    _root(root, "alpha==1.0\n")
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--check", "--root", str(root)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env={**os.environ, "PYTHONPATH": str(hook)},
        text=True,
        timeout=60,
        check=False,
    )
    lines = done.stdout.splitlines()
    assert done.returncode == 2
    assert lines[0].startswith("ca: ")
    assert any(line.startswith("[FAIL]") for line in lines[1:])


TODAY = datetime.date(2026, 12, 20)
GOOD_EXC = {
    "advisory": "PYSEC-1",
    "package": "Beta",
    "version": "2.1.0",
    "justification": "not reachable from this tool",
    "expires": "2027-01-01",
}
BETA_VULN = {"results": [{}, {"vulns": [{"id": "PYSEC-1"}]}, {}]}


def _exc_run(tmp_path: Path, config: object, body: object = BETA_VULN) -> int:
    """Run `main` against OSV stubbed with `body` and an exceptions file."""
    root = _root(tmp_path)
    (root / "config").mkdir()
    text = config if isinstance(config, str) else json.dumps(config)
    (root / "config" / "advisory_exceptions.json").write_text(text, encoding="utf-8")
    with mock.patch("urllib.request.urlopen", return_value=_answer(body)):
        return cda.main(["--check", "--root", str(root)], today=TODAY)


def test_matching_exception_is_tolerated(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _exc_run(tmp_path, {"exceptions": [GOOD_EXC]}) == 0
    out = capsys.readouterr().out
    assert "accepted: requirements-test.txt:6 beta==2.1.0 PYSEC-1" in out


def test_exception_expiring_today_is_valid(tmp_path: Path) -> None:
    assert _exc_run(tmp_path, {"exceptions": [{**GOOD_EXC, "expires": "2026-12-20"}]}) == 0


def test_expired_exception_is_two(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _exc_run(tmp_path, {"exceptions": [{**GOOD_EXC, "expires": "2026-12-19"}]}) == 2
    assert "expired" in capsys.readouterr().err


@pytest.mark.parametrize("field", ["advisory", "package", "version", "justification", "expires"])
def test_missing_field_is_two(tmp_path: Path, capsys: pytest.CaptureFixture[str], field: str) -> None:
    entry = {k: v for k, v in GOOD_EXC.items() if k != field}
    assert _exc_run(tmp_path, {"exceptions": [entry]}) == 2
    assert field in capsys.readouterr().err


@pytest.mark.parametrize("value", ["", "   ", 5, None])
def test_empty_or_mistyped_justification_is_two(tmp_path: Path, value: object) -> None:
    assert _exc_run(tmp_path, {"exceptions": [{**GOOD_EXC, "justification": value}]}) == 2


@pytest.mark.parametrize("value", ["20270101", "2027-13-01", "next year"])
def test_malformed_date_is_two(tmp_path: Path, value: str) -> None:
    assert _exc_run(tmp_path, {"exceptions": [{**GOOD_EXC, "expires": value}]}) == 2


@pytest.mark.parametrize("config", ["{not json", "[]", '{"exceptions": {}}', '{"exceptions": [3]}'])
def test_malformed_file_is_two(tmp_path: Path, config: str) -> None:
    assert _exc_run(tmp_path, config) == 2


@pytest.mark.parametrize(
    "override",
    [{"advisory": "PYSEC-9"}, {"package": "alpha"}, {"version": "9.9"}],
)
def test_non_matching_exception_hides_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], override: dict[str, str]
) -> None:
    assert _exc_run(tmp_path, {"exceptions": [{**GOOD_EXC, **override}]}) == 2
    assert "beta==2.1.0 PYSEC-1" in capsys.readouterr().out


def test_partial_acceptance_still_fails(tmp_path: Path) -> None:
    body = {"results": [{}, {"vulns": [{"id": "PYSEC-1"}, {"id": "PYSEC-2"}]}, {}]}
    assert _exc_run(tmp_path, {"exceptions": [GOOD_EXC]}, body) == 2


def test_empty_exception_list_behaves_as_before(tmp_path: Path) -> None:
    first, second = tmp_path / "a", tmp_path / "b"
    first.mkdir()
    second.mkdir()
    assert _exc_run(first, {"exceptions": []}) == 2
    assert _exc_run(second, {"exceptions": []}, {"results": [{}, {}, {}]}) == 0


def test_missing_exceptions_file_means_none(tmp_path: Path) -> None:
    with mock.patch("urllib.request.urlopen", return_value=_answer(BETA_VULN)):
        assert cda.main(["--check", "--root", str(_root(tmp_path))], today=TODAY) == 2
