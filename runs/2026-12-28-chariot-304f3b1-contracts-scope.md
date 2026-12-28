# Run record: VT-01 contracts-scope on chariot main 304f3b1 (fresh clone, chariot-tester)

| | |
|---|---|
| Date | 2026-12-28 |
| Run by | chariot-tester, ramp-up run: procedure taken only from the chariot skill (chariot-skills 111a630; `build`, `practice`, `orient` unchanged since 9f4f381) |
| Host | pascal (dev host), cores 0-4 (`taskset -c 0-4`, `--jobs=5` where a Bazel build ran) |
| Master under test | chariot `304f3b11c21f6e0219dcb3b546dd161cea7a983b` (main HEAD at the run), fresh `git clone` |
| Locked sources (profile `contracts-scope`) | theia `ea17965d32631facad07451e726f122dc6a1e63c`, chariot-contracts `c7b1ff95c5ee02f86b732fd9e0330815608b22e1` |
| Lock | `manifests/sources.lock.json` sha256 `b4cb8e7ac09e1333664df8bff7c92aacfc9cfe80126119822a8403e77e8e8486` |
| Bazel | 9.1.1 (master `.bazelversion`) |
| Python | pyyaml 5.4.1, jsonschema 4.21.1 |
| Supersedes | nothing. Independent reproduction of the evidence in `2026-12-28-contracts-scope-r2.md` at the newer master 304f3b1 |

Kind: verified evidence, run on the dev host. Nothing here was run in the SITL or on a board.

## Paths (all under `/bigdata/chariot-ai-dev`)

| What | Path |
|---|---|
| fresh clone for rows 1-4, 7 (with an untracked `.bazelrc.host` as guide `build` asks) | `dev/tester/chariot-304f3b1` |
| second fresh clone for rows 5-6 (no `.bazelrc.host`, no `.bazelrc.user`) | `dev/tester/cold-chariot-304f3b1` |
| clone-lock workspace (own, not the shared `dev/ws`) | `dev/tester/ws-304f3b1` |
| cold output roots, created by the run (did not exist before) | `bazel/cold-304f3b1` (row 5), `bazel/cold-304f3b1-norc` (row 6) |
| unittest temp (`TMPDIR`) | `dev/tester/tmp` (empty after the run) |

## Results

| # | Command (in the clone) | Result | Class |
|---|---|---|---|
| 1 | `python3 scripts/lock.py validate --online` | `PASS validate`, `NOTE structural pass only: no profile G0 readiness, no G1/G2 credit (ADR-006)`, rc 0 | PASS |
| 2 | `python3 scripts/lock.py generate --check` (whole lock) | `PASS generate --check`, rc 0 | PASS |
| 3 | `bash scripts/clone-lock.sh /bigdata/chariot-ai-dev/dev/tester/ws-304f3b1 contracts-scope` then `python3 scripts/lock.py check-checkout --workspace <same> --profile contracts-scope` | cloned theia at ea17965…, chariot-contracts at c7b1ff9…; `PASS check-checkout`; `NOTE checkout theia: ./.bazelversion 9.1.0 != master 9.1.1 (platform: not used, master's Bazel builds it)`, rc 0 | PASS |
| 4 | `python3 scripts/lock.py edges --profile contracts-scope` | roots `@chariot_contracts//...`; **66 nodes (66 reachable from the roots), 71 edges**; reachable nodes per source chariot-contracts 13, theia 48; cross-source edges **chariot-contracts -> theia 3**; `PASS edges`, rc 0. Log sha256 `0f8e84f324ccf4ca87cac63ad1d36f89cf59b03bd4a79fb48cea0627c6f3f511` | PASS |
| 5 | guide `build` hermetic command as written (plus `taskset -c 0-4`, `--jobs=5`): `env -i HOME=$HOME USER=$USER PATH=/usr/local/bin:/usr/bin:/bin taskset -c 0-4 bazel --output_user_root=/bigdata/chariot-ai-dev/bazel/cold-304f3b1 test --repository_cache= --disk_cache= --nocache_test_results --jobs=5 @chariot_contracts//test:wire_test` | `wire_test PASSED`, 737 total actions (279 internal, 459 linux-sandbox), 189 s. **But** `~/.bazelrc` was read (`HOME` is kept): it sets `build --remote_cache=` to an unresolvable placeholder host; the log has `WARNING: Remote Cache: … Name or service not known`. No remote hit (every action ran in linux-sandbox), yet the run was not "no caches" as the guide states. Log sha256 `ef324e7dcf05bd023935d3eb4a2b83b8e5392a1272f7046a5e28738b59d2d83b` | PASS for the test; **not counted as the G0 proof** |
| 6 | same, with home and system rc off and the remote cache cleared: `env -i HOME=$HOME USER=$USER PATH=/usr/local/bin:/usr/bin:/bin taskset -c 0-4 bazel --nohome_rc --nosystem_rc --output_user_root=/bigdata/chariot-ai-dev/bazel/cold-304f3b1-norc test --repository_cache= --disk_cache= --remote_cache= --nocache_test_results --jobs=5 @chariot_contracts//test:wire_test` | `wire_test PASSED`, 737 total actions (279 internal, 459 linux-sandbox), 191 s; zero `remote` lines in the log; workspace `.bazelrc` in force (`--lockfile_mode=error`); clone clean afterwards (`git status` empty, `MODULE.bazel.lock` unchanged). `nanopb_generator`, `nanopb_generator.py`, `protoc` absent from the clean PATH (`command -v` rc 127). Log sha256 `9d1543ca7a000d8152e2640f9e0f23eb7d9d94f93c0876dd68afb8f6a02120b2` | **PASS: hermetic for `@chariot_contracts//test:wire_test`** at master 304f3b1 |
| 7 | `TMPDIR=/bigdata/chariot-ai-dev/dev/tester/tmp CHARIOT_BAZEL_TESTS=1 python3 -m unittest discover -s tests -v` | `Ran 60 tests`, `OK`, 0 skipped (57 unit + 3 Bazel). Default discovery without the variable: `Ran 60 tests`, `OK (skipped=3)` | PASS |
| 8 | `bazel shutdown` for every server started (rows 4, 5, 6; the row 7 Bazel cases shut down their own) | no chariot-tester Bazel server left (`pgrep` empty) | done |

## Scope and what this is not

- VT-01 contracts-scope only, the two locked sources above. Not V1/V2/V3, not VT-02, not a board or the SITL.
- Row 5 shows the command in guide `build` leaves the home rc in force; the G0 claim rests on row 6 only.
- Licence acceptance, the private-checkout CI job and physical tests: NOT RUN here.
- Not done by this run: `generate --profile` comparisons, negative controls on `edges` (empty, cut or unrelated
  graphs), the developer-overlay path.
- Slip: the default-discovery count in row 7 ran without `TMPDIR`, so its plain temp dirs (no Bazel) went to
  `/tmp`; they were removed by the tests' own cleanup.
- The data root README (`/bigdata/chariot-ai-dev/README.md`) lists `dev/tester/` and the two cold roots
  (1.2 GB, safe to delete).
