# Run record r2: correction to chariot main 304f3b1 contracts-scope (row 6, host nanopb)

| | |
|---|---|
| Date | 2026-12-28 |
| Run by | chariot-tester |
| Supersedes | `2026-12-28-chariot-304f3b1-contracts-scope.md` (chariot-testing f255bc4), **row 6 only, its host-nanopb sentence**. Every other row of that record stands as written. |
| Why | codex, review of s-42a1c9de step 3: the multi-name `command -v` check is wrong on dash. Confirmed here. |
| Host | pascal (dev host), cores 0-4 |
| Master, pins | unchanged: chariot `304f3b11c21f6e0219dcb3b546dd161cea7a983b`, theia `ea17965d32631facad07451e726f122dc6a1e63c`, chariot-contracts `c7b1ff95c5ee02f86b732fd9e0330815608b22e1`; lock sha256 `b4cb8e7ac09e1333664df8bff7c92aacfc9cfe80126119822a8403e77e8e8486` |

Kind: verified evidence, on the dev host. No new build. It reads the kept cold output root of row 6
(`/bigdata/chariot-ai-dev/bazel/cold-304f3b1-norc`) and its clone (`/bigdata/chariot-ai-dev/dev/tester/cold-chariot-304f3b1`).

## Withdrawn

Row 6 said: "`nanopb_generator`, `nanopb_generator.py`, `protoc` absent from the clean PATH (`command -v` rc 127)".
**That is false.** `/bin/sh` is dash, and `command -v a b c` stops at the first name it cannot find, so it printed
nothing for all three. One name at a time, under `env -i PATH=/usr/local/bin:/usr/bin:/bin`:

| Name | Result | Package |
|---|---|---|
| `nanopb_generator` | not found, rc 127 | |
| `nanopb_generator.py` | `/usr/bin/nanopb_generator.py`, rc 0 | `nanopb` (Debian) |
| `protoc` | `/usr/bin/protoc`, rc 0 | `protobuf-compiler` (Debian) |

The master's `.bazelrc` has `build --action_env=PATH`, so actions see that PATH and could reach both by name.

## What the build used instead (replaces the withdrawn sentence)

| # | Check | Result | Output sha256 |
|---|---|---|---|
| 6a | `bazel --nohome_rc --nosystem_rc --output_user_root=/bigdata/chariot-ai-dev/bazel/cold-304f3b1-norc aquery --repository_cache= --disk_cache= --remote_cache= 'deps(@chariot_contracts//test:wire_test)' --output=text` in the row-6 clone (env -i, taskset; 0 actions executed), then `shutdown` with the same flags | 2174 actions. Every codegen genrule calls `bazel-out/k8-opt-exec/bin/external/protobuf+/protoc --plugin=protoc-gen-nanopb=bazel-out/k8-opt-exec/bin/external/pero_theia++http_archive+nanopb/protoc-gen-nanopb` with `NANOPB_PB2_NO_REBUILD=1`. No action names `/usr/bin/protoc` or `/usr/bin/nanopb_generator.py`. The only host paths on command lines are the C/C++ toolchain (`/usr/bin/gcc`, `ar`, `strip`, `-B/usr/bin`), `PATH` and one `#!/usr/bin/env python3` shebang | `logs-304f3b1/aquery-contracts-norc.txt` `3a9a65b8f2aafea52f10a7f1b03f01301b6ae520147d959e648097015074ad71` |
| 6b | the nanopb plugin's launcher in the output root | starts with `#!/usr/bin/env python3`, so the host `python3` (3.10) runs its first stage, which then runs `rules_python++python+python_3_11_x86_64-unknown-linux-gnu/bin/python3`, the pinned interpreter | |
| 6c | every `.d` compile dependency file in the output root, host paths grouped (`hostinc.py`) | 527 host headers, all from the host C/C++ toolchain and libc: `/usr/include/c++`, `/usr/lib/gcc`, `/usr/include/x86_64-linux-gnu`, `/usr/include/linux`, `asm-generic` and libc's top-level headers. No nanopb or protobuf header from the host | `logs-304f3b1/hostinc-contracts-norc.txt` `3104f9c50e4773f92375da4eb81201119f7c9dd8412ab44b56689b366d9da691` |
| 6d | `ldd` of the test binary | `libnanopb.so` from the output root's `_solib_k8` (the pinned `pero_theia++http_archive+nanopb`); host libraries only `libc`, `libm`, `libstdc++`, `libgcc_s` | `logs-304f3b1/ldd-contracts-norc.txt` `144450b8aae0d4c8efff127d969c6c52270a1c02cf3e04cf7493f8c06996fcee` |

Logs are in `/bigdata/chariot-ai-dev/dev/tester/logs-304f3b1/` (not in git).

## Classification of row 6 after the correction

**PASS, with the scope stated: hermetic for `@chariot_contracts//test:wire_test` at 304f3b1 except the host C/C++
toolchain and libc** (gcc, its libstdc++ and the libc headers and libraries; Bazel's auto-detected cc toolchain), and
the host `python3` that starts the nanopb plugin's first stage. nanopb (generator and runtime) and protoc come from
Bazel. The cache exclusions of row 6 are correct as recorded.

Not blind to: codex's step-3 review, which reported the dash `command -v` fault and its own check of the compile
dependency files, before this correction.
