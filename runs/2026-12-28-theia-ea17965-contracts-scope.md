# Run record: Theia main ea17965, contracts-scope, VT-01 (G0) · 2026-12-28 · pascal

Immutable. A later correction goes in a new record that names this one.

## Under test
| item | value |
|---|---|
| chariot master | `e60e0fa4585af21170496b8077c40da723c075f3` (lock bump in `239ca1e`) |
| `manifests/sources.lock.json` sha256 | `e3d76d1d6df8bcf2f97ce40f2483fcd6447e7c90cf4c1a9b5edc3209fff86c74` |
| theia | `ea17965d32631facad07451e726f122dc6a1e63c` (Theia main, with the IVX fixes: supervisor, com TLS, security model, UCM/OTA). Gitlinks: artheia `7f78e98`, rf-theia `f20d442`, etcd-cpp-apiv3 `c23845e` |
| chariot-contracts | `c7b1ff95c5ee02f86b732fd9e0330815608b22e1` (regenerated with artheia 7f78e98; `nanopb_codec`; no host nanopb) |
| host | pascal, Bazel 9.1.1, cores 0-4 (`taskset -c 0-4`, `--jobs=5`) |

What changed since [2026-12-28-contracts-scope-r2](2026-12-28-contracts-scope-r2.md):
- Theia main generates nanopb codecs hermetically: protoc comes from `@protobuf`, and the generator and runtime from one pinned nanopb release. This arrived in Theia commits bea5714b / 6f4c4d99 and de01c51c, which lie between 36c97f4e and ea17965.
- Chariot dropped `-I/usr/include/nanopb` and the host `libprotobuf-nanopb.a` link.

## Commands and results
| # | command | result |
|---|---|---|
| 1 | `python3 scripts/lock.py validate --online` | PASS (structural; no G1/G2 credit) |
| 2 | `python3 scripts/lock.py generate --check` | PASS |
| 3 | `scripts/clone-lock.sh WS contracts-scope` then `lock.py check-checkout --workspace WS --profile contracts-scope` | PASS. NOTE: theia `.bazelversion` 9.1.0 is not used (the master's 9.1.1 builds it). Gitlinks match the inventory |
| 4 | `lock.py edges --profile contracts-scope` | PASS |
| 5 | `CHARIOT_BAZEL_TESTS=1 python3 -m unittest discover -s tests` | 51 total PASS (48 unit + 3 Bazel). No bazel server is left running afterwards |
| 6 | from master, `env -i HOME=… USER=… PATH=/usr/local/bin:/usr/bin:/bin bazel test @chariot_contracts//test:wire_test` (lockfile error mode, `git_override` from the real remotes, no Theia env.sh) | PASSED. The compile's dependency file names `external/pero_theia++http_archive+nanopb/pb.h`, not the host `/usr/include/pb.h` |
| 7 | the same, on a **fresh clone** of master `e60e0fa`, with a fresh `--output_user_root`, `--repository_cache=` (none), `--disk_cache=` and `--nocache_test_results` | PASSED, exit 0 (326.7 s; 737 processes, 459 in linux-sandbox). Output root `/bigdata/chariot-ai-dev/bazel/cold-e60e0fa`, log beside it |

## Classification
- **PASS, hermetic G0 (VT-01, contracts scope):** the build resolves only the locked sources and pinned registry content, and needs no host PATH tools or headers. The FAIL of the earlier records (row 7, exit 127) is closed.
- **BLOCKED:** licence acceptance (owner).
- **NOT RUN:**
  - VT-02 producer/consumer incompatibility fixtures (come with the spatial step);
  - the CI checkout job (needs the `CHARIOT_READ_TOKEN` org secret);
  - the V1-V3 profiles;
  - physical tests.
