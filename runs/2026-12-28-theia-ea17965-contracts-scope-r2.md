# Run record: Theia main ea17965, contracts-scope, VT-01 (G0) · 2026-12-28 · pascal · r2

**Supersedes [2026-12-28-theia-ea17965-contracts-scope.md](2026-12-28-theia-ea17965-contracts-scope.md)**, which is kept.

Correction (codex review of s-42a1c9de step 2): r1 row 4, "PASS edges", checked nothing.
- `lock.py edges` defaulted to `deps(//...)`, and the master's BUILD is empty, so the graph had 0 nodes and 0 edges.
- That row is withdrawn. The other r1 results stand and are re-run below on the corrected master.

## Under test
| item | value |
|---|---|
| chariot master | `a7eeec87c14315a4b0e50c817dd26e5e183c00fa`, fresh clone. Only an untracked `.bazelrc.host` was added, setting the output root `/bigdata/chariot-ai-dev/bazel/cold-a7eeec8` |
| `manifests/sources.lock.json` sha256 | `b4cb8e7ac09e1333664df8bff7c92aacfc9cfe80126119822a8403e77e8e8486`. Pins unchanged from r1 (theia `ea17965`, gitlinks artheia `7f78e98`, rf-theia `f20d442`, etcd `c23845e`; chariot-contracts `c7b1ff9`); notes refreshed |
| master changes since r1 | edges binds to the profile's `edge_roots` (`@chariot_contracts//...`) and uses the configured graph (`bazel cquery`). Empty graphs, graphs missing a root, and graphs that never reach a selected source now FAIL. `rules_cc` is declared at 0.2.26, the version that resolves, so the earlier 0.2.17 → 0.2.26 warning is gone |
| host | pascal, Bazel 9.1.1, cores 0-4 |

## Commands and results
| # | command | result |
|---|---|---|
| 1 | `lock.py validate --online` | PASS (structural only) |
| 2 | `lock.py generate --check` | PASS |
| 3 | `scripts/clone-lock.sh WS contracts-scope`; `lock.py check-checkout --workspace WS --profile contracts-scope` | PASS. NOTE: theia `.bazelversion` 9.1.0 is not used |
| 4 | `env -i … bazel test --repository_cache= --disk_cache= --nocache_test_results @chariot_contracts//test:wire_test` on the fresh output root (lockfile error mode, `git_override`, default PATH, no Theia env.sh) | PASSED, exit 0. 204.7 s, 737 processes (459 linux-sandbox) |
| 5 | `env -i … lock.py edges --profile contracts-scope`, which runs `bazel cquery 'deps(@chariot_contracts//...)' --output=graph --nograph:factored --notool_deps --noimplicit_deps` | PASS. Roots `@chariot_contracts//...`. **66 nodes, 71 edges**. Nodes per source: chariot-contracts 13, theia 48. Cross-source edges: **chariot-contracts → theia: 3**. The saved graph `cold-a7eeec8.graph.dot` has sha256 prefix `e237c01da4e559a4` |
| 5b | negative control: the same graph with the implicit platform allowance removed from `dependencies.yaml` (in memory) | FAIL as expected (direct edge `@chariot_contracts//proto/system/contracts:contracts_proto -> @pero_theia//platform/runtime:runtime_proto_cc` not in dependencies.yaml) |
| 5c | `lock.py edges` with no profile and no `--scope` | BLOCKED (no edge roots) |
| 6 | `CHARIOT_BAZEL_TESTS=1 python3 -m unittest discover -s tests` | 59 total PASS: 56 unit + 3 Bazel. That includes CoverageTest (empty, master-only and unreached-source graphs FAIL; no roots BLOCKED; root patterns) and configured-label parsing. No bazel server is left running |

## Classification
- **PASS, VT-01 contracts scope:**
  - dependency closure and provenance (rows 1-3);
  - hermetic G0 for the path `@chariot_contracts//test:wire_test` through the master (row 4), with no host PATH tools or headers;
  - the configured dependency graph of the profile's roots, allowlisted, with the counts above (row 5).
- **BLOCKED:** licence acceptance (owner).
- **NOT RUN:**
  - VT-02 (step 3);
  - the CI checkout job (needs the `CHARIOT_READ_TOKEN` secret);
  - V1-V3;
  - physical tests.
