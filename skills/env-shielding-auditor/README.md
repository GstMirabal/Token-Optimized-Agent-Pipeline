<h3 align="center">Env-Shielding Auditor</h3>

<p align="center">
  Scans for hardcoded secrets (API keys, tokens) and validates .env security via Gitignore.
</p>

## About The Project

The **Env-Shielding Auditor** is the pipeline's security guard against sensitive-information leaks. It scans source code for hardcoded secrets (API keys, access tokens, PII) and validates that the `.env` file is correctly git-ignored at the root and in submodules.

**Key Features:**
*   **Leak Detection:** Recursive regex-pattern search for provider keys (OpenAI, AWS, GCP, CCXT).
*   **Gitignore Compliance:** Verifies that `.env` and sensitive files are on Git's blacklist.
*   **PII Masking:** Suggests masking personal-data traces in subagent logs.

### Built With

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Security](https://img.shields.io/badge/Security-Shield-red)

## Getting Started

### Prerequisites

*   **Ripgrep (rg)**: Recommended for high-speed scans on large repositories.

### Installation & Configuration

1. **Submodule Access**
   Located at `.agents/skills/env-shielding-auditor/`.

2. **Setup**
   No additional heavy external dependencies required.

## Usage

Invoked manually or by the **DevOps Agent** before every atomic commit:

```bash
# Example: preventive secret scan. Arguments are paths: a directory is walked,
# a file is scanned itself; no argument scans the current directory.
# The .gitignore of the scanned root (a file's own directory) must list .env.
# Exits: 0 clean, 1 leak found or .gitignore missing or without .env,
# 2 a given path does not exist. Output shows path and line, never the value.
python3 .agents/skills/env-shielding-auditor/scripts/env_shielding_auditor.py [PATH ...]
```
