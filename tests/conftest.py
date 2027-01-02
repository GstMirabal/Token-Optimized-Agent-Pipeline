"""Environment of every test: no variable of the caller points a test at another repository.

`GIT_DIR` and its family make git act on the repository that they name, whatever the
directory of the command, so a fixture that commits in `tmp_path` would commit there
(KI-064-14). `GRAPHIFY_OUT` does the same for the output directory of graphify. They are
removed when pytest loads this file, before it imports a test module or runs a fixture of
any scope. A test that needs one sets it itself.

`GIT_CONFIG` is one of them: it names the file that `git config` writes. The variables that
carry configuration values (`GIT_CONFIG_*`) or an identity stay.
"""

from __future__ import annotations

import os

GIT_LOCATION = (
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_CONFIG",
    "GIT_DIR",
    "GIT_INDEX_FILE",
    "GIT_NAMESPACE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_PREFIX",
    "GIT_SHALLOW_FILE",
    "GIT_WORK_TREE",
)

for _name in list(os.environ):
    if _name in GIT_LOCATION or _name.startswith("GRAPHIFY_"):
        del os.environ[_name]
