# Commit hook isolation — design draft for `KI-062-39`

Status: draft, not implemented. Rounds 3 and 4 of Sprint 063 audited this design (`task_scope.md`); rounds 1 and 2 audited an earlier one that judged the layout of `.git`. After round 4, the human's decision of 2026-12-26 moved it to a sprint of its own (appendix 066 of the program queue). The defect stays open.

## Defect

Planted git files make `hooks/on_commit.py` run a program that the repository configuration names. Two reaches were measured:

| Host | Planted | Record |
| :--- | :--- | :--- |
| Nested: its root is below the top of its repository | A `.git` file, a `.git` directory, a bare layout at the root, or a `gitdir:` value with a trailing space | `KI-062-39`, RV-63-1, RV-63-2, RV-63-19 |
| Ordinary | A `.git/commondir`, or a bare layout at the root with `.git/HEAD` removed | RV-63-20, RV-63-21, RV-63-41 |

Refusing the nested layout in `scripts/install.py` does not close the second row.

## Design

| # | Rule | Origin |
| :--- | :--- | :--- |
| 1 | `git rev-parse` and `git symbolic-ref` find the work tree, git directory, index, objects, branch and commit: one call per value; a value that holds a line feed refuses the commit | RV-63-31 |
| 2 | Every other query runs with a temporary git directory that has no repository configuration, created with `GIT_DEFAULT_REF_FORMAT=files`, with a copy of the index and the objects named by `GIT_OBJECT_DIRECTORY` | Rounds 1 and 2 |
| 3 | `git symbolic-ref` and `git update-ref` write the current branch and its commit in it; with a detached `HEAD`, only the commit | RV-63-32 |
| 4 | The environment sets `core.bare=false`, `core.precomposeUnicode=false` and `core.hooksPath=/dev/null` | RV-63-30, RV-63-38 |
| 5 | `scripts/check_remediation_chain.py` receives that environment. `scripts/submodule_purity.py` does not, because it queries `.agents` | Round 2 |
| 6 | A step that fails refuses the commit with the text `Cannot list the staged files`, which `tests/test_on_commit.py` pins | RV-63-39 |
| 7 | A nested host stays allowed (`tests/test_template_sandbox.py`) | Round 2 |

The isolated queries read no repository setting, no ref other than the current branch and no global `includeIf gitdir:`, so their output can differ from git's. A blob absent from a partial clone refuses the commit (RV-63-34, RV-63-37).

Abort criterion proposed in RV-63-37: the design is withdrawn when the hook lists other paths (with `--no-renames`) or reads other blob content than what `git commit` commits, or when a planted program runs.

## Work

| File | Operation |
| :--- | :--- |
| `hooks/git_data.py` (new) | The isolated environment, with a new paired test that carries the cases of the prototype and a blob absent from a partial clone (refused) |
| `hooks/on_commit.py` | Every git query uses it. Adapt the tests that the isolation breaks without removing an assertion, and add its writes to the census of `tests/test_hook_writes.py` (RV-63-33, RV-63-39) |

## Measured

The prototype below exits 0 on 2026-12-26 with git 2.54.0: the same output as git in 14 legitimate layouts, NFD names read with both values of `core.precomposeUnicode`, the line feed refused, and in seven attacks the planted program runs with plain git and not with the isolated environment. One isolation takes 124 ms.

Not measured: a live sandboxed session (whether the agent can write the files each route needs), `safe.directory`, a repository owned by another user, and a global `core.fsmonitor=true` daemon.

## Prototype

Save it in an empty directory and run it with `python3 -I`. It writes its repositories beside itself and each isolated git directory in the system temporary directory.

```python
"""Prototype: read a repository as data, through a private git dir with no repository config."""
import os, shutil, subprocess, sys, tempfile
from contextlib import contextmanager
from pathlib import Path

W = Path(tempfile.mkdtemp(dir=Path(__file__).parent, prefix="iso.")).resolve()
os.environ.update(HOME=str(W / "home"), GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
                  GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                  GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")

def git(cwd, *a, env=None, ok=True):
    r = subprocess.run(["git", *a], cwd=cwd, env=env, capture_output=True)
    if ok and r.returncode: raise SystemExit(f"{a} in {cwd}: {r.stderr.decode()}")
    return r

def ask(root, *a, ok=True):
    r = git(root, *a, ok=False)
    if r.returncode:
        if ok: raise RuntimeError(r.stderr.decode().strip())
        return ""
    v = os.fsdecode(r.stdout).removesuffix("\n")
    if "\n" in v: raise RuntimeError("a repository path holds a line feed")
    return v

CWD = None  # the test sets it to the repository root to prove that hooksPath is what stops the hook
@contextmanager
def isolated(root):
    q = lambda *a: ask(root, "rev-parse", "--path-format=absolute", *a)
    top, gitdir, common, index = q("--show-toplevel"), q("--git-dir"), q("--git-common-dir"), q("--git-path", "index")
    fmt = q("--show-object-format")
    head = ask(root, "rev-parse", "--verify", "--quiet", "HEAD", ok=False)
    branch = ask(root, "symbolic-ref", "--quiet", "HEAD", ok=False)
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "g"
        clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k.startswith("GIT_CONFIG")}
        clean["GIT_DEFAULT_REF_FORMAT"] = "files"
        subprocess.run(["git", "init", "-q", "--bare", "--template=", f"--object-format={fmt}", str(p)], check=True, env=clean)
        n = int(clean.get("GIT_CONFIG_COUNT") or 0)
        env = clean | {"GIT_DIR": str(p), "GIT_WORK_TREE": top, "GIT_OBJECT_DIRECTORY": str(Path(common) / "objects"), "GIT_CONFIG_COUNT": str(n + 3),
               f"GIT_CONFIG_KEY_{n}": "core.bare", f"GIT_CONFIG_VALUE_{n}": "false", f"GIT_CONFIG_KEY_{n+1}": "core.precomposeUnicode", f"GIT_CONFIG_VALUE_{n+1}": "false",
               f"GIT_CONFIG_KEY_{n+2}": "core.hooksPath", f"GIT_CONFIG_VALUE_{n+2}": "/dev/null"}
        if Path(common, "shallow").is_file(): shutil.copyfile(Path(common, "shallow"), p / "shallow")
        for s in Path(gitdir).glob("sharedindex.*"): shutil.copyfile(s, p / s.name)
        if Path(index).is_file(): shutil.copyfile(index, p / "index")
        if branch: subprocess.run(["git", "symbolic-ref", "HEAD", branch], check=True, env=env, cwd=CWD or t)
        if head: subprocess.run(["git", "update-ref", "--no-deref", branch or "HEAD", head], check=True, env=env, cwd=CWD or t)
        yield env

CMDS = [("symbolic-ref", "--quiet", "HEAD"),
        ("rev-parse", "HEAD"),("-c", "diff.relative=false", "diff", "--cached", "--name-only", "-z"),
        ("ls-files", "-s", "-z", "--full-name", "--", ":(top,literal)a.txt"),
        ("show", ":0:a.txt"), ("diff", "--cached", "--raw", "-z", "--no-renames", "--no-abbrev"),
        ("rev-list", "--reverse", "--parents", "--format=%s", "HEAD~1..HEAD", "--"),
        ("diff", "-U0", "--no-renames", "HEAD~1", "HEAD"),
        ("blame", "--porcelain", "-L", "1,1", "HEAD", "--", "a.txt")]

def seed(d, *init):
    Path(d).mkdir(parents=True, exist_ok=True); git(d, "init", "-q", "-b", "main", *init)
    for i in (1, 2):
        Path(d, "a.txt").write_text(f"{i}\n"); Path(d, ".gitattributes").write_text("*.txt diff=evil filter=evil\n")
        git(d, "add", "-A"); git(d, "commit", "-qm", f"c{i}")
    Path(d, "a.txt").write_text("staged\n"); git(d, "add", "-A")

bad = 0
def legit(name, d):
    global bad
    with isolated(d) as e:
        diff = [c[0] if c[0] != "-c" else c[2] for c in CMDS if (lambda x, y: (x.stdout, x.returncode) != (y.stdout, y.returncode))(git(d, *c, ok=False), git(d, *c, env=e, ok=False))]
    bad += bool(diff); print(f"{name:34} {'same output' if not diff else 'DIFFERS: ' + str(diff)}")

ran = W / "RAN"
prog = W / "p.sh"; prog.write_text(f'#!/bin/sh\necho x >> "{ran}"\ncat 2>/dev/null </dev/null\n'); prog.chmod(0o755)
def evil(gd):
    for k in ("core.fsmonitor", "diff.external", "diff.evil.textconv", "diff.evil.command", "filter.evil.clean", "filter.evil.smudge", "core.pager", "core.alternateRefsCommand", "core.sshCommand"):
        subprocess.run(["git", "config", "-f", str(Path(gd) / "config"), k, str(prog)], check=True)
    h = W / "hooks"; h.mkdir(exist_ok=True)
    for n in ("post-index-change", "reference-transaction", "pre-commit"): shutil.copy(prog, h / n)
    subprocess.run(["git", "config", "-f", str(Path(gd) / "config"), "core.hooksPath", str(h)], check=True)
def attack(name, d):
    global bad
    ran.unlink(missing_ok=True)
    for c in CMDS: git(d, *c, ok=False)
    control = ran.exists(); ran.unlink(missing_ok=True)
    try:
        with isolated(d) as e:
            for c in CMDS: git(d, *c, env=e, ok=False)
        note = "answered"
    except RuntimeError as x: note = "refused: " + str(x)[:50]
    bad += ran.exists() or not control
    print(f"{name:34} control ran={control}  isolated ran={ran.exists()}  {note}")

seed(W / "n"); legit("ordinary", W / "n")
git(W / "n", "worktree", "add", "-q", str(W / "wt")); Path(W / "wt/a.txt").write_text("wt\n"); git(W / "wt", "add", "-A"); legit("linked worktree", W / "wt")
seed(W / "mono/app"); shutil.rmtree(W / "mono/app/.git"); seed(W / "mono"); (W / "mono/app/b.txt").write_text("b\n"); git(W / "mono", "add", "-A"); legit("root below its repository", W / "mono/app")
seed(W / "s256", "--object-format=sha256"); legit("sha256", W / "s256")
seed(W / "split"); git(W / "split", "config", "core.splitIndex", "true"); git(W / "split", "update-index", "--split-index"); Path(W / "split/a.txt").write_text("z\n"); git(W / "split", "add", "-A"); legit("split index", W / "split")
seed(W / "reft", "--ref-format=reftable"); legit("reftable", W / "reft")
git(W, "clone", "-q", "--depth", "2", "file://" + str(W / "n"), str(W / "shal")); legit("shallow clone", W / "shal")
git(W, "clone", "-q", "--shared", str(W / "n"), str(W / "alt")); legit("alternates", W / "alt")
seed(W / "sep", "--separate-git-dir", str(W / "sep.git")); legit("separate git dir", W / "sep")
seed(W / "det"); git(W / "det", "checkout", "-q", "--detach"); legit("detached HEAD", W / "det")
(W / "unb").mkdir(); git(W / "unb", "init", "-q", "-b", "topic/x"); (W / "unb/a.txt").write_text("u\n"); git(W / "unb", "add", "-A"); legit("unborn branch", W / "unb")
seed(W / "mrg"); git(W / "mrg", "commit", "-qm", "c3"); git(W / "mrg", "checkout", "-q", "-b", "o", "HEAD~1"); (W / "mrg/z").write_text("z"); git(W / "mrg", "add", "-A"); git(W / "mrg", "commit", "-qm", "o"); git(W / "mrg", "merge", "-q", "--no-commit", "--no-ff", "main"); legit("merge in progress", W / "mrg")
gc = W / "gc"; gc.write_text("[init]\n defaultRefFormat = reftable\n"); os.environ["GIT_CONFIG_GLOBAL"] = str(gc); legit("global reftable default", W / "n"); os.environ["GIT_CONFIG_GLOBAL"] = "/dev/null"
os.environ.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="user.x", GIT_CONFIG_VALUE_0="1"); legit("inherited GIT_CONFIG_COUNT", W / "n")
for k in ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_0", "GIT_CONFIG_VALUE_0"): del os.environ[k]
for v in ("true", "false"):
    d = W / ("nfd" + v); seed(d); git(d, "config", "core.precomposeUnicode", "false"); name = "cafe\u0301.txt"
    (d / name).write_text("SECRET\n"); git(d, "add", "-A"); git(d, "config", "core.precomposeUnicode", v)
    with isolated(d) as e:
        got = [x for x in git(d, "diff", "--cached", "--name-only", "-z", env=e).stdout.split(b"\0") if x.startswith(b"caf")]
        out = git(d, "show", b":0:" + got[0], env=e, ok=False).stdout if got else b""
    bad += out != b"SECRET\n"; print(f"{'NFD name, precompose=' + v:34} content read={out == b'SECRET' + chr(10).encode()}")
seed(W / "lf"); seed(W / "oth"); lf = Path(f"{W}/lf\n{W}/oth/.git\n{W}/oth/.git\n{W}/oth/.git/index"); lf.mkdir(parents=True); git(W / "lf", "config", "core.worktree", str(lf))
try:
    with isolated(W / "lf"): bad += 1; print("line feed in core.worktree         ANSWERED")
except RuntimeError as x: print(f"{'line feed in core.worktree':34} refused: {x}")
print("--")
seed(W / "a1"); evil(W / "a1/.git"); attack("config of the repository itself", W / "a1")
def plant(p): seed(W / "x"); shutil.move(W / "x/.git", p); shutil.rmtree(W / "x"); evil(p)
plant(W / "mono/app/.git"); attack("nested, planted directory", W / "mono/app"); shutil.move(W / "mono/app/.git", W / "mono/app/e")
(W / "mono/app/.git").write_text("gitdir: e\n"); attack("nested, planted file", W / "mono/app")
shutil.copytree(W / "mono/app/e", W / "mono/app/lnk "); (W / "mono/app/.git").write_text("gitdir: lnk \n"); attack("trailing space", W / "mono/app")
seed(W / "h"); shutil.copytree(W / "mono/app/e", W / "h/ev"); (W / "h/.git/commondir").write_text("../ev\n"); attack("planted commondir", W / "h")
seed(W / "b"); (W / "b/.git/HEAD").unlink()
for n in ("HEAD", "config", "objects", "refs", "index"):
    s = W / "h/ev" / n; (shutil.copytree if s.is_dir() else shutil.copy)(s, W / "b" / n)
subprocess.run(["git", "config", "-f", str(W / "b/config"), "core.worktree", str(W / "b")], check=True); subprocess.run(["git", "config", "-f", str(W / "b/config"), "core.bare", "false"], check=True)
attack("bare layout at the root", W / "b")
seed(W / "rel"); (W / "rel/.githooks").mkdir(); shutil.copy(prog, W / "rel/.githooks/reference-transaction")
gc.write_text("[core]\n hooksPath = .githooks\n"); os.environ["GIT_CONFIG_GLOBAL"] = str(gc); ran.unlink(missing_ok=True)
git(W / "rel", "update-ref", "refs/heads/ctl", "HEAD"); control = ran.exists(); ran.unlink(missing_ok=True); CWD = W / "rel"
with isolated(W / "rel"): pass
bad += ran.exists() or not control; print(f"{'relative global hooksPath':34} control ran={control}  isolated ran={ran.exists()}")
CWD = None; os.environ["GIT_CONFIG_GLOBAL"] = "/dev/null"
import time; t = time.time()
with isolated(W / "n"): pass
print(f"cost of one isolation: {(time.time() - t) * 1000:.0f} ms"); print("RESULT", "FAIL" if bad else "OK")
```
