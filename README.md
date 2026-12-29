# chariot-testing

System and profile verification: suites, gate traceability, run manifests.

| | |
|---|---|
| Boundary | Verification |
| Governing docs | [CH-VV-001-verification-strategy](https://github.com/chariot-ai-dev/chariot-docs/blob/main/verification/CH-VV-001-verification-strategy.md) |
| Layout decision | [ADR-005](https://github.com/chariot-ai-dev/chariot-docs/blob/main/adr/ADR-005-repository-layout-and-locks.md), [CH-ARC-002](https://github.com/chariot-ai-dev/chariot-docs/blob/main/architecture/CH-ARC-002-platform-and-repositories.md) |
| Prototype provenance | new |
| Status | Skeleton. No code migrated yet; each move is its own PR with a [migration record](https://github.com/chariot-ai-dev/chariot-docs/blob/main/migration/README.md). |

## Layout

| Path | Purpose |
|---|---|
| `v1/` | V1 CARLA and control-only profile suites, determinism gates |
| `v2/` | V2 recording and calibration acceptance |
| `v3/` | V3 bench, HIL and physical cases: held, not run |
| `trace/` | requirement to gate (G0-G5) traceability |
| `runs/` | immutable run manifests: source lock, effective config, artefact hashes, evidence pointers |

## Rules

- Depends only on `chariot-contracts`, the pinned platform (Theia/Artheia), and libraries approved in `chariot/manifests/dependencies.yaml`. No production dependency on chariot-workbench, chariot-testing or chariot-learning.
- System compositions live in the `chariot` master, not here.
- No binaries, model weights, datasets or key material in Git: artefacts are referenced by id and hash.

## Licence

Apache-2.0 ([LICENSE](LICENSE)).
