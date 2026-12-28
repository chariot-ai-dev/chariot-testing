# Run record: contracts-scope, VT-01 (G0 parts) · 2026-12-28 · pascal · r2 (supersedes 2026-12-28-contracts-scope.md, which is kept)

This record is immutable: a rerun gets a new file. It is the master-resolved evidence that chariot-contracts' MIGRATION.md links. It lives here, not in the component, so there is no self-pin cycle.

| Item | Value |
|---|---|
| Master | chariot-ai-dev/chariot `083b27e6de215dd1499f7ff9b535bf2d6e244070` (branch lock/step1-review, PR #3) |
| Lock bytes | `manifests/sources.lock.json` sha256 `ca9a4585bec0cde5b5aef2b0a70f2bad400a57b29310ef36ee237384aae0cda7` |
| Profile | `contracts-scope`: theia `36c97f4e4f0cbeb8b096a8c43b0fd3f865ba743f` (gitlinks artheia d210760, rf-theia f20d442, third_party/etcd-cpp-apiv3 c23845e) and chariot-contracts `ab68ca6f04cd85ccb967e7d8bf180b16e8ccfdfd` |
| Host | pascal, x86_64 Ubuntu 22.04, Bazel 9.1.1, Python 3.10.12, taskset cores 0-4 |
| Tool prerequisites | git credentials for the private chariot-ai-dev repos. **Until the Theia nanopb fix:** `source <theia@36c97f4e>/env.sh`, which puts nanopb_generator 0.4.9.3 from the Theia venv on PATH |

## Commands and results

| # | Command (in the master checkout) | Result |
|---|---|---|
| 1 | `python3 scripts/lock.py validate --online` | PASS (structural; status migration) |
| 2a | `python3 scripts/lock.py generate --check` (whole lock vs tracked `lock.MODULE.bazel`) | PASS |
| 2b | `generate --profile contracts-scope --out P` then `generate --profile contracts-scope --out P --check` | PASS. P differs from the whole-lock file only by its `# profile: contracts-scope` header line; the override bodies are identical. A direct `generate --profile contracts-scope --check` against the whole-lock file FAILS on that header, as expected |
| 3 | `scripts/clone-lock.sh WS contracts-scope && python3 scripts/lock.py check-checkout --workspace WS --profile contracts-scope` | PASS (note: Theia's own .bazelversion 9.1.0 is not used; the master's 9.1.1 builds it) |
| 4 | `bazel test --lockfile_mode=update @chariot_contracts//test:wire_test`, then `bazel test @chariot_contracts//test:wire_test` (error mode, from .bazelrc) | PASSED, both. Fetched through the generated git_override resolution with no source override |
| 5 | `python3 scripts/lock.py edges --profile contracts-scope --scope @chariot_contracts//...` | PASS: 60 edges, 4 cross-repo (chariot-contracts → theia, platform, implicit) |
| 6 | `CHARIOT_BAZEL_TESTS=1 python3 -m unittest discover -s tests -v` | 51 total PASS: 48 unit + 3 Bazel. Default discovery runs the 48 and skips the 3. The 54 in report v2 double-counted the Bazel cases |
| 7 | step 4 in a shell **without** env.sh | **FAIL**: genrule exit 127, nanopb_generator not on PATH (NFR-14; fix requested in Theia) |

## Classification
- **PASS:** items 1–6, for this scope.
- **FAIL:** item 7, a clean default-PATH build. Hermetic G0 is therefore **BLOCKED** until Theia resolves nanopb inside Bazel.
- **BLOCKED:** licence acceptance (`license_review: pending`).
- **NOT RUN:**
  - VT-02;
  - the V1, V2 and V3 profiles;
  - the CI `checkout` job (no CHARIOT_READ_TOKEN secret);
  - any physical test.

## Why r2
Codex review of s-42a1c9de step 1 v2 (PASS) asked for two corrections: the test count (row 6), and separate generation comparisons (rows 2a and 2b). No result changed.
