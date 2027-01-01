# Build, test, security and deployment pipeline

## Scope

AirPods XFCE tools. Separate public edition with AirPods tray and microphone profile management. CI tests synthetic status/route decisions, not a physical headset or conferencing app.

Source of truth: [workflow](.github/workflows/security.yml), [README](README.md) and [agent guidance](AGENTS.md). Commands below are for a disposable development checkout unless marked as an approved user deployment.

## Triggers and checks

The workflow runs on pull requests, pushes to `main`, and manual workflow dispatch. `offline` (Ubuntu 24.04, 10 min): checkout with no submodule fetch, Gitleaks, checksum-checked uv 0.12.23 with cache off, ShellCheck install, source and pin checks, mocked status/microphone tests, SARIF gate self-test. `static` / `CodeQL source analysis` (Ubuntu 24.04, 20 min): Python no-build security-extended analysis and local SARIF gate.

The default branch is `main`. GitHub's active Verified merge checks ruleset requires an up-to-date PR with `offline`, `CodeQL source analysis` successful and resolved review threads. Default branch deletion and non-fast-forward updates are blocked. The immutable version-tag ruleset blocks updates and deletion of tags matching `v*`, `rust-v*` and numeric-leading names. These rules have no bypass actors. Use the normal PR workflow; do not force-push or bypass a check.

## Prerequisites and local verification

Git, Bash, Python 3, curl, tar, sha256sum, uv/uvx and ShellCheck. Deployment separately requires Debian build dependencies, BlueZ, working audio, a graphical XFCE session and reviewed pinned upstream submodules. See [README.md](README.md), [operations](docs/operations.md) and [validation](docs/validation.md).

Use an isolated checkout at the reviewed commit, not the installed checkout. Install missing CI dependencies only in a disposable development environment, not on an active owner device. These checks are hardware-free; never run setup or live control commands as tests.

```bash
bash .github/ci/secret-scan.sh
python3 -B .github/ci/check-source.py
python3 -B .github/ci/check-pins.py
python3 -B -m unittest discover -s tests -v
python3 -B .github/ci/test-sarif.py
```

## What the checks establish

`bash .github/ci/secret-scan.sh` downloads Gitleaks 8.30.1 over HTTPS into a temporary directory, verifies its pinned SHA-256, scans the committed `git archive HEAD` snapshot with built-in rules and 100% redaction, then removes the temporary directory. It does not scan all Git history, ignored files or submodule contents. Never paste secret scanner output or add suppressions to clear a finding.

`python3 -B .github/ci/check-source.py` reads tracked regular files only, parses Python (including extensionless Python scripts) with AST, runs shell syntax and ShellCheck at error severity, and runs Ruff 0.17.4 for S102, S307, S602, S605. It never imports or executes the script entry points.

`python3 -B .github/ci/check-pins.py` checks the five expected driver-source hash entries, the four-line btusb patch and expected USB identifier, and `AUTOINSTALL="no"`. It does not download source, compile, apply the patch or install firmware. Exact two upstream gitlinks and `.gitmodules` URL/path fields must match `sources.lock.json`; vendor contents are not fetched or analyzed.

`CodeQL source analysis` initializes the pinned CodeQL Action with `security-extended`, `CODEQL_ACTION_DIFF_INFORMED_QUERIES=false`, and scans the full configured source scope. SARIF stays in the runner's temporary directory; upload and database upload are disabled. The gate in `.github/ci/check-sarif.py` rejects high severity (security severity ≥ 7.0), effective error-level findings, and invalid/unresolved scanner results. `test-sarif.py` tests the gate. No rule suppression or threshold reduction is a valid way to clear failure. Extensionless scripts use the explicit parser; OS and external-source dependencies remain outside advisory coverage.

## Release and deployment

No repo-configured Actions secret is referenced in these workflows. Job permissions are `contents: read`; checkout does not persist credentials. The workflows fetch public CI tools and, where specified, runner packages. No release or deploy job, signing secret, publish credential, uploaded binary, or remote update is declared. Repository secret existence outside workflow references is not asserted.

Merging source does not install user services. Follow the documented submodule/build/install path only with authorization. The local build includes daemon CTest and status tests; CI does not compile vendor components. `micOn`/`micOff` alter user audio profiles and must not execute in CI. `scripts/install --microphone-only` is a separate approved user operation. Preserve original local backup/manifest files.

## Failure handling and rollback

Inspect the failed job and its exact commit in Actions, fix the underlying issue on a branch, then rerun the full required checks. Scanner failures or missing output are not a pass; review any credential exposure outside logs and revoke compromised credentials if confirmed. Review mock failures before changing audio behavior. On an authorized machine use [operations](docs/operations.md) to inspect status and restore the desired profile. `scripts/uninstall` stops services and restores saved files, retaining files modified afterward for review. Optional motherboard driver or firmware uses separate procedures. Revert repository changes via PR rather than rewriting main. Never capture audio or expose real Bluetooth addresses in logs.

## Evidence and limits

Review the exact PR and main workflow runs when releasing or deploying. Green automation establishes only the checks described above, not a working installed device. No real hardware access, live service modification or private test data is required for this pipeline. This page describes the checked-in workflows and rules as reviewed on 2027-01-01; update it with changes to those contracts.
